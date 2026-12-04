from datetime import datetime, timezone

from sqlalchemy import Boolean, Float, ForeignKey, JSON, String, Text, UniqueConstraint, event
from sqlalchemy.orm import Mapped, mapped_column

from .session import Base


class RepoSource(Base):
    __tablename__ = "repo_sources"
    id: Mapped[str] = mapped_column(primary_key=True)
    title: Mapped[str]
    source_type: Mapped[str | None]
    repo_url: Mapped[str]
    theme_count: Mapped[int]
    lab_count: Mapped[int]
    mml_count: Mapped[int]


class ThemeRecord(Base):
    __tablename__ = "themes"
    id: Mapped[str] = mapped_column(primary_key=True)
    repo_id: Mapped[str] = mapped_column(ForeignKey("repo_sources.id"))
    slug: Mapped[str]
    title: Mapped[str]
    wave: Mapped[int | None]
    fundamental_limit: Mapped[str | None]
    academia_signal: Mapped[str | None] = mapped_column(Text)
    industrial_lab_signal: Mapped[str | None] = mapped_column(Text)
    industry_signal: Mapped[str | None] = mapped_column(Text)
    gap_diagnosis: Mapped[str | None] = mapped_column(Text)
    mml_json: Mapped[dict | None] = mapped_column(JSON)
    deep_survey_md: Mapped[str | None] = mapped_column(Text)


class PaperFinding(Base):
    __tablename__ = "paper_findings"
    id: Mapped[str] = mapped_column(primary_key=True)
    repo_id: Mapped[str]
    title: Mapped[str]
    lens: Mapped[str | None]
    source_url: Mapped[str | None]
    source_sha256: Mapped[str]
    theme_slug: Mapped[str | None]
    fundamental_limit: Mapped[str | None]
    quantitative_finding: Mapped[str | None] = mapped_column(Text)


class ClaimAudit(Base):
    __tablename__ = "claim_audits"
    id: Mapped[str] = mapped_column(primary_key=True)
    repo_id: Mapped[str]
    claim_text: Mapped[str]
    page_anchor: Mapped[str | None]
    hidden_assumptions: Mapped[str]
    supporting_evidence: Mapped[str]
    counter_evidence: Mapped[str]
    flip_condition: Mapped[str]
    watchlist_signal_id: Mapped[str | None]


class WatchlistSignal(Base):
    __tablename__ = "watchlist_signals"
    id: Mapped[str] = mapped_column(primary_key=True)
    theme_slug: Mapped[str]
    kpi: Mapped[str]
    baseline_dec_2026: Mapped[str]
    bull_confirmation_2027: Mapped[str]
    bear_disproof_2027: Mapped[str]
    cadence: Mapped[str]
    status: Mapped[str] = mapped_column(default="watch")


class WatchlistStatusReviewRecord(Base):
    """Append-only reviewer event for a shared low-stakes watchlist state."""
    __tablename__ = "watchlist_status_reviews"
    id: Mapped[str] = mapped_column(primary_key=True)
    signal_id: Mapped[str] = mapped_column(ForeignKey("watchlist_signals.id"), index=True)
    previous_status: Mapped[str]
    proposed_status: Mapped[str]
    rationale: Mapped[str] = mapped_column(Text, default="")
    owner_tenant_id: Mapped[str] = mapped_column(String(200), index=True)
    created_by_subject: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class WatchlistObservationRecord(Base):
    """Append-only operator observation; it never promotes a signal on write."""
    __tablename__ = "watchlist_observations"
    id: Mapped[str] = mapped_column(primary_key=True)
    signal_id: Mapped[str] = mapped_column(ForeignKey("watchlist_signals.id"), index=True)
    owner_tenant_id: Mapped[str | None] = mapped_column(String(200), nullable=True, index=True)
    created_by_subject: Mapped[str | None] = mapped_column(String(200), nullable=True)
    proposed_status: Mapped[str]
    observed_value: Mapped[float]
    unit: Mapped[str]
    evidence: Mapped[str] = mapped_column(Text)
    evaluator: Mapped[str | None]
    source_url: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
    review_status: Mapped[str] = mapped_column(default="candidate_unverified")
    evidence_class: Mapped[str] = mapped_column(default="operator_supplied")
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class LabDefinition(Base):
    __tablename__ = "lab_definitions"
    id: Mapped[str] = mapped_column(primary_key=True)
    repo_id: Mapped[str]
    lab_id: Mapped[str]
    file_path: Mapped[str]
    topic: Mapped[str | None]
    fundamental_limit: Mapped[str | None]
    last_metrics_json: Mapped[dict | None] = mapped_column(JSON)
    last_takeaway: Mapped[str | None]


class DepartmentRun(Base):
    __tablename__ = "department_runs"
    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    blueprint_id: Mapped[str]
    status: Mapped[str]
    owner_tenant_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_by_subject: Mapped[str | None] = mapped_column(String(200), nullable=True)
    recovery_input_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    recovery_input_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    worker_lease_token: Mapped[str | None] = mapped_column(String(64), nullable=True)
    worker_lease_expires_at_epoch: Mapped[float | None] = mapped_column(Float, nullable=True)
    cancellation_requested: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cancellation_requested_by_subject: Mapped[str | None] = mapped_column(String(200), nullable=True)
    cancellation_requested_at_epoch: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_tokens_used: Mapped[int] = mapped_column(default=0)
    tokens_saved_by_routing: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    events: Mapped[list] = mapped_column(JSON, default=list)


class PlatformContractRecord(Base):
    """Insert-only versioned contract artifact emitted by an AgentOS run."""
    __tablename__ = "platform_contract_records"
    id: Mapped[str] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"), index=True)
    contract_type: Mapped[str]
    sha256: Mapped[str]
    contract_json: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class AtlasFeedbackProposalRecord(Base):
    """Append-only draft linking an AgentOS receipt to Atlas human review."""
    __tablename__ = "atlas_feedback_proposals"
    __table_args__ = (UniqueConstraint("source_run_id", "owner_tenant_id", name="uq_atlas_feedback_run_tenant"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    source_run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"), index=True)
    owner_tenant_id: Mapped[str] = mapped_column(String(200), index=True)
    created_by_subject: Mapped[str] = mapped_column(String(200))
    proposal_sha256: Mapped[str] = mapped_column(String(64))
    proposal_json: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class AtlasFeedbackReviewRecord(Base):
    """Append-only curator decision for an immutable platform feedback proposal."""
    __tablename__ = "atlas_feedback_reviews"
    __table_args__ = (UniqueConstraint("proposal_id", "owner_tenant_id", name="uq_atlas_feedback_review_proposal_tenant"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    proposal_id: Mapped[str] = mapped_column(ForeignKey("atlas_feedback_proposals.id"), index=True)
    owner_tenant_id: Mapped[str] = mapped_column(String(200), index=True)
    created_by_subject: Mapped[str] = mapped_column(String(200))
    decision: Mapped[str] = mapped_column(String(16))
    rationale: Mapped[str] = mapped_column(Text)
    proposal_sha256: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(AtlasFeedbackReviewRecord, "before_update")
def _reject_atlas_feedback_review_update(_mapper, _connection, _target):
    raise ValueError("Atlas feedback reviews are append-only")


@event.listens_for(AtlasFeedbackReviewRecord, "before_delete")
def _reject_atlas_feedback_review_delete(_mapper, _connection, _target):
    raise ValueError("Atlas feedback reviews are append-only")


@event.listens_for(PlatformContractRecord, "before_update")
def _reject_platform_contract_update(_mapper, _connection, _target):
    raise ValueError("Platform contract records are append-only")


@event.listens_for(PlatformContractRecord, "before_delete")
def _reject_platform_contract_delete(_mapper, _connection, _target):
    raise ValueError("Platform contract records are append-only")


@event.listens_for(AtlasFeedbackProposalRecord, "before_update")
def _reject_atlas_feedback_proposal_update(_mapper, _connection, _target):
    raise ValueError("Atlas feedback proposals are append-only")


@event.listens_for(AtlasFeedbackProposalRecord, "before_delete")
def _reject_atlas_feedback_proposal_delete(_mapper, _connection, _target):
    raise ValueError("Atlas feedback proposals are append-only")


@event.listens_for(WatchlistObservationRecord, "before_update")
def _reject_watchlist_observation_update(_mapper, _connection, _target):
    raise ValueError("Watchlist observations are append-only")


@event.listens_for(WatchlistObservationRecord, "before_delete")
def _reject_watchlist_observation_delete(_mapper, _connection, _target):
    raise ValueError("Watchlist observations are append-only")


@event.listens_for(WatchlistStatusReviewRecord, "before_update")
def _reject_watchlist_status_review_update(_mapper, _connection, _target):
    raise ValueError("Watchlist status reviews are append-only")


@event.listens_for(WatchlistStatusReviewRecord, "before_delete")
def _reject_watchlist_status_review_delete(_mapper, _connection, _target):
    raise ValueError("Watchlist status reviews are append-only")


class WorkNodeRecord(Base):
    __tablename__ = "work_nodes"
    id: Mapped[str] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"))
    step_order: Mapped[int]
    role: Mapped[str]
    reasoning_mode: Mapped[str]
    depends_on_json: Mapped[list] = mapped_column(JSON)
    gate_type: Mapped[str]
    gate_spec: Mapped[str]
    status: Mapped[str]
    retries: Mapped[int] = mapped_column(default=0)
    max_retries: Mapped[int] = mapped_column(default=1)
    output_json: Mapped[dict] = mapped_column(JSON, default=dict)
    gate_log: Mapped[str] = mapped_column(default="")


class MeaningReviewRecord(Base):
    __tablename__ = "meaning_reviews"
    id: Mapped[str] = mapped_column(primary_key=True)
    theme_id: Mapped[str] = mapped_column(ForeignKey("themes.id"))
    decision: Mapped[str]
    reviewer: Mapped[str]
    rationale: Mapped[str] = mapped_column(Text)
    disproof_verified: Mapped[bool] = mapped_column(default=False)
    review_status: Mapped[str]
    claims_allowed: Mapped[bool] = mapped_column(default=False)
    review_ledger_entry_json: Mapped[dict] = mapped_column(JSON, default=dict)
    owner_tenant_id: Mapped[str | None] = mapped_column(String(200), nullable=True, index=True)
    created_by_subject: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )


@event.listens_for(MeaningReviewRecord, "before_update")
def _reject_meaning_review_update(_mapper, _connection, _target):
    raise ValueError("Meaning reviews are append-only")


@event.listens_for(MeaningReviewRecord, "before_delete")
def _reject_meaning_review_delete(_mapper, _connection, _target):
    raise ValueError("Meaning reviews are append-only")


class PublicationOutboxRecord(Base):
    """Immutable ledger proposal awaiting a separate local Git/PR publisher."""
    __tablename__ = "publication_outbox"
    id: Mapped[str] = mapped_column(primary_key=True)
    request_key: Mapped[str] = mapped_column(unique=True, index=True)
    snapshot_sha256: Mapped[str] = mapped_column(unique=True, index=True)
    payload_sha256: Mapped[str]
    record_sha256: Mapped[str]
    base_revision: Mapped[str]
    review_ids: Mapped[list] = mapped_column(JSON)
    payload_json: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(default="queued_for_local_pr")
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class PublicationOutboxEvent(Base):
    """Append-only, signed-actor report about a proposal's external lifecycle."""
    __tablename__ = "publication_outbox_events"
    __table_args__ = (UniqueConstraint("proposal_id", "idempotency_key", name="uq_publication_event_idempotency"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    proposal_id: Mapped[str] = mapped_column(ForeignKey("publication_outbox.id"), index=True)
    idempotency_key: Mapped[str]
    event_type: Mapped[str]
    actor_tenant_id: Mapped[str]
    actor_subject: Mapped[str]
    evidence_class: Mapped[str] = mapped_column(default="operator_reported")
    details_json: Mapped[dict] = mapped_column(JSON)
    event_sha256: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(PublicationOutboxRecord, "before_update")
def _reject_publication_outbox_update(_mapper, _connection, _target):
    raise ValueError("Publication outbox records are append-only")


@event.listens_for(PublicationOutboxRecord, "before_delete")
def _reject_publication_outbox_delete(_mapper, _connection, _target):
    raise ValueError("Publication outbox records are append-only")


@event.listens_for(PublicationOutboxEvent, "before_update")
def _reject_publication_outbox_event_update(_mapper, _connection, _target):
    raise ValueError("Publication outbox events are append-only")


@event.listens_for(PublicationOutboxEvent, "before_delete")
def _reject_publication_outbox_event_delete(_mapper, _connection, _target):
    raise ValueError("Publication outbox events are append-only")

