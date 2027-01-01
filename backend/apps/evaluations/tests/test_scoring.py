import pytest

from apps.evaluations.ai.schemas import ScorecardSchema, SideScores
from apps.evaluations.models import WinnerChoice
from apps.evaluations.scoring import average_score, determine_winner


def _side(score):
    return SideScores(logic=score, evidence=score, rhetoric=score, adherence=score)


def test_average_weights_all_four_criteria_equally():
    scores = SideScores(logic=100, evidence=0, rhetoric=50, adherence=70)

    assert average_score(scores) == 55


@pytest.mark.parametrize(
    "user, ai, expected",
    [
        (80, 60, WinnerChoice.USER),
        (60, 80, WinnerChoice.AI),
        (70, 70, WinnerChoice.DRAW),
        (72, 70, WinnerChoice.DRAW),
        (70, 72, WinnerChoice.DRAW),
        (73, 70, WinnerChoice.USER),
        (70, 73, WinnerChoice.AI),
    ],
)
def test_winner_is_the_higher_average_unless_within_the_draw_margin(user, ai, expected):
    scorecard = ScorecardSchema(user=_side(user), ai=_side(ai), fallacies_detected=[])

    assert determine_winner(scorecard) == expected
