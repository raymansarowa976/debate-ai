import logging

from celery import Task, shared_task
from django.db import transaction
from django.utils import timezone
from pydantic import ValidationError

from apps.evaluations.ai.client import generate_scorecard_response
from apps.evaluations.ai.context import build_judge_transcript
from apps.evaluations.ai.schemas import ScorecardSchema
from apps.evaluations.events import GradingEvent, publish_grading_event
from apps.evaluations.models import Scorecard
from apps.evaluations.scoring import determine_winner
from apps.matches.models import Match, MatchStatus

logger = logging.getLogger(__name__)


class ScorecardValidationError(Exception):
    """Raised when the judge's raw response fails schema validation."""


class EvaluateMatchTask(Task):
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Let the user retry judging once every automatic retry has failed."""
        match_id = kwargs["match_id"] if "match_id" in kwargs else args[0]
        Match.objects.filter(id=match_id, status=MatchStatus.EVALUATING).update(
            status=MatchStatus.EVALUATION_FAILED, updated_at=timezone.now()
        )


@shared_task(
    bind=True,
    base=EvaluateMatchTask,
    autoretry_for=(ScorecardValidationError,),
    retry_backoff=True,
    retry_backoff_max=60,
    max_retries=3,
)
def evaluate_match_task(self, match_id):
    publish_grading_event(match_id, GradingEvent.JUDGE_START)

    match = Match.objects.get(id=match_id)
    transcript = build_judge_transcript(match)

    try:
        # The SDK validates against the schema too, so this call can also raise
        # ValidationError and must be covered by the retry.
        raw_response = generate_scorecard_response(transcript)
        scorecard_data = ScorecardSchema.model_validate_json(raw_response)
    except ValidationError as exc:
        logger.warning(
            "Judge response failed schema validation (attempt %s).",
            self.request.retries + 1,
            exc_info=True,
        )
        raise ScorecardValidationError(str(exc)) from exc

    publish_grading_event(match_id, GradingEvent.LOGIC_EVALUATED)

    with transaction.atomic():
        Scorecard.objects.update_or_create(
            match=match,
            defaults={
                "user_logic_score": scorecard_data.user.logic,
                "user_evidence_score": scorecard_data.user.evidence,
                "user_rhetoric_score": scorecard_data.user.rhetoric,
                "user_adherence_score": scorecard_data.user.adherence,
                "ai_logic_score": scorecard_data.ai.logic,
                "ai_evidence_score": scorecard_data.ai.evidence,
                "ai_rhetoric_score": scorecard_data.ai.rhetoric,
                "ai_adherence_score": scorecard_data.ai.adherence,
                "fallacies": [
                    fallacy.model_dump()
                    for fallacy in scorecard_data.fallacies_detected
                ],
                "winner": determine_winner(scorecard_data),
            },
        )
        match.status = MatchStatus.COMPLETED
        match.save(update_fields=["status", "updated_at"])

    publish_grading_event(match_id, GradingEvent.FINAL_COMPILATION)
