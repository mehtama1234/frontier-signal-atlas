"""SQLAlchemy ORM models and interpretation policy for tenant-private local KPIs."""
from __future__ import annotations

from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint, event
from sqlalchemy.orm import Mapped, mapped_column

from .session import Base

LOCAL_KPI_INTERPRETATION_POLICY_V1 = {
    "policy_id": "local-fabric-plan-latency-interpretation",
    "policy_version": "1.0.0",
    "measurement_statistic": "five_sample_median_ms",
    "on_track_boundary": "value <= target_max_ms",
    "watch_boundary": "target_max_ms < value <= breach_above_ms",
    "breach_boundary": "value > breach_above_ms",
    "equality_rule": "threshold_equality_uses_lower_severity_class",
    "invalid_measurement": "reject_missing_nonfinite_or_nonpositive_median",
    "meaning_review_required": True,
    "claims_allowed": False,
}


class LocalKpiRuleRecord(Base):
    __tablename__ = "local_kpi_rules"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    authored_by: Mapped[str] = mapped_column(String)
    created_at: Mapped[str] = mapped_column(String)
    rule_sha256: Mapped[str] = mapped_column(String)
    payload: Mapped[dict] = mapped_column(JSON)


class LocalKpiRuleReviewRecord(Base):
    __tablename__ = "local_kpi_rule_reviews"
    __table_args__ = (UniqueConstraint("rule_id", name="uq_local_kpi_rule_review"),)
    id: Mapped[str] = mapped_column(String, primary_key=True)
    rule_id: Mapped[str] = mapped_column(ForeignKey("local_kpi_rules.id"), nullable=False, index=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    rule_sha256: Mapped[str] = mapped_column(String)
    decision: Mapped[str] = mapped_column(String)
    reviewer: Mapped[str] = mapped_column(String)
    rationale: Mapped[str] = mapped_column(String)
    created_at: Mapped[str] = mapped_column(String)


class LocalKpiOutcomeRecord(Base):
    __tablename__ = "local_kpi_outcomes"
    __table_args__ = (UniqueConstraint("tenant_id", "request_key", name="uq_local_kpi_outcome_request"),)
    id: Mapped[str] = mapped_column(String, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    rule_id: Mapped[str] = mapped_column(ForeignKey("local_kpi_rules.id"), nullable=False, index=True)
    benchmark_id: Mapped[str] = mapped_column(ForeignKey("platform_contract_records.id"), nullable=False)
    # NULL is retained for historical rows; actor identity is never inferred during migration.
    evaluated_by: Mapped[str | None] = mapped_column(String, nullable=True)
    request_key: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[str] = mapped_column(String)
    outcome_sha256: Mapped[str] = mapped_column(String)
    payload: Mapped[dict] = mapped_column(JSON)


class LocalKpiOutcomeReviewRecord(Base):
    __tablename__ = "local_kpi_outcome_reviews"
    __table_args__ = (UniqueConstraint("outcome_id", name="uq_local_kpi_outcome_review"),)
    id: Mapped[str] = mapped_column(String, primary_key=True)
    outcome_id: Mapped[str] = mapped_column(ForeignKey("local_kpi_outcomes.id"), nullable=False, index=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    outcome_sha256: Mapped[str] = mapped_column(String)
    decision: Mapped[str] = mapped_column(String)
    reviewer: Mapped[str] = mapped_column(String)
    rationale: Mapped[str] = mapped_column(String)
    created_at: Mapped[str] = mapped_column(String)


class LocalKpiLabProvenanceLinkRecord(Base):
    """Immutable context link; lab simulation remains distinct from KPI measurement."""
    __tablename__ = "local_kpi_lab_provenance_links"
    __table_args__ = (UniqueConstraint("tenant_id", "outcome_id", "packet_id", name="uq_local_kpi_lab_provenance"),)
    id: Mapped[str] = mapped_column(String, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    outcome_id: Mapped[str] = mapped_column(ForeignKey("local_kpi_outcomes.id"), index=True)
    packet_id: Mapped[str] = mapped_column(ForeignKey("lab_audit_review_packets.id"), index=True)
    packet_sha256: Mapped[str] = mapped_column(String)
    report_sha256: Mapped[str] = mapped_column(String)
    packet_review_id: Mapped[str] = mapped_column(ForeignKey("lab_audit_review_decisions.id"), index=True)
    packet_review_sha256: Mapped[str] = mapped_column(String)
    outcome_sha256: Mapped[str] = mapped_column(String)
    outcome_review_id: Mapped[str] = mapped_column(ForeignKey("local_kpi_outcome_reviews.id"))
    outcome_review_sha256: Mapped[str] = mapped_column(String)
    linked_by: Mapped[str] = mapped_column(String)
    created_at: Mapped[str] = mapped_column(String)
    link_sha256: Mapped[str] = mapped_column(String)


def _reject_update(_mapper, _connection, _target):
    raise ValueError("Local KPI rules, reviews, and outcomes are append-only")


def _reject_delete(_mapper, _connection, _target):
    raise ValueError("Local KPI rules, reviews, and outcomes are append-only")


for _model in (
    LocalKpiRuleRecord,
    LocalKpiRuleReviewRecord,
    LocalKpiOutcomeRecord,
    LocalKpiOutcomeReviewRecord,
    LocalKpiLabProvenanceLinkRecord,
):
    event.listen(_model, "before_update", _reject_update)
    event.listen(_model, "before_delete", _reject_delete)
