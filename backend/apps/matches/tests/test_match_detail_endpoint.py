import pytest
from django.urls import reverse

from apps.evaluations.models import Scorecard, WinnerChoice
from apps.matches.models import MatchStatus
from apps.matches.tests.factories import MatchFactory, MessageFactory, RoundFactory

pytestmark = pytest.mark.django_db


def detail_url(match_id):
    return reverse("match-detail", kwargs={"match_id": match_id})


def test_retrieve_match_returns_status_topic_and_nested_rounds_and_messages(
    auth_client, user
):
    match = MatchFactory(
        user=user, status=MatchStatus.AI_TURN, topic="Should AI write laws?"
    )
    round_obj = RoundFactory(match=match, round_number=1)
    MessageFactory(round=round_obj, match=match)

    response = auth_client.get(detail_url(match.id))

    assert response.status_code == 200
    assert response.data["topic"] == "Should AI write laws?"
    assert response.data["status"] == MatchStatus.AI_TURN
    assert len(response.data["rounds"]) == 1
    assert len(response.data["rounds"][0]["messages"]) == 1


def test_retrieve_match_returns_empty_rounds_list_when_no_messages_yet(
    auth_client, user
):
    match = MatchFactory(user=user)

    response = auth_client.get(detail_url(match.id))

    assert response.status_code == 200
    assert response.data["rounds"] == []


def test_retrieve_match_404_for_non_owner(auth_client, other_user):
    match = MatchFactory(user=other_user)

    response = auth_client.get(detail_url(match.id))

    assert response.status_code == 404


def test_retrieve_match_404_for_nonexistent(auth_client):
    response = auth_client.get(detail_url("00000000-0000-0000-0000-000000000000"))

    assert response.status_code == 404


def test_retrieve_match_requires_authentication(api_client, user):
    match = MatchFactory(user=user)

    response = api_client.get(detail_url(match.id))

    assert response.status_code == 403


def test_retrieve_match_returns_null_scorecard_before_judging(auth_client, user):
    match = MatchFactory(user=user)

    response = auth_client.get(detail_url(match.id))

    assert response.status_code == 200
    assert response.data["scorecard"] is None


def test_retrieve_match_returns_both_sides_scores_winner_and_fallacies(
    auth_client, user
):
    match = MatchFactory(user=user, status=MatchStatus.COMPLETED)
    fallacies = [{"side": "AI", "type": "strawman", "explanation": "Misrepresented."}]
    Scorecard.objects.create(
        match=match,
        user_logic_score=80,
        user_evidence_score=70,
        user_rhetoric_score=65,
        user_adherence_score=90,
        ai_logic_score=60,
        ai_evidence_score=55,
        ai_rhetoric_score=75,
        ai_adherence_score=85,
        winner=WinnerChoice.USER,
        fallacies=fallacies,
    )

    response = auth_client.get(detail_url(match.id))

    assert response.data["scorecard"] == {
        "winner": "USER",
        "user": {
            "logic": 80,
            "evidence": 70,
            "rhetoric": 65,
            "adherence": 90,
            "average": 76.25,
        },
        "ai": {
            "logic": 60,
            "evidence": 55,
            "rhetoric": 75,
            "adherence": 85,
            "average": 68.75,
        },
        "fallacies": fallacies,
    }


def test_retrieve_match_returns_null_ai_scores_for_an_older_scorecard(
    auth_client, user
):
    match = MatchFactory(user=user, status=MatchStatus.COMPLETED)
    Scorecard.objects.create(
        match=match,
        user_logic_score=80,
        user_evidence_score=70,
        user_rhetoric_score=65,
        user_adherence_score=90,
    )

    response = auth_client.get(detail_url(match.id))

    assert response.data["scorecard"]["winner"] is None
    assert response.data["scorecard"]["ai"] is None
    assert response.data["scorecard"]["user"]["logic"] == 80
