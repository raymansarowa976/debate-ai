import json
from unittest.mock import patch

import pytest
from pydantic_core import ValidationError

from apps.evaluations.events import GradingEvent
from apps.evaluations.models import Scorecard, WinnerChoice
from apps.evaluations.tasks import ScorecardValidationError, evaluate_match_task
from apps.matches.models import MatchStatus
from apps.matches.tests.factories import MatchFactory, MessageFactory, RoundFactory

pytestmark = pytest.mark.django_db

# Patching at the defining module affects the single shared Celery Task instance,
# mirroring the convention used for evaluate_match_task.delay in the matches tests.
JUDGE_TARGET = "apps.evaluations.tasks.generate_scorecard_response"
PUBLISH_TARGET = "apps.evaluations.tasks.publish_grading_event"


def _valid_response():
    return json.dumps(
        {
            "user": {"logic": 80, "evidence": 70, "rhetoric": 65, "adherence": 90},
            "ai": {"logic": 60, "evidence": 55, "rhetoric": 75, "adherence": 85},
            "fallacies_detected": [
                {
                    "side": "AI",
                    "type": "strawman",
                    "explanation": "Misrepresented the claim.",
                }
            ],
        }
    )


def _match_in_evaluating(**kwargs):
    return MatchFactory(status=MatchStatus.EVALUATING, **kwargs)


def test_task_retries_with_exponential_backoff_capped_at_three_attempts():
    assert evaluate_match_task.max_retries == 3
    assert evaluate_match_task.retry_backoff is True
    assert ScorecardValidationError in evaluate_match_task.autoretry_for


def test_valid_scorecard_completes_the_match_and_persists_the_scorecard():
    match = _match_in_evaluating()

    with patch(JUDGE_TARGET, return_value=_valid_response()):
        evaluate_match_task.apply(args=[str(match.id)])

    match.refresh_from_db()
    assert match.status == MatchStatus.COMPLETED

    scorecard = Scorecard.objects.get(match=match)
    assert scorecard.user_logic_score == 80
    assert scorecard.user_evidence_score == 70
    assert scorecard.user_rhetoric_score == 65
    assert scorecard.user_adherence_score == 90
    assert scorecard.ai_logic_score == 60
    assert scorecard.ai_evidence_score == 55
    assert scorecard.ai_rhetoric_score == 75
    assert scorecard.ai_adherence_score == 85
    assert scorecard.winner == WinnerChoice.USER
    assert scorecard.fallacies == [
        {
            "side": "AI",
            "type": "strawman",
            "explanation": "Misrepresented the claim.",
        }
    ]


def test_updates_an_existing_scorecard_rather_than_duplicating_it():
    match = _match_in_evaluating()
    Scorecard.objects.create(
        match=match,
        user_logic_score=10,
        user_evidence_score=10,
        user_rhetoric_score=10,
        user_adherence_score=10,
    )

    with patch(JUDGE_TARGET, return_value=_valid_response()):
        evaluate_match_task.apply(args=[str(match.id)])

    assert Scorecard.objects.filter(match=match).count() == 1
    scorecard = Scorecard.objects.get(match=match)
    assert scorecard.user_logic_score == 80


def test_malformed_json_is_retried_and_eventually_fails_without_corrupting_the_match():
    match = _match_in_evaluating()

    with patch(JUDGE_TARGET, return_value="{not valid json") as mock_judge:
        result = evaluate_match_task.apply(args=[str(match.id)])

    assert result.failed()
    assert mock_judge.call_count == 4  # initial attempt + 3 retries
    match.refresh_from_db()
    assert match.status == MatchStatus.EVALUATION_FAILED
    assert not Scorecard.objects.filter(match=match).exists()


def test_schema_violation_is_retried_and_eventually_fails_without_corrupting_the_match():
    match = _match_in_evaluating()
    invalid_response = json.dumps(
        {
            "user": {
                "logic": "not-a-number",
                "evidence": 70,
                "rhetoric": 65,
                "adherence": 90,
            },
            "ai": {"logic": 60, "evidence": 55, "rhetoric": 75, "adherence": 85},
            "fallacies_detected": [],
        }
    )

    with patch(JUDGE_TARGET, return_value=invalid_response) as mock_judge:
        result = evaluate_match_task.apply(args=[str(match.id)])

    assert result.failed()
    assert mock_judge.call_count == 4
    match.refresh_from_db()
    assert match.status == MatchStatus.EVALUATION_FAILED
    assert not Scorecard.objects.filter(match=match).exists()


def test_valid_scorecard_publishes_the_grading_steps_in_order():
    match = _match_in_evaluating()

    with patch(JUDGE_TARGET, return_value=_valid_response()), patch(
        PUBLISH_TARGET
    ) as mock_publish:
        evaluate_match_task.apply(args=[str(match.id)])

    assert [call.args[1] for call in mock_publish.call_args_list] == [
        GradingEvent.JUDGE_START,
        GradingEvent.LOGIC_EVALUATED,
        GradingEvent.FINAL_COMPILATION,
    ]
    for call in mock_publish.call_args_list:
        assert call.args[0] == str(match.id)


def test_malformed_json_never_publishes_logic_evaluated_or_final_compilation():
    match = _match_in_evaluating()

    with patch(JUDGE_TARGET, return_value="{not valid json"), patch(
        PUBLISH_TARGET
    ) as mock_publish:
        evaluate_match_task.apply(args=[str(match.id)])

    published_events = [call.args[1] for call in mock_publish.call_args_list]
    assert published_events.count(GradingEvent.JUDGE_START) == 4
    assert GradingEvent.LOGIC_EVALUATED not in published_events
    assert GradingEvent.FINAL_COMPILATION not in published_events


def test_recovers_after_transient_invalid_json_followed_by_a_valid_response():
    match = _match_in_evaluating()

    with patch(
        JUDGE_TARGET, side_effect=["not json", "still not json", _valid_response()]
    ) as mock_judge:
        result = evaluate_match_task.apply(args=[str(match.id)])

    assert not result.failed()
    assert mock_judge.call_count == 3
    match.refresh_from_db()
    assert match.status == MatchStatus.COMPLETED
    assert Scorecard.objects.filter(match=match).exists()


def test_judge_receives_the_full_transcript():
    match = _match_in_evaluating()
    content = " ".join(f"word{i}" for i in range(500))
    MessageFactory(round=RoundFactory(match=match), match=match, content=content)

    with patch(JUDGE_TARGET, return_value=_valid_response()) as mock_judge:
        evaluate_match_task.apply(args=[str(match.id)])

    assert content in mock_judge.call_args.args[0]


def test_validation_error_raised_by_the_sdk_is_retried():
    match = _match_in_evaluating()

    def invalid_then_valid():
        yield ValidationError.from_exception_data("ScorecardSchema", [])
        yield _valid_response()

    with patch(JUDGE_TARGET, side_effect=invalid_then_valid()) as mock_judge:
        result = evaluate_match_task.apply(args=[str(match.id)])

    assert not result.failed()
    assert mock_judge.call_count == 2


def test_api_error_marks_the_match_as_failed_so_it_can_be_retried():
    match = _match_in_evaluating()

    with patch(JUDGE_TARGET, side_effect=ConnectionError("API unreachable")):
        result = evaluate_match_task.apply(args=[str(match.id)])

    assert result.failed()
    match.refresh_from_db()
    assert match.status == MatchStatus.EVALUATION_FAILED
    assert not Scorecard.objects.filter(match=match).exists()
