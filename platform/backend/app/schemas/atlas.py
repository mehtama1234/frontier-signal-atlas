from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class Update(BaseModel):
    status: Literal["on_track", "watch"]


class WatchlistEvaluate(BaseModel):
    signal_id: str
    status: Literal["watching", "confirmed", "falsified", "inconclusive"]
    observed_value: float = Field(allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=80)
    evidence: str = Field(min_length=1, max_length=4000)
    evaluator: str = Field(min_length=1, max_length=200)
    source_url: HttpUrl
    notes: str | None = None
    agent_run_id: str | None = Field(default=None, min_length=1, max_length=100)
    agent_replay_run_id: str | None = Field(default=None, min_length=1, max_length=100)
    meaning_review_id: str | None = Field(default=None, min_length=1, max_length=100)


class WatchlistProposalRequest(BaseModel):
    observation_ids: list[str] = Field(min_length=1, max_length=200)
    idempotency_key: str | None = Field(default=None, max_length=200)


class PublicationDeliveryEventInput(BaseModel):
    report_key: str = Field(min_length=1, max_length=200)
    snapshot_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    base_revision: str = Field(pattern=r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
    status: Literal["validated", "published", "failed"]
    branch: str = Field(min_length=1, max_length=255)
    commit: str | None = Field(default=None, pattern=r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
    changed_paths: list[str] = Field(default_factory=list, max_length=500)
    artifact_sha256: dict[str, str] = Field(default_factory=dict, max_length=500)
    pull_request_url: HttpUrl | None = None
    ci_status: Literal["not_observed", "pending", "success", "failure"] = "not_observed"
    ci_observed_at: datetime | None = None


class MeaningReviewInput(BaseModel):
    theme_id: str
    decision: Literal["accept", "revise", "reject"]
    reviewer: str
    rationale: str
    disproof_verified: bool = False


class ExportLedgerRequest(BaseModel):
    output_path: str | None = None
    write_disk: bool = False


class LedgerProposalRequest(BaseModel):
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=200)


class CourseDeliverableSummary(BaseModel):
    repo_id: str
    title: str
    deep_surveys_count: int = Field(ge=0)
    mml_count: int = Field(ge=0)
    labs_count: int = Field(ge=0)
    has_index: bool
    has_whitepaper: bool
    has_deck: bool
    has_learn: bool
    has_studio: bool
    has_3_to_5_year_outlook: bool
    has_commercial_opportunities: bool
    deliverable_urls: dict[str, str]
    source: Literal["filesystem", "studio_knowledge_fallback"]


class CourseCatalogResponse(BaseModel):
    total_courses: int = Field(ge=0)
    courses: list[CourseDeliverableSummary]

