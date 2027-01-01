from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FallacyDetail(BaseModel):
    model_config = ConfigDict(strict=True)

    side: Literal["USER", "AI"]
    type: str
    explanation: str


class SideScores(BaseModel):
    model_config = ConfigDict(strict=True)

    logic: int = Field(ge=0, le=100)
    evidence: int = Field(ge=0, le=100)
    rhetoric: int = Field(ge=0, le=100)
    adherence: int = Field(ge=0, le=100)


class ScorecardSchema(BaseModel):
    model_config = ConfigDict(strict=True)

    user: SideScores
    ai: SideScores
    fallacies_detected: list[FallacyDetail]
