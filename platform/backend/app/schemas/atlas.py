from typing import Literal

from pydantic import BaseModel


class Update(BaseModel):
    status: Literal["on_track", "watch", "bull_confirmed", "bear_disproved"]


class WatchlistEvaluate(BaseModel):
    signal_id: str
    status: Literal["watching", "confirmed", "falsified", "inconclusive"]
    observed_metric: str = ""
    evidence: str = ""
    evaluator: str | None = None
    source_url: str | None = None
    notes: str | None = None


class MeaningReviewInput(BaseModel):
    theme_id: str
    decision: Literal["accept", "revise", "reject"]
    reviewer: str
    rationale: str
    disproof_verified: bool = False

