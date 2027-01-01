from apps.evaluations.ai.schemas import ScorecardSchema, SideScores
from apps.evaluations.models import WinnerChoice

# Sides whose average scores are within this many points of each other draw:
# a gap that small is noise in the judge's scoring rather than a real win.
DRAW_MARGIN = 2


def average_score(scores: SideScores) -> float:
    """Average the four criteria, weighted equally."""
    return (scores.logic + scores.evidence + scores.rhetoric + scores.adherence) / 4


def determine_winner(scorecard: ScorecardSchema) -> WinnerChoice:
    lead = average_score(scorecard.user) - average_score(scorecard.ai)
    if abs(lead) <= DRAW_MARGIN:
        return WinnerChoice.DRAW
    return WinnerChoice.USER if lead > 0 else WinnerChoice.AI
