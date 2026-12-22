from datetime import datetime, timezone
import hashlib
import json
import uuid

from sqlalchemy import JSON, Float, ForeignKey, LargeBinary, String, Text, UniqueConstraint, event, inspect as sa_inspect, select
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
    """Append-only tenant-scoped override of shared Watchlist status."""
    __tablename__ = "watchlist_status_reviews"
    id: Mapped[str] = mapped_column(primary_key=True)
    signal_id: Mapped[str] = mapped_column(ForeignKey("watchlist_signals.id"), index=True)
    tenant_id: Mapped[str | None] = mapped_column(nullable=True, index=True)
    previous_status: Mapped[str]
    new_status: Mapped[str]
    reviewer: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(WatchlistStatusReviewRecord, "before_update")
def _reject_watchlist_status_review_update(_mapper, _connection, _target):
    raise ValueError("Watchlist status review records are append-only")


@event.listens_for(WatchlistStatusReviewRecord, "before_delete")
def _reject_watchlist_status_review_delete(_mapper, _connection, _target):
    raise ValueError("Watchlist status review records are append-only")


class WatchlistObservationRecord(Base):
    """Append-only operator observation; it never promotes a signal on write."""
    __tablename__ = "watchlist_observations"
    id: Mapped[str] = mapped_column(primary_key=True)
    # NULL marks a shared/public operator observation; private tenant candidates are bound here.
    tenant_id: Mapped[str | None] = mapped_column(nullable=True, index=True)
    signal_id: Mapped[str] = mapped_column(ForeignKey("watchlist_signals.id"), index=True)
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


class WatchlistAgentRunLinkRecord(Base):
    """Append-only provenance link from a candidate observation to a verified local run."""
    __tablename__ = "watchlist_agent_run_links"
    observation_id: Mapped[str] = mapped_column(ForeignKey("watchlist_observations.id"), primary_key=True)
    agent_run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"), index=True)
    agent_replay_run_id: Mapped[str | None] = mapped_column(ForeignKey("department_runs.id"), nullable=True)
    meaning_review_id: Mapped[str | None] = mapped_column(ForeignKey("meaning_reviews.id"), nullable=True)
    source_sha256: Mapped[str | None] = mapped_column(nullable=True)
    execution_plan_sha256: Mapped[str]
    decision_receipt_sha256: Mapped[str]
    replay_input_sha256: Mapped[str | None] = mapped_column(nullable=True)
    replay_comparison_sha256: Mapped[str | None] = mapped_column(nullable=True)
    reviewer: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(WatchlistAgentRunLinkRecord, "before_update")
def _reject_watchlist_agent_run_link_update(_mapper, _connection, _target):
    raise ValueError("Watchlist AgentOS run links are append-only")


@event.listens_for(WatchlistAgentRunLinkRecord, "before_delete")
def _reject_watchlist_agent_run_link_delete(_mapper, _connection, _target):
    raise ValueError("Watchlist AgentOS run links are append-only")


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


class LabExecutionRecord(Base):
    """Tenant-private, append-only result from one isolated lab execution."""
    __tablename__ = "lab_execution_records"
    id: Mapped[str] = mapped_column(primary_key=True)
    lab_id: Mapped[str] = mapped_column(ForeignKey("lab_definitions.id"), index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    created_by: Mapped[str]
    created_at: Mapped[str]
    metrics_json: Mapped[dict] = mapped_column(JSON)
    takeaway: Mapped[str | None]


class LabExecutionEvent(Base):
    """Append-only lifecycle event for one tenant-owned lab attempt."""
    __tablename__ = "lab_execution_events"
    id: Mapped[str] = mapped_column(primary_key=True)
    execution_id: Mapped[str] = mapped_column(index=True)
    lab_id: Mapped[str] = mapped_column(ForeignKey("lab_definitions.id"), index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    created_by: Mapped[str]
    created_at: Mapped[str]
    status: Mapped[str]
    reason: Mapped[str | None]


class LabExecutionJobRecord(Base):
    """Mutable queue/lease projection; the immutable lifecycle ledger is authoritative history."""
    __tablename__ = "lab_execution_jobs"
    id: Mapped[str] = mapped_column(primary_key=True)
    lab_id: Mapped[str] = mapped_column(ForeignKey("lab_definitions.id"), index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    created_by: Mapped[str]
    created_at: Mapped[str]
    status: Mapped[str] = mapped_column(index=True)
    attempts: Mapped[int]
    available_at: Mapped[float] = mapped_column(index=True)
    lease_expires_at: Mapped[float | None] = mapped_column(index=True)
    lease_token: Mapped[str | None]
    updated_at: Mapped[float]
    last_error: Mapped[str | None]
    last_failure_class: Mapped[str | None]
    recovery_state: Mapped[str] = mapped_column(default="none")
    replay_of_execution_id: Mapped[str | None] = mapped_column(index=True)


class LabExecutionDispositionRecord(Base):
    """Append-only operator conclusion for one uncertain replay pair."""
    __tablename__ = "lab_execution_dispositions"
    __table_args__ = (UniqueConstraint("source_execution_id", name="uq_lab_disposition_source_execution"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    source_execution_id: Mapped[str] = mapped_column(ForeignKey("lab_execution_jobs.id"), index=True)
    replay_execution_id: Mapped[str] = mapped_column(ForeignKey("lab_execution_jobs.id"), index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    created_by: Mapped[str]
    created_at: Mapped[str]
    outcome: Mapped[str]
    rationale: Mapped[str]
    source_metrics_sha256: Mapped[str | None]
    replay_metrics_sha256: Mapped[str | None]


class LabAuditReviewPacketRecord(Base):
    """Tenant-private verified audit archive retained as review evidence."""
    __tablename__ = "lab_audit_review_packets"
    __table_args__ = (UniqueConstraint("tenant_id", "archive_sha256", name="uq_lab_audit_packet_tenant_archive"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    uploaded_by: Mapped[str]
    created_at: Mapped[str]
    archive_sha256: Mapped[str]
    payload_sha256: Mapped[str]
    manifest_sha256: Mapped[str]
    evidence_class: Mapped[str]
    report_json: Mapped[dict] = mapped_column(JSON)
    report_sha256: Mapped[str]
    archive_json: Mapped[str] = mapped_column(Text)
    entry_count: Mapped[int]
    truncated: Mapped[bool]


@event.listens_for(LabAuditReviewPacketRecord, "before_update")
def _reject_lab_audit_packet_update(_mapper, _connection, _target):
    raise ValueError("Lab audit review packets are append-only")


@event.listens_for(LabAuditReviewPacketRecord, "before_delete")
def _reject_lab_audit_packet_delete(_mapper, _connection, _target):
    raise ValueError("Lab audit review packets are append-only")


class LabAuditReviewDecisionRecord(Base):
    """Append-only independent disposition of a digest-verified audit packet."""
    __tablename__ = "lab_audit_review_decisions"
    id: Mapped[str] = mapped_column(primary_key=True)
    packet_id: Mapped[str] = mapped_column(ForeignKey("lab_audit_review_packets.id"), index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    reviewer: Mapped[str]
    decision: Mapped[str]
    rationale: Mapped[str] = mapped_column(Text)
    packet_sha256: Mapped[str]
    report_sha256: Mapped[str]
    created_at: Mapped[str]


@event.listens_for(LabAuditReviewDecisionRecord, "before_update")
def _reject_lab_audit_review_update(_mapper, _connection, _target):
    raise ValueError("Lab audit review decisions are append-only")


@event.listens_for(LabAuditReviewDecisionRecord, "before_delete")
def _reject_lab_audit_review_delete(_mapper, _connection, _target):
    raise ValueError("Lab audit review decisions are append-only")


class LabAuditDispositionLinkRecord(Base):
    """Immutable provenance link from a verified audit packet to a lab resolution."""
    __tablename__ = "lab_audit_disposition_links"
    __table_args__ = (UniqueConstraint("tenant_id", "packet_id", "disposition_id", name="uq_lab_audit_disposition_link"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    packet_id: Mapped[str] = mapped_column(ForeignKey("lab_audit_review_packets.id"), index=True)
    disposition_id: Mapped[str] = mapped_column(ForeignKey("lab_execution_dispositions.id"), index=True)
    source_execution_id: Mapped[str]
    replay_execution_id: Mapped[str]
    linked_by: Mapped[str]
    created_at: Mapped[str]
    packet_sha256: Mapped[str]
    report_sha256: Mapped[str]
    review_decision_id: Mapped[str] = mapped_column(ForeignKey("lab_audit_review_decisions.id"), index=True)
    review_decision_sha256: Mapped[str]
    disposition_sha256: Mapped[str]
    link_sha256: Mapped[str]


@event.listens_for(LabAuditDispositionLinkRecord, "before_update")
def _reject_lab_audit_disposition_link_update(_mapper, _connection, _target):
    raise ValueError("Lab audit disposition links are append-only")


@event.listens_for(LabAuditDispositionLinkRecord, "before_delete")
def _reject_lab_audit_disposition_link_delete(_mapper, _connection, _target):
    raise ValueError("Lab audit disposition links are append-only")


class LabExecutionQueueStateRecord(Base):
    """Singleton row used to serialize bounded queue admission across database users."""
    __tablename__ = "lab_execution_queue_state"
    id: Mapped[int] = mapped_column(primary_key=True)
    updated_at: Mapped[float]
    active_execution_id: Mapped[str | None]
    active_lease_expires_at: Mapped[float | None]
    last_served_tenant_id: Mapped[str | None]
    drain_mode: Mapped[str] = mapped_column(default="serving")
    drain_requested_at: Mapped[float | None]
    drain_requested_by: Mapped[str | None]


@event.listens_for(LabExecutionRecord, "before_update")
def _reject_lab_execution_update(_mapper, _connection, _target):
    raise ValueError("Lab execution records are append-only")


@event.listens_for(LabExecutionRecord, "before_delete")
def _reject_lab_execution_delete(_mapper, _connection, _target):
    raise ValueError("Lab execution records are append-only")


@event.listens_for(LabExecutionEvent, "before_update")
def _reject_lab_execution_event_update(_mapper, _connection, _target):
    raise ValueError("Lab execution events are append-only")


@event.listens_for(LabExecutionEvent, "before_delete")
def _reject_lab_execution_event_delete(_mapper, _connection, _target):
    raise ValueError("Lab execution events are append-only")


@event.listens_for(LabExecutionDispositionRecord, "before_update")
def _reject_lab_execution_disposition_update(_mapper, _connection, _target):
    raise ValueError("Lab execution dispositions are append-only")


@event.listens_for(LabExecutionDispositionRecord, "before_delete")
def _reject_lab_execution_disposition_delete(_mapper, _connection, _target):
    raise ValueError("Lab execution dispositions are append-only")


class DepartmentRun(Base):
    __tablename__ = "department_runs"
    id: Mapped[str] = mapped_column(primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    created_by: Mapped[str | None] = mapped_column(nullable=True)
    name: Mapped[str]
    blueprint_id: Mapped[str]
    status: Mapped[str]
    total_tokens_used: Mapped[int] = mapped_column(default=0)
    tokens_saved_by_routing: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    events: Mapped[list] = mapped_column(JSON, default=list)


class AgentRunEventRecord(Base):
    """Tenant-bound immutable event in a DepartmentRun's durable timeline."""
    __tablename__ = "agent_run_events"
    id: Mapped[str] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    sequence: Mapped[int]
    event_json: Mapped[dict] = mapped_column(JSON)
    previous_sha256: Mapped[str]
    event_sha256: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    __table_args__ = (UniqueConstraint("run_id", "sequence"),)


def _agent_event_digest(run_id: str, tenant_id: str, sequence: int, event_json: dict, previous: str) -> str:
    payload = json.dumps({"run_id": run_id, "tenant_id": tenant_id, "sequence": sequence,
                          "event": event_json, "previous_sha256": previous},
                         sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _append_agent_run_events(connection, run_id: str, tenant_id: str, events: list, start: int, previous: str) -> None:
    if not events:
        return
    from sqlalchemy import insert
    rows = []
    for sequence, item in enumerate(events, start=start):
        if not isinstance(item, dict):
            raise ValueError("AgentOS run events must be JSON objects")
        digest = _agent_event_digest(run_id, tenant_id, sequence, item, previous)
        rows.append({"id": str(uuid.uuid4()), "run_id": run_id, "tenant_id": tenant_id,
                     "sequence": sequence, "event_json": item, "previous_sha256": previous,
                     "event_sha256": digest, "created_at": datetime.now(timezone.utc)})
        previous = digest
    connection.execute(insert(AgentRunEventRecord.__table__), rows)


def verified_agent_run_event_records(db, run: DepartmentRun) -> list[AgentRunEventRecord]:
    """Return ledger records only after sequence, tenant, hash-chain, and mirror checks."""
    rows = db.query(AgentRunEventRecord).filter_by(run_id=run.id).order_by(AgentRunEventRecord.sequence).all()
    previous = "0" * 64
    events = []
    for sequence, row in enumerate(rows):
        digest = _agent_event_digest(run.id, run.tenant_id, sequence, row.event_json, previous)
        if (row.sequence != sequence or row.tenant_id != run.tenant_id or row.previous_sha256 != previous
                or row.event_sha256 != digest):
            raise ValueError("AgentOS run event ledger verification failed")
        previous = digest
        events.append(row.event_json)
    mirror = run.events or []
    if events[:len(mirror)] != mirror:
        mismatch = next((index for index, pair in enumerate(zip(events, mirror)) if pair[0] != pair[1]), None)
        ledger_tail = events[-1].get("event_type") if events and isinstance(events[-1], dict) else None
        mirror_tail = mirror[-1].get("event_type") if mirror and isinstance(mirror[-1], dict) else None
        raise ValueError(
            "AgentOS run event ledger does not match the compatibility timeline "
            f"(ledger_count={len(events)}, mirror_count={len(mirror)}, first_difference={mismatch}, "
            f"ledger_tail={ledger_tail}, mirror_tail={mirror_tail})"
        )
    return rows


def verified_agent_run_events(db, run: DepartmentRun) -> list[dict]:
    """Return event payloads only after sequence, tenant, hash-chain, and mirror checks."""
    return [row.event_json for row in verified_agent_run_event_records(db, run)]


@event.listens_for(DepartmentRun, "before_insert")
def _ledger_initial_agent_run_events(_mapper, connection, target):
    _append_agent_run_events(connection, target.id, target.tenant_id, target.events or [], 0, "0" * 64)


@event.listens_for(DepartmentRun, "before_update")
def _ledger_appended_agent_run_events(_mapper, connection, target):
    state = sa_inspect(target)
    if state.attrs.tenant_id.history.has_changes():
        raise ValueError("AgentOS run tenant ownership is immutable")
    history = state.attrs.events.history
    if not history.has_changes():
        return
    old_events = history.deleted[0] if history.deleted else []
    new_events = history.added[0] if history.added else target.events or []
    if new_events[:len(old_events)] != old_events:
        raise ValueError("AgentOS run events are append-only; existing history cannot be rewritten")
    if connection.dialect.name == "postgresql":
        connection.execute(
            select(DepartmentRun.id).where(DepartmentRun.id == target.id).with_for_update()
        )
    rows = connection.execute(
        AgentRunEventRecord.__table__.select().where(AgentRunEventRecord.run_id == target.id)
        .order_by(AgentRunEventRecord.sequence)
    ).mappings().all()
    if len(rows) < len(old_events):
        raise ValueError("AgentOS run event ledger is incomplete; refusing event append")
    previous = "0" * 64
    ledger_events = []
    for sequence, row in enumerate(rows):
        expected = _agent_event_digest(target.id, target.tenant_id, sequence, row["event_json"], previous)
        if row["sequence"] != sequence or row["tenant_id"] != target.tenant_id or row["previous_sha256"] != previous or row["event_sha256"] != expected:
            raise ValueError("AgentOS run event ledger verification failed; refusing event append")
        previous = expected
        ledger_events.append(row["event_json"])
    if ledger_events[:len(old_events)] != old_events:
        raise ValueError("AgentOS run event ledger prefix verification failed; refusing event append")
    suffix = new_events[len(old_events):]
    if suffix and ledger_events[-len(suffix):] == suffix:
        suffix = []
    target.events = [*ledger_events, *suffix]
    _append_agent_run_events(connection, target.id, target.tenant_id,
                              suffix, len(ledger_events), previous)


@event.listens_for(AgentRunEventRecord, "before_update")
def _reject_agent_run_event_update(_mapper, _connection, _target):
    raise ValueError("AgentOS run event ledger records are append-only")


@event.listens_for(AgentRunEventRecord, "before_delete")
def _reject_agent_run_event_delete(_mapper, _connection, _target):
    raise ValueError("AgentOS run event ledger records are append-only")


class AgentRunJobRecord(Base):
    """Mutable queue state for a persisted AgentOS execution request."""
    __tablename__ = "agent_run_jobs"
    run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    status: Mapped[str] = mapped_column(default="queued")
    execution_context_json: Mapped[dict] = mapped_column(JSON)
    context_sha256: Mapped[str]
    attempts: Mapped[int] = mapped_column(default=0)
    lease_expires_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    active_started_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    active_wall_time_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    updated_at: Mapped[float] = mapped_column(Float, default=lambda: datetime.now(timezone.utc).timestamp())
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)


class AgentJobCoordinatorRecord(Base):
    """A lockable execution slot in the shared PostgreSQL AgentOS scheduler."""
    __tablename__ = "agent_job_coordinator"
    lock_id: Mapped[int] = mapped_column(primary_key=True)


class AgentTenantJobCoordinatorRecord(Base):
    """A tenant-scoped lockable slot for optional PostgreSQL quotas."""
    __tablename__ = "agent_tenant_job_coordinator"
    tenant_id: Mapped[str] = mapped_column(primary_key=True)
    lock_id: Mapped[int] = mapped_column(primary_key=True)


class AgentSchedulerStateRecord(Base):
    """Mutable singleton cursor used to fairly rotate eligible tenant queues."""
    __tablename__ = "agent_scheduler_state"
    id: Mapped[int] = mapped_column(primary_key=True)
    last_tenant_id: Mapped[str | None] = mapped_column(nullable=True)
    updated_at: Mapped[float] = mapped_column(Float)
    tenant_concurrency_limit: Mapped[int] = mapped_column(default=0)


class AgentRunCancellationRecord(Base):
    """Durable, insert-only cooperative cancellation signal for an AgentOS run."""
    __tablename__ = "agent_run_cancellation_requests"
    run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    requested_by: Mapped[str | None] = mapped_column(nullable=True)
    requested_at: Mapped[str] = mapped_column(default=lambda: datetime.now(timezone.utc).isoformat())


@event.listens_for(AgentRunCancellationRecord, "before_update")
def _reject_agent_run_cancellation_update(_mapper, _connection, _target):
    raise ValueError("Agent run cancellation requests are append-only")


@event.listens_for(AgentRunCancellationRecord, "before_delete")
def _reject_agent_run_cancellation_delete(_mapper, _connection, _target):
    raise ValueError("Agent run cancellation requests are append-only")


class PlatformContractRecord(Base):
    """Insert-only versioned contract artifact emitted by an AgentOS run."""
    __tablename__ = "platform_contract_records"
    id: Mapped[str] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"), index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    # Populated for contracts written by an authenticated human gate; NULL is
    # retained for machine-produced contracts and historical unknown actors.
    authenticated_actor_id: Mapped[str | None] = mapped_column(nullable=True)
    contract_type: Mapped[str]
    sha256: Mapped[str]
    contract_json: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class AtlasFeedbackProposalRecord(Base):
    """Append-only draft linking a tenant AgentOS receipt to Atlas review."""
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
    """Append-only curator decision for an immutable feedback proposal."""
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


class ProviderCallAttemptRecord(Base):
    """Immutable reservation for one provider call, committed before network I/O."""
    __tablename__ = "provider_call_attempts"
    __table_args__ = (UniqueConstraint("run_id", "attempt_index", name="uq_provider_attempt_run_index"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"), index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    budget_contract_sha256: Mapped[str]
    attempt_index: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(ProviderCallAttemptRecord, "before_update")
def _reject_provider_call_attempt_update(_mapper, _connection, _target):
    raise ValueError("Provider call attempt reservations are append-only")


@event.listens_for(ProviderCallAttemptRecord, "before_delete")
def _reject_provider_call_attempt_delete(_mapper, _connection, _target):
    raise ValueError("Provider call attempt reservations are append-only")


class ProviderCallResultRecord(Base):
    """Immutable measured outcome for a reserved provider call."""
    __tablename__ = "provider_call_results"
    attempt_id: Mapped[str] = mapped_column(ForeignKey("provider_call_attempts.id"), primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"), index=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    status: Mapped[str]
    duration_seconds: Mapped[float] = mapped_column(Float)
    duration_source: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(ProviderCallResultRecord, "before_update")
def _reject_provider_call_result_update(_mapper, _connection, _target):
    raise ValueError("Provider call results are append-only")


@event.listens_for(ProviderCallResultRecord, "before_delete")
def _reject_provider_call_result_delete(_mapper, _connection, _target):
    raise ValueError("Provider call results are append-only")


@event.listens_for(PlatformContractRecord, "before_update")
def _reject_platform_contract_update(_mapper, _connection, _target):
    raise ValueError("Platform contract records are append-only")


@event.listens_for(PlatformContractRecord, "before_delete")
def _reject_platform_contract_delete(_mapper, _connection, _target):
    raise ValueError("Platform contract records are append-only")


@event.listens_for(WatchlistObservationRecord, "before_update")
def _reject_watchlist_observation_update(_mapper, _connection, _target):
    raise ValueError("Watchlist observations are append-only")


@event.listens_for(WatchlistObservationRecord, "before_delete")
def _reject_watchlist_observation_delete(_mapper, _connection, _target):
    raise ValueError("Watchlist observations are append-only")


class WorkNodeRecord(Base):
    __tablename__ = "work_nodes"
    id: Mapped[str] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("department_runs.id"))
    tenant_id: Mapped[str] = mapped_column(index=True)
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
    created_by: Mapped[str | None] = mapped_column(nullable=True)
    theme_id: Mapped[str] = mapped_column(ForeignKey("themes.id"))
    decision: Mapped[str]
    reviewer: Mapped[str]
    rationale: Mapped[str] = mapped_column(Text)
    disproof_verified: Mapped[bool] = mapped_column(default=False)
    review_status: Mapped[str]
    claims_allowed: Mapped[bool] = mapped_column(default=False)
    review_ledger_entry_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )


@event.listens_for(MeaningReviewRecord, "before_update")
def _reject_meaning_review_update(_mapper, _connection, _target):
    raise ValueError("Meaning review records are append-only")


@event.listens_for(MeaningReviewRecord, "before_delete")
def _reject_meaning_review_delete(_mapper, _connection, _target):
    raise ValueError("Meaning review records are append-only")


class HardwareEvidenceBundleRecord(Base):
    """Immutable verified measurement package and exact verifier report."""
    __tablename__ = "hardware_evidence_bundles"
    __table_args__ = (UniqueConstraint("tenant_id", "bundle_sha256", name="uq_hw_bundle_tenant_digest"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    bundle_sha256: Mapped[str]
    archive_sha256: Mapped[str]
    verification_report_sha256: Mapped[str]
    verification_report_json: Mapped[dict] = mapped_column(JSON)
    evidence_class: Mapped[str]
    host_attestation: Mapped[str]
    uploaded_by: Mapped[str]
    archive_bytes: Mapped[bytes] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(HardwareEvidenceBundleRecord, "before_update")
def _reject_hardware_evidence_bundle_update(_mapper, _connection, _target):
    raise ValueError("Hardware evidence bundles are append-only")


@event.listens_for(HardwareEvidenceBundleRecord, "before_delete")
def _reject_hardware_evidence_bundle_delete(_mapper, _connection, _target):
    raise ValueError("Hardware evidence bundles are append-only")


class HardwareEvidenceReviewRecord(Base):
    """Append-only, authenticated review tied to exact bundle/report digests."""
    __tablename__ = "hardware_evidence_reviews"
    id: Mapped[str] = mapped_column(primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    bundle_id: Mapped[str] = mapped_column(ForeignKey("hardware_evidence_bundles.id"), index=True)
    bundle_sha256: Mapped[str]
    verification_report_sha256: Mapped[str]
    decision: Mapped[str]
    reviewer: Mapped[str]
    rationale: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(HardwareEvidenceReviewRecord, "before_update")
def _reject_hardware_evidence_review_update(_mapper, _connection, _target):
    raise ValueError("Hardware evidence reviews are append-only")


@event.listens_for(HardwareEvidenceReviewRecord, "before_delete")
def _reject_hardware_evidence_review_delete(_mapper, _connection, _target):
    raise ValueError("Hardware evidence reviews are append-only")


class HardwareEvidenceCandidateLinkRecord(Base):
    """Immutable link from a watchlist candidate to reviewed bundle digests."""
    __tablename__ = "hardware_evidence_candidate_links"
    __table_args__ = (UniqueConstraint("tenant_id", "request_key", name="uq_hw_candidate_tenant_request"),)
    observation_id: Mapped[str] = mapped_column(ForeignKey("watchlist_observations.id"), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    bundle_id: Mapped[str] = mapped_column(ForeignKey("hardware_evidence_bundles.id"), index=True)
    review_id: Mapped[str] = mapped_column(ForeignKey("hardware_evidence_reviews.id"), index=True)
    bundle_sha256: Mapped[str]
    verification_report_sha256: Mapped[str]
    evidence_class: Mapped[str]
    linked_by: Mapped[str]
    request_key: Mapped[str]
    request_sha256: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(HardwareEvidenceCandidateLinkRecord, "before_update")
def _reject_hardware_evidence_candidate_link_update(_mapper, _connection, _target):
    raise ValueError("Hardware evidence candidate links are append-only")


@event.listens_for(HardwareEvidenceCandidateLinkRecord, "before_delete")
def _reject_hardware_evidence_candidate_link_delete(_mapper, _connection, _target):
    raise ValueError("Hardware evidence candidate links are append-only")


class PublicationOutboxRecord(Base):
    """Immutable ledger proposal awaiting a separate local Git/PR publisher."""
    __tablename__ = "publication_outbox"
    id: Mapped[str] = mapped_column(primary_key=True)
    created_by: Mapped[str | None] = mapped_column(nullable=True)
    request_key: Mapped[str] = mapped_column(unique=True, index=True)
    snapshot_sha256: Mapped[str] = mapped_column(unique=True, index=True)
    payload_sha256: Mapped[str]
    record_sha256: Mapped[str]
    base_revision: Mapped[str]
    review_ids: Mapped[list] = mapped_column(JSON)
    payload_json: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(default="queued_for_local_pr")
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(PublicationOutboxRecord, "before_update")
def _reject_publication_outbox_update(_mapper, _connection, _target):
    raise ValueError("Publication outbox records are append-only")


@event.listens_for(PublicationOutboxRecord, "before_delete")
def _reject_publication_outbox_delete(_mapper, _connection, _target):
    raise ValueError("Publication outbox records are append-only")


class WatchlistPublicationOutboxRecord(Base):
    """Frozen, append-only watchlist candidate batch awaiting a Git PR."""
    __tablename__ = "watchlist_publication_outbox"
    __table_args__ = (
        UniqueConstraint("tenant_id", "request_key", name="uq_watchlist_outbox_tenant_request"),
        UniqueConstraint("tenant_id", "snapshot_sha256", name="uq_watchlist_outbox_tenant_snapshot"),
    )
    id: Mapped[str] = mapped_column(primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    created_by: Mapped[str | None] = mapped_column(nullable=True)
    request_key: Mapped[str]
    snapshot_sha256: Mapped[str]
    payload_sha256: Mapped[str]
    record_sha256: Mapped[str]
    base_revision: Mapped[str]
    observation_ids: Mapped[list] = mapped_column(JSON)
    payload_json: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(default="queued_for_local_pr")
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(WatchlistPublicationOutboxRecord, "before_update")
def _reject_watchlist_publication_outbox_update(_mapper, _connection, _target):
    raise ValueError("Watchlist publication outbox records are append-only")


@event.listens_for(WatchlistPublicationOutboxRecord, "before_delete")
def _reject_watchlist_publication_outbox_delete(_mapper, _connection, _target):
    raise ValueError("Watchlist publication outbox records are append-only")


class PublicationDeliveryEventRecord(Base):
    """Append-only publisher and CI observations tied to an immutable proposal."""
    __tablename__ = "publication_delivery_events"
    __table_args__ = (UniqueConstraint("tenant_id", "report_key", name="uq_delivery_tenant_report"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    tenant_id: Mapped[str] = mapped_column(index=True)
    recorded_by: Mapped[str | None] = mapped_column(nullable=True)
    proposal_type: Mapped[str] = mapped_column(index=True)
    proposal_id: Mapped[str] = mapped_column(index=True)
    report_key: Mapped[str]
    event_sha256: Mapped[str]
    event_json: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


@event.listens_for(PublicationDeliveryEventRecord, "before_update")
def _reject_publication_delivery_event_update(_mapper, _connection, _target):
    raise ValueError("Publication delivery events are append-only")


@event.listens_for(PublicationDeliveryEventRecord, "before_delete")
def _reject_publication_delivery_event_delete(_mapper, _connection, _target):
    raise ValueError("Publication delivery events are append-only")


class GitHubWorkflowDeliveryRecord(Base):
    """Minimal durable receipt and lease for one authenticated GitHub delivery."""
    __tablename__ = "github_workflow_deliveries"
    id: Mapped[str] = mapped_column(primary_key=True)  # X-GitHub-Delivery UUID
    payload_sha256: Mapped[str]
    status: Mapped[str] = mapped_column(default="processing")
    attempts: Mapped[int] = mapped_column(default=1)
    lease_expires_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    response_status: Mapped[int | None] = mapped_column(nullable=True)
    response_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[float] = mapped_column(Float)
    updated_at: Mapped[float] = mapped_column(Float)


@event.listens_for(GitHubWorkflowDeliveryRecord, "before_update")
def _reject_github_delivery_identity_update(_mapper, _connection, target):
    state = sa_inspect(target)
    if state.attrs.id.history.has_changes() or state.attrs.payload_sha256.history.has_changes():
        raise ValueError("GitHub delivery identity and payload digest are immutable")


@event.listens_for(GitHubWorkflowDeliveryRecord, "before_delete")
def _reject_github_delivery_delete(_mapper, _connection, _target):
    raise ValueError("GitHub delivery receipts are append-only")


@event.listens_for(PublicationDeliveryEventRecord, "before_update")
def _reject_publication_delivery_event_update(_mapper, _connection, _target):
    raise ValueError("Publication delivery events are append-only")


@event.listens_for(PublicationDeliveryEventRecord, "before_delete")
def _reject_publication_delivery_event_delete(_mapper, _connection, _target):
    raise ValueError("Publication delivery events are append-only")


def _reject_tenant_binding_change(_mapper, _connection, target):
    if sa_inspect(target).attrs.tenant_id.history.has_changes():
        raise ValueError("AgentOS tenant ownership is immutable")


for _tenant_owned_model in (
    DepartmentRun,
    AgentRunJobRecord,
    AgentRunCancellationRecord,
    PlatformContractRecord,
    ProviderCallAttemptRecord,
    ProviderCallResultRecord,
    WorkNodeRecord,
):
    event.listen(_tenant_owned_model, "before_update", _reject_tenant_binding_change)


class CommunityWorkspaceItem(Base):
    """Cloud-synced reading list item, highlight, or note scoped by principal and tenant."""
    __tablename__ = "community_workspace_items"
    __table_args__ = (
        UniqueConstraint("principal_id", "tenant_id", "item_kind", "target_id", name="uq_workspace_principal_target"),
    )
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: str(uuid.uuid4()))
    principal_id: Mapped[str] = mapped_column(String(200), index=True)
    tenant_id: Mapped[str] = mapped_column(String(200), index=True)
    item_kind: Mapped[str] = mapped_column(String(32))
    target_id: Mapped[str] = mapped_column(String(240))
    note: Mapped[str] = mapped_column(Text, default="")
    role_lens: Mapped[str] = mapped_column(String(32), default="reader")
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class CommunityClarityFlag(Base):
    """Community jargon / clarity flag protecting zero-background plain-English standards."""
    __tablename__ = "community_clarity_flags"
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: str(uuid.uuid4()))
    field_id: Mapped[str] = mapped_column(String(160), index=True)
    section_key: Mapped[str] = mapped_column(String(80))
    flagged_phrase: Mapped[str] = mapped_column(String(240))
    suggested_plain_wording: Mapped[str] = mapped_column(Text, default="")
    reporter_id: Mapped[str] = mapped_column(String(200))
    tenant_id: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(32), default="open")
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class CommunityAnnotation(Base):
    """Claim-anchored reader commentary or disproof challenge on a field dossier."""
    __tablename__ = "community_annotations"
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: str(uuid.uuid4()))
    field_id: Mapped[str] = mapped_column(String(160), index=True)
    anchor_key: Mapped[str] = mapped_column(String(120))
    kind: Mapped[str] = mapped_column(String(32))
    body: Mapped[str] = mapped_column(Text)
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    author_id: Mapped[str] = mapped_column(String(200))
    tenant_id: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class ExportKitAudit(Base):
    """Audit trail for distributable whitepaper, slide deck, and executive kit exports."""
    __tablename__ = "export_kit_audits"
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: str(uuid.uuid4()))
    kit_kind: Mapped[str] = mapped_column(String(64))
    target_id: Mapped[str] = mapped_column(String(160))
    format: Mapped[str] = mapped_column(String(32))
    branding_org: Mapped[str | None] = mapped_column(String(200), nullable=True)
    actor_id: Mapped[str] = mapped_column(String(200))
    tenant_id: Mapped[str] = mapped_column(String(200), index=True)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


