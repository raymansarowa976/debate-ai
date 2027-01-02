from unittest.mock import patch

import pytest
from django.urls import reverse

from apps.matches.models import MatchStatus, Message
from apps.matches.tests.factories import MatchFactory, MessageFactory, RoundFactory

pytestmark = pytest.mark.django_db

TASK_DELAY_TARGET = "apps.evaluations.tasks.evaluate_match_task.delay"


def retry_url(match_id):
    return reverse("match-evaluate-retry", kwargs={"match_id": match_id})


def test_retry_judges_the_debate_again_without_a_new_argument(auth_client, user):
    match = MatchFactory(user=user, status=MatchStatus.EVALUATION_FAILED)
    MessageFactory(round=RoundFactory(match=match), match=match)

    with patch(TASK_DELAY_TARGET) as mock_delay:
        response = auth_client.post(retry_url(match.id))

    assert response.status_code == 202
    match.refresh_from_db()
    assert match.status == MatchStatus.EVALUATING
    assert Message.objects.filter(match=match).count() == 1
    mock_delay.assert_called_once_with(str(match.id))


@pytest.mark.parametrize(
    "status",
    [s for s in MatchStatus if s != MatchStatus.EVALUATION_FAILED],
)
def test_retry_returns_409_unless_judging_failed(auth_client, user, status):
    match = MatchFactory(user=user, status=status)

    with patch(TASK_DELAY_TARGET) as mock_delay:
        response = auth_client.post(retry_url(match.id))

    assert response.status_code == 409
    match.refresh_from_db()
    assert match.status == status
    mock_delay.assert_not_called()


def test_retry_returns_404_for_non_owner(auth_client, other_user):
    match = MatchFactory(user=other_user, status=MatchStatus.EVALUATION_FAILED)

    with patch(TASK_DELAY_TARGET) as mock_delay:
        response = auth_client.post(retry_url(match.id))

    assert response.status_code == 404
    mock_delay.assert_not_called()


def test_retry_requires_authentication(api_client, user):
    match = MatchFactory(user=user, status=MatchStatus.EVALUATION_FAILED)

    assert api_client.post(retry_url(match.id)).status_code == 403
