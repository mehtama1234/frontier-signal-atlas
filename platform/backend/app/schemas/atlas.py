from typing import Literal

from typing import Annotated, Literal

from pydantic import BaseModel, Field, HttpUrl, StringConstraints


class Update(BaseModel):
    status: Literal["on_track", "watch"]
    rationale: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


class WatchlistEvaluate(BaseModel):
    signal_id: str
    status: Literal["watching", "confirmed", "falsified", "inconclusive"]
    observed_value: float = Field(allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=80)
    evidence: str = Field(min_length=1, max_length=4000)
    evaluator: str = Field(min_length=1, max_length=200)
    source_url: HttpUrl
    notes: str | None = None


class MeaningReviewInput(BaseModel):
    theme_id: str
    decision: Literal["accept", "revise", "reject"]
    reviewer: str | None = None
    rationale: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
    disproof_verified: bool = False

