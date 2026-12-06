"""Tenant-private review and evaluation of local AgentOS operational KPIs."""
from __future__ import annotations

import hashlib
import json
import logging
import math
import time
from datetime import datetime, timezone
from uuid import NAMESPACE_URL, uuid4, uuid5

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from ..db.models import AgentRunJobRecord, DepartmentRun, LabAuditReviewPacketRecord, LabAuditReviewDecisionRecord, PlatformContractRecord, WorkNodeRecord, verified_agent_run_event_records, verified_agent_run_events
from ..db.session import Base, session
from ..services.agent_dag import (
    _current_local_kpi_followup_context, _producer_revision,
    _validate_platform_contract,
)
from ..services.fabric_router import plan_cluster
from ..services.local_benchmark import benchmark_plan_evaluation, verify_local_benchmark_contract
from ..services.lab_audit_verifier import verify as verify_lab_audit
from ..services.reviewer_auth import atlas_principal_tenant, require_atlas_capability
from ..schemas.fabric import ClusterPlanRequest
from ..schemas.agents import LocalKpiMeasurementAuthorizationInput
from .agents import AgentPlanReviewDecisionRecord

router = APIRouter(prefix="/operations/local-kpis")
logger = logging.getLogger(__name__)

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


for _model in (LocalKpiRuleRecord, LocalKpiRuleReviewRecord, LocalKpiOutcomeRecord, LocalKpiOutcomeReviewRecord, LocalKpiLabProvenanceLinkRecord):
    event.listen(_model, "before_update", _reject_update)
    event.listen(_model, "before_delete", _reject_delete)


class LocalKpiRuleInput(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    target_max_ms: float = Field(gt=0, le=100_000, allow_inf_nan=False)
    breach_above_ms: float = Field(gt=0, le=100_000, allow_inf_nan=False)
    rationale: str = Field(min_length=10, max_length=2000)

    @model_validator(mode="after")
    def ordered_thresholds(self):
        if self.breach_above_ms <= self.target_max_ms:
            raise ValueError("breach_above_ms must be greater than target_max_ms")
        return self


class LocalKpiRuleReviewInput(BaseModel):
    decision: str = Field(pattern="^(accept|reject)$")
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiEvaluateInput(BaseModel):
    benchmark_id: str = Field(min_length=1, max_length=200)
    request_key: str = Field(pattern="^[A-Za-z0-9][A-Za-z0-9._:-]{0,159}$")


def _followup_measurement_records(db, run_id: str, tenant_id: str):
    authorization = db.get(PlatformContractRecord, f"agentos:local-kpi-followup-measurement-authorization:{run_id}")
    measurement = db.get(PlatformContractRecord, f"agentos:local-kpi-followup-measurement:{run_id}")
    for row, contract_type in (
        (authorization, "AgentLocalKpiFollowupMeasurementAuthorization"),
        (measurement, "AgentLocalKpiFollowupMeasurement"),
    ):
        if row is not None and (
            row.tenant_id != tenant_id or row.run_id != run_id or row.contract_type != contract_type
            or _canonical_digest(row.contract_json) != row.sha256
        ):
            raise HTTPException(500, "Stored local KPI measurement contract failed its integrity check")
        if row is not None:
            try:
                _validate_platform_contract(row.contract_json)
            except Exception as exc:
                raise HTTPException(500, "Stored local KPI measurement contract is invalid") from exc
    if measurement is not None:
        benchmark = db.get(PlatformContractRecord, measurement.contract_json.get("benchmark_ref"))
        if (
            benchmark is None or benchmark.tenant_id != tenant_id or benchmark.run_id != run_id
            or benchmark.contract_type != "LocalBenchmarkRun"
            or benchmark.sha256 != measurement.contract_json.get("benchmark_sha256")
            or _canonical_digest(benchmark.contract_json) != benchmark.sha256
            or not verify_local_benchmark_contract(benchmark.contract_json)
        ):
            raise HTTPException(500, "Stored follow-up measurement lost its benchmark link")
    return authorization, measurement


class LocalKpiOutcomeReviewInput(BaseModel):
    decision: str = Field(pattern="^(accept_for_internal_followup|accept_as_resolved|request_revision|reject)$")
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiReplanDecisionInput(BaseModel):
    decision: str = Field(pattern="^(accept_replan|request_more_evidence|reject)$")
    comparison: str = Field(min_length=20, max_length=2000)
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiReplanFabricPlanInput(BaseModel):
    seq_len: int = Field(default=2048, ge=1, le=262144)
    batch_size: int = Field(default=8, ge=1, le=8192)
    output_tokens: int = Field(default=128, ge=1, le=32768)
    ttft_sla_ms: float = Field(default=3000.0, gt=0, allow_inf_nan=False)
    tpot_sla_ms: float = Field(default=50.0, gt=0, allow_inf_nan=False)
    rl_rollout_fraction: float = Field(default=0.25, ge=0, le=1, allow_inf_nan=False)
    reward_noise: float = Field(default=0.0, ge=0, le=1, allow_inf_nan=False)
    device_memory_gb: float = Field(default=80.0, gt=0, le=512, allow_inf_nan=False)


class LocalKpiReplanFabricPlanReviewInput(BaseModel):
    decision: str = Field(pattern="^(accept_plan_meaning|request_revision|reject)$")
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiReplanFabricSimulationAuthorizationInput(BaseModel):
    selected_candidate_id: str = Field(min_length=1, max_length=160)
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiReplanFabricMeasurementAuthorizationInput(BaseModel):
    rationale: str = Field(min_length=10, max_length=2000)


def _canonical_digest(value: dict) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _verified_kpi_interpretation(rule: dict) -> tuple[dict, str]:
    policy = rule.get("interpretation_policy")
    digest = rule.get("interpretation_policy_sha256")
    if policy != LOCAL_KPI_INTERPRETATION_POLICY_V1 or digest != _canonical_digest(LOCAL_KPI_INTERPRETATION_POLICY_V1):
        raise HTTPException(409, "Local KPI rule has missing or unsupported interpretation criteria")
    return policy, digest


def _classify_local_kpi_value(value: float, target: float, breach: float, policy: dict) -> str:
    if not math.isfinite(value) or value <= 0:
        raise HTTPException(409, "Benchmark median is not a finite positive measurement")
    # The policy pins inclusive upper boundaries: equality remains in the
    # lower-severity state, while only strict exceedance enters the next band.
    if policy["on_track_boundary"] == "value <= target_max_ms" and value <= target:
        return "on_track"
    if policy["watch_boundary"] == "target_max_ms < value <= breach_above_ms" and value <= breach:
        return "watch"
    if policy["breach_boundary"] == "value > breach_above_ms" and value > breach:
        return "breach"
    raise HTTPException(409, "Local KPI interpretation criteria do not define this measurement")


def _serialize_rule(rule: LocalKpiRuleRecord, review: LocalKpiRuleReviewRecord | None) -> dict:
    return {
        "id": rule.id, "tenant_id": rule.tenant_id, "authored_by": rule.authored_by,
        "created_at": rule.created_at, "rule_sha256": rule.rule_sha256,
        "review_status": review.decision if review else "awaiting_independent_review",
        "rule": rule.payload,
        "review": ({
            "id": review.id, "decision": review.decision, "reviewer": review.reviewer,
            "rationale": review.rationale, "rule_sha256": review.rule_sha256,
            "created_at": review.created_at,
        } if review else None),
    }


def _serialize_outcome(row: LocalKpiOutcomeRecord, review: LocalKpiOutcomeReviewRecord | None) -> dict:
    return {
        **row.payload, "review_status": review.decision if review else "candidate_unreviewed",
        "id": row.id, "outcome_sha256": row.outcome_sha256,
        "created_at": row.created_at, "evaluated_by": row.evaluated_by,
        "review": ({
            "id": review.id, "decision": review.decision, "reviewer": review.reviewer,
            "rationale": review.rationale, "outcome_sha256": review.outcome_sha256,
            "created_at": review.created_at,
        } if review else None),
    }


def _local_kpi_outcome_integrity_valid(row: LocalKpiOutcomeRecord) -> bool:
    if row.tenant_id != row.payload.get("tenant_id"):
        return False
    if _canonical_digest(row.payload) != row.outcome_sha256:
        return False
    # Old rows have no dedicated actor; do not infer it from their legacy payload.
    return row.evaluated_by is None or row.evaluated_by == row.payload.get("evaluator")


def _require_verified_outcome_evaluator(row: LocalKpiOutcomeRecord) -> str:
    if not _local_kpi_outcome_integrity_valid(row):
        raise HTTPException(409, "Local KPI outcome failed its stored digest or actor consistency check")
    if row.evaluated_by is None:
        raise HTTPException(409, "Cannot continue an independent KPI review because the historical evaluator identity is unknown")
    return row.evaluated_by


def _followup_proposal_id(outcome_id: str) -> str:
    return f"agentos:local-kpi-followup:{outcome_id}"


def _followup_review_id(proposal_id: str) -> str:
    return f"{proposal_id}:review"


def _followup_resolution_id(outcome_id: str) -> str:
    return f"agentos:local-kpi-followup-resolution:{outcome_id}"


def _outcome_reopening_id(resolved_outcome_id: str, trigger_outcome_id: str) -> str:
    key = f"{resolved_outcome_id}:{trigger_outcome_id}".encode("utf-8")
    return f"agentos:local-kpi-outcome-reopening:{hashlib.sha256(key).hexdigest()[:32]}"


def _outcome_replan_decision_id(proposal_id: str) -> str:
    return f"agentos:local-kpi-outcome-replan-decision:{proposal_id}"


def _replan_fabric_plan_id(proposal_id: str) -> str:
    return f"fabric:local-kpi-replan-plan:{hashlib.sha256(proposal_id.encode()).hexdigest()[:24]}"


def _replan_fabric_review_id(plan_id: str) -> str:
    return f"agentos:local-kpi-plan-meaning-review:{hashlib.sha256(plan_id.encode()).hexdigest()[:24]}"


def _replan_fabric_simulation_auth_id(plan_id: str) -> str:
    return f"agentos:local-kpi-fabric-sim-auth:{hashlib.sha256(plan_id.encode()).hexdigest()[:24]}"


def _replan_fabric_simulation_id(plan_id: str) -> str:
    return f"agentos:local-kpi-fabric-simulation:{hashlib.sha256(plan_id.encode()).hexdigest()[:24]}"


def _replan_fabric_measurement_auth_id(plan_id: str) -> str:
    return f"agentos:local-kpi-fabric-measurement-auth:{hashlib.sha256(plan_id.encode()).hexdigest()[:24]}"


def _replan_fabric_measurement_id(plan_id: str) -> str:
    return f"agentos:local-kpi-fabric-measurement:{hashlib.sha256(plan_id.encode()).hexdigest()[:24]}"


def _replan_fabric_measurement_summary_id(plan_id: str) -> str:
    return f"agentos:local-kpi-fabric-measurement-summary:{hashlib.sha256(plan_id.encode()).hexdigest()[:24]}"


def _verified_repeat_measurement_for_outcome(db, outcome: LocalKpiOutcomeRecord, tenant_id: str):
    benchmark, _ = _verified_local_benchmark(db, outcome.benchmark_id, tenant_id)
    source = benchmark.contract_json
    if not source.get("proposal_ref"):
        return None
    authorization = db.get(PlatformContractRecord, source.get("measurement_authorization_ref"))
    if authorization is not None and authorization.contract_type == "AgentLocalKpiReplanFabricMeasurementAuthorization":
        summary = db.get(PlatformContractRecord, _replan_fabric_measurement_summary_id(source["plan_ref"]))
        proposal = db.get(PlatformContractRecord, source.get("proposal_ref"))
        if (
            summary is None or proposal is None or proposal.tenant_id != tenant_id
            or proposal.contract_type != "AgentLocalKpiFollowupProposal"
            or summary.tenant_id != tenant_id or summary.contract_type != "AgentLocalKpiReplanFabricMeasurement"
            or _canonical_digest(summary.contract_json) != summary.sha256
            or summary.contract_json.get("benchmark_ref") != benchmark.id
            or summary.contract_json.get("benchmark_sha256") != benchmark.sha256
            or summary.contract_json.get("proposal_ref") != proposal.id
            or summary.contract_json.get("proposal_sha256") != proposal.sha256
            or summary.contract_json.get("source_outcome_ref") != source.get("outcome_ref")
            or summary.contract_json.get("rule_ref") != outcome.payload.get("rule_ref")
            or summary.contract_json.get("measurement_authorization_ref") != authorization.id
            or summary.contract_json.get("measurement_authorization_sha256") != authorization.sha256
        ):
            raise HTTPException(409, "Replan KPI measurement lost its durable outcome lineage")
        _verified_followup_outcome(db, proposal, tenant_id)
        proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
        if proposal_review is None or proposal_review.contract_json.get("decision") != "accept_for_internal_followup":
            raise HTTPException(409, "Replan KPI measurement lost its independently accepted source proposal")
        return benchmark, summary, proposal
    run_id = source.get("run_id")
    _, measurement = _followup_measurement_records(db, run_id, tenant_id)
    if measurement is None:
        raise HTTPException(409, "Repeat KPI result has no digest-pinned follow-up measurement")
    contract = measurement.contract_json
    proposal = db.get(PlatformContractRecord, contract.get("proposal_ref"))
    if (
        contract.get("benchmark_ref") != benchmark.id
        or contract.get("benchmark_sha256") != benchmark.sha256
        or contract.get("rule_ref") != outcome.payload.get("rule_ref")
        or contract.get("outcome_ref") != source.get("outcome_ref")
        or contract.get("outcome_sha256") != source.get("outcome_sha256")
        or contract.get("proposal_ref") != source.get("proposal_ref")
        or contract.get("proposal_sha256") != source.get("proposal_sha256")
        or proposal is None or proposal.tenant_id != tenant_id
        or proposal.sha256 != contract.get("proposal_sha256")
    ):
        raise HTTPException(409, "Repeat KPI measurement does not match its pinned proposal and benchmark lineage")
    _verified_followup_outcome(db, proposal, tenant_id)
    review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
    if review is None or review.contract_json.get("decision") != "accept_for_internal_followup":
        raise HTTPException(409, "Repeat KPI result lost its independently accepted proposal")
    return benchmark, measurement, proposal


def _verified_followup_resolution(db, outcome: LocalKpiOutcomeRecord, tenant_id: str):
    record = db.get(PlatformContractRecord, _followup_resolution_id(outcome.id))
    if record is None:
        return None
    contract = record.contract_json
    try:
        _validate_platform_contract(contract)
    except Exception as exc:
        raise HTTPException(500, "Stored local KPI follow-up resolution contract is invalid") from exc
    review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id,
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    ))
    if (
        record.tenant_id != tenant_id or record.contract_type != "AgentLocalKpiFollowupResolution"
        or record.run_id != outcome.payload.get("run_id")
        or _canonical_digest(contract) != record.sha256
        or contract.get("id") != record.id
        or contract.get("tenant_id") != tenant_id
        or contract.get("outcome_ref") != outcome.id
        or contract.get("outcome_sha256") != outcome.outcome_sha256
        or review is None or review.id != contract.get("outcome_review_id")
        or review.outcome_sha256 != outcome.outcome_sha256
        or review.reviewer != contract.get("reviewer_id")
        or review.decision != contract.get("review_decision")
        or review.rationale != contract.get("review_rationale")
    ):
        raise HTTPException(500, "Stored local KPI follow-up resolution lost its outcome review link")
    if contract.get("resolution") == "resolved":
        if (
            outcome.payload.get("state") != "on_track"
            or review.decision != "accept_as_resolved"
            or contract.get("continuation_proposal_ref") is not None
            or contract.get("continuation_proposal_sha256") is not None
        ):
            raise HTTPException(500, "Stored resolved KPI outcome conflicts with its reviewed state")
    elif (
        outcome.payload.get("state") != "breach"
        or review.decision != "accept_for_internal_followup"
    ):
        raise HTTPException(500, "Stored persistent KPI breach conflicts with its reviewed state")
    try:
        repeat_lineage = _verified_repeat_measurement_for_outcome(db, outcome, tenant_id)
    except HTTPException as exc:
        raise HTTPException(500, "Stored local KPI follow-up resolution lost its repeat measurement lineage") from exc
    if repeat_lineage is None:
        raise HTTPException(500, "Stored local KPI follow-up resolution points to a non-repeat outcome")
    benchmark, measurement, preceding = repeat_lineage
    if (
        benchmark is None
        or contract.get("preceding_proposal_ref") != preceding.id
        or contract.get("preceding_proposal_sha256") != preceding.sha256
        or contract.get("repeat_measurement_ref") != measurement.id
        or contract.get("repeat_measurement_sha256") != measurement.sha256
        or contract.get("repeat_benchmark_ref") != benchmark.id
        or contract.get("repeat_benchmark_sha256") != benchmark.sha256
    ):
        raise HTTPException(500, "Stored local KPI follow-up resolution has stale source pins")
    continuation_id = contract.get("continuation_proposal_ref")
    continuation = db.get(PlatformContractRecord, continuation_id) if continuation_id else None
    if contract.get("resolution") == "resolved":
        if continuation is not None:
            raise HTTPException(500, "Resolved local KPI outcome unexpectedly has a continuation proposal")
    else:
        if (
            continuation is None or continuation.tenant_id != tenant_id
            or continuation.contract_type != "AgentLocalKpiFollowupProposal"
            or continuation.sha256 != contract.get("continuation_proposal_sha256")
            or _canonical_digest(continuation.contract_json) != continuation.sha256
            or continuation.contract_json.get("continuation_of") != preceding.id
            or continuation.contract_json.get("continuation_of_sha256") != preceding.sha256
            or continuation.contract_json.get("repeat_measurement_ref") != measurement.id
            or continuation.contract_json.get("repeat_measurement_sha256") != measurement.sha256
            or continuation.contract_json.get("outcome_ref") != outcome.id
            or continuation.contract_json.get("outcome_sha256") != outcome.outcome_sha256
        ):
            raise HTTPException(500, "Persistent local KPI breach lost its digest-pinned continuation proposal")
        _verified_followup_outcome(db, continuation, tenant_id)
    return contract


def _verified_kpi_outcome_reopening(db, record: PlatformContractRecord, tenant_id: str):
    contract = record.contract_json
    try:
        _validate_platform_contract(contract)
    except Exception as exc:
        raise HTTPException(500, "Stored local KPI reopening contract is invalid") from exc
    closed = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.id == contract.get("resolved_outcome_ref"),
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ))
    trigger = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.id == contract.get("trigger_outcome_ref"),
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ))
    review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == trigger.id,
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    )) if trigger else None
    resolution = _verified_followup_resolution(db, closed, tenant_id) if closed else None
    resolution_record = db.get(PlatformContractRecord, _followup_resolution_id(closed.id)) if closed else None
    trigger_benchmark, _ = _verified_local_benchmark(db, trigger.benchmark_id, tenant_id) if trigger else (None, None)
    proposal = db.get(PlatformContractRecord, contract.get("follow_up_proposal_ref"))
    if (
        record.tenant_id != tenant_id or record.contract_type != "AgentLocalKpiOutcomeReopening"
        or _canonical_digest(contract) != record.sha256
        or contract.get("id") != record.id
        or contract.get("tenant_id") != tenant_id
        or closed is None or trigger is None
        or closed.rule_id != trigger.rule_id or closed.created_at >= trigger.created_at
        or closed.outcome_sha256 != contract.get("resolved_outcome_sha256")
        or resolution is None or resolution.get("resolution") != "resolved"
        or contract.get("resolution_ref") != _followup_resolution_id(closed.id)
        or resolution_record is None or contract.get("resolution_sha256") != resolution_record.sha256
        or trigger_benchmark is None
        or trigger_benchmark.contract_json.get("created_at", "") <= resolution.get("created_at", "")
        or not _local_kpi_outcome_integrity_valid(trigger)
        or trigger.outcome_sha256 != contract.get("trigger_outcome_sha256")
        or trigger.payload.get("state") != "breach"
        or review is None or review.id != contract.get("trigger_review_id")
        or review.outcome_sha256 != trigger.outcome_sha256
        or review.decision != "accept_for_internal_followup"
        or review.reviewer == trigger.evaluated_by
        or review.reviewer != contract.get("reviewer_id")
        or review.rationale != contract.get("review_rationale")
        or proposal is None or proposal.tenant_id != tenant_id
        or proposal.sha256 != contract.get("follow_up_proposal_sha256")
        or proposal.contract_json.get("outcome_ref") != trigger.id
        or proposal.contract_json.get("outcome_sha256") != trigger.outcome_sha256
        or _canonical_digest(proposal.contract_json) != proposal.sha256
    ):
        raise HTTPException(500, "Stored local KPI reopening lost its reviewed evidence or replanning link")
    _verified_followup_outcome(db, proposal, tenant_id)
    return contract


def _record_reopening_for_accepted_breach(db, trigger: LocalKpiOutcomeRecord, review: LocalKpiOutcomeReviewRecord,
                                          proposal: PlatformContractRecord, tenant_id: str):
    candidates = list(db.scalars(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
        LocalKpiOutcomeRecord.rule_id == trigger.rule_id,
        LocalKpiOutcomeRecord.created_at < trigger.created_at,
    ).order_by(LocalKpiOutcomeRecord.created_at.desc(), LocalKpiOutcomeRecord.id.desc())))
    for closed in candidates:
        closed = db.scalar(select(LocalKpiOutcomeRecord).where(
            LocalKpiOutcomeRecord.id == closed.id,
            LocalKpiOutcomeRecord.tenant_id == tenant_id,
        ).with_for_update())
        if closed is None:
            continue
        resolution = _verified_followup_resolution(db, closed, tenant_id)
        if resolution is None or resolution.get("resolution") != "resolved":
            continue
        trigger_benchmark, _ = _verified_local_benchmark(db, trigger.benchmark_id, tenant_id)
        if trigger_benchmark.contract_json.get("created_at", "") <= resolution.get("created_at", ""):
            continue
        reopening_id = _outcome_reopening_id(closed.id, trigger.id)
        record = db.get(PlatformContractRecord, reopening_id)
        if record is not None:
            return _verified_kpi_outcome_reopening(db, record, tenant_id)
        already_reopened = list(db.scalars(select(PlatformContractRecord).where(
            PlatformContractRecord.tenant_id == tenant_id,
            PlatformContractRecord.contract_type == "AgentLocalKpiOutcomeReopening",
        )))
        existing_for_closed = next((item for item in already_reopened
                                    if item.contract_json.get("resolved_outcome_ref") == closed.id), None)
        if existing_for_closed:
            _verified_kpi_outcome_reopening(db, existing_for_closed, tenant_id)
            return None
        resolution_record = db.get(PlatformContractRecord, _followup_resolution_id(closed.id))
        contract = {
            "contract_type": "AgentLocalKpiOutcomeReopening", "contract_version": "1.9.0",
            "id": reopening_id, "created_at": datetime.now(timezone.utc).isoformat(),
            "producer": {
                "system": "agentos", "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
                "revision": _producer_revision(),
            },
            "tenant_id": tenant_id,
            "resolved_outcome_ref": closed.id, "resolved_outcome_sha256": closed.outcome_sha256,
            "resolution_ref": resolution_record.id, "resolution_sha256": resolution_record.sha256,
            "trigger_outcome_ref": trigger.id, "trigger_outcome_sha256": trigger.outcome_sha256,
            "trigger_review_id": review.id, "reviewer_id": review.reviewer,
            "review_decision": review.decision, "review_rationale": review.rationale,
            "follow_up_proposal_ref": proposal.id, "follow_up_proposal_sha256": proposal.sha256,
            "state": "reopened_for_internal_followup",
            "evidence_class": "local_measured_unattested", "provider_calls": 0,
            "external_writes": 0, "execution_authorized": False,
            "deployment_authorized": False, "claims_allowed": False,
        }
        _validate_platform_contract(contract)
        record = PlatformContractRecord(
            id=reopening_id, run_id=trigger.payload["run_id"], tenant_id=tenant_id,
            contract_type=contract["contract_type"], sha256=_canonical_digest(contract), contract_json=contract,
        )
        db.add(record)
        return contract
    return None


def _reopening_for_trigger(db, trigger: LocalKpiOutcomeRecord, tenant_id: str):
    rows = db.scalars(select(PlatformContractRecord).where(
        PlatformContractRecord.tenant_id == tenant_id,
        PlatformContractRecord.contract_type == "AgentLocalKpiOutcomeReopening",
    ))
    for record in rows:
        if record.contract_json.get("trigger_outcome_ref") == trigger.id:
            return _verified_kpi_outcome_reopening(db, record, tenant_id)
    return None


def _verified_local_kpi_replan_decision(db, record: PlatformContractRecord, tenant_id: str):
    contract = record.contract_json
    try:
        _validate_platform_contract(contract)
    except Exception as exc:
        raise HTTPException(500, "Stored local KPI replan decision contract is invalid") from exc
    reopening_record = db.get(PlatformContractRecord, contract.get("reopening_ref"))
    reopening = _verified_kpi_outcome_reopening(db, reopening_record, tenant_id) if reopening_record else None
    proposal = db.get(PlatformContractRecord, contract.get("proposal_ref"))
    proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id)) if proposal else None
    trigger = db.get(LocalKpiOutcomeRecord, reopening.get("trigger_outcome_ref")) if reopening else None
    closed = db.get(LocalKpiOutcomeRecord, reopening.get("resolved_outcome_ref")) if reopening else None
    prior_resolution = db.get(PlatformContractRecord, reopening.get("resolution_ref")) if reopening else None
    trigger_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == trigger.id,
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    )) if trigger else None
    prior_resolution_contract = _verified_followup_resolution(db, closed, tenant_id) if closed else None
    rule = db.get(LocalKpiRuleRecord, trigger.rule_id) if trigger else None
    if (
        record.tenant_id != tenant_id or record.contract_type != "AgentLocalKpiOutcomeReplanDecision"
        or record.id != _outcome_replan_decision_id(contract.get("proposal_ref", ""))
        or _canonical_digest(contract) != record.sha256
        or (record.authenticated_actor_id is not None
            and record.authenticated_actor_id != contract.get("reviewer_id"))
        or contract.get("id") != record.id or contract.get("tenant_id") != tenant_id
        or reopening is None or contract.get("reopening_ref") != reopening_record.id
        or contract.get("reopening_sha256") != reopening_record.sha256
        or proposal is None or proposal.tenant_id != tenant_id
        or proposal.sha256 != contract.get("proposal_sha256")
        or proposal.contract_json.get("outcome_ref") != reopening.get("trigger_outcome_ref")
        or _canonical_digest(proposal.contract_json) != proposal.sha256
        or proposal_review is None or proposal_review.tenant_id != tenant_id
        or proposal_review.contract_type != "AgentLocalKpiFollowupReview"
        or _canonical_digest(proposal_review.contract_json) != proposal_review.sha256
        or proposal_review.id != contract.get("proposal_review_ref")
        or proposal_review.contract_json.get("decision") != "accept_for_internal_followup"
        or proposal_review.sha256 != contract.get("proposal_review_sha256")
        or trigger is None or closed is None or prior_resolution is None
        or prior_resolution_contract is None or prior_resolution_contract.get("resolution") != "resolved"
        or contract.get("resolved_outcome_ref") != closed.id
        or contract.get("resolved_outcome_sha256") != closed.outcome_sha256
        or contract.get("resolution_ref") != prior_resolution.id
        or contract.get("resolution_sha256") != prior_resolution.sha256
        or contract.get("trigger_outcome_ref") != trigger.id
        or contract.get("trigger_outcome_sha256") != trigger.outcome_sha256
        or trigger_review is None or trigger_review.id != contract.get("trigger_review_id")
        or trigger_review.reviewer != reopening.get("reviewer_id")
        or contract.get("decision") not in {"accept_replan", "request_more_evidence", "reject"}
        or contract.get("replan_allowed") is not (contract.get("decision") == "accept_replan")
        or contract.get("reviewer_id") in {
            trigger.evaluated_by, trigger_review.reviewer,
            proposal.contract_json.get("authored_by"), proposal_review.contract_json.get("reviewer_id"),
            prior_resolution_contract.get("reviewer_id"), rule.authored_by if rule else None,
        }
    ):
        raise HTTPException(500, "Stored local KPI replan decision lost its independent pinned comparison")
    return contract


@router.post("/follow-ups/{proposal_id}/replan-decisions", status_code=201)
def review_local_kpi_replan_decision(
    proposal_id: str, body: LocalKpiReplanDecisionInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local AgentOS follow-up proposal")
    proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
    if (
        proposal_review is None or proposal_review.tenant_id != tenant_id
        or proposal_review.contract_type != "AgentLocalKpiFollowupReview"
        or _canonical_digest(proposal_review.contract_json) != proposal_review.sha256
        or proposal_review.contract_json.get("decision") != "accept_for_internal_followup"
    ):
        raise HTTPException(409, "An independently accepted follow-up proposal is required before replan review")
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    _require_verified_outcome_evaluator(outcome)
    reopening = _reopening_for_trigger(db, outcome, tenant_id)
    if reopening is None or proposal.id != reopening.get("follow_up_proposal_ref"):
        raise HTTPException(409, "Only a proposal linked to a verified reopening can receive this replan decision")
    record_id = _outcome_replan_decision_id(proposal.id)
    existing = db.get(PlatformContractRecord, record_id)
    if existing is not None:
        saved = _verified_local_kpi_replan_decision(db, existing, tenant_id)
        if (existing.authenticated_actor_id is None
                or existing.authenticated_actor_id != saved.get("reviewer_id")):
            raise HTTPException(409, "Stored KPI replan decision has unknown or inconsistent authenticated reviewer attribution")
        if (
            existing.authenticated_actor_id == reviewer and saved.get("decision") == body.decision
            and saved.get("comparison") == body.comparison.strip()
            and saved.get("rationale") == body.rationale.strip()
        ):
            return {**saved, "authenticated_reviewer_id": existing.authenticated_actor_id}
        raise HTTPException(409, "This reopening already has an append-only AgentOS replan decision")
    closed = db.get(LocalKpiOutcomeRecord, reopening["resolved_outcome_ref"])
    resolution = db.get(PlatformContractRecord, reopening["resolution_ref"])
    trigger_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id,
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    ))
    rule = db.get(LocalKpiRuleRecord, outcome.rule_id)
    independent_from = {
        outcome.evaluated_by, trigger_review.reviewer if trigger_review else None,
        proposal.contract_json.get("authored_by"), proposal_review.contract_json.get("reviewer_id"),
        rule.authored_by if rule else None,
        _verified_followup_resolution(db, closed, tenant_id).get("reviewer_id") if closed else None,
    }
    if reviewer in independent_from:
        raise HTTPException(403, "The replan decision must come from a reviewer independent of the evidence and prior gates")
    now = datetime.now(timezone.utc).isoformat()
    contract = {
        "contract_type": "AgentLocalKpiOutcomeReplanDecision", "contract_version": "1.9.0",
        "id": record_id, "created_at": now,
        "producer": {
            "system": "agentos", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": _producer_revision(),
        },
        "tenant_id": tenant_id,
        "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "proposal_review_ref": proposal_review.id, "proposal_review_sha256": proposal_review.sha256,
        "reopening_ref": _outcome_reopening_id(closed.id, outcome.id),
        "reopening_sha256": _canonical_digest(reopening),
        "resolved_outcome_ref": closed.id, "resolved_outcome_sha256": closed.outcome_sha256,
        "resolution_ref": resolution.id, "resolution_sha256": resolution.sha256,
        "trigger_outcome_ref": outcome.id, "trigger_outcome_sha256": outcome.outcome_sha256,
        "trigger_review_id": trigger_review.id,
        "decision": body.decision, "comparison": body.comparison.strip(),
        "rationale": body.rationale.strip(), "reviewer_id": reviewer,
        "replan_allowed": body.decision == "accept_replan",
        "provider_calls": 0, "external_writes": 0,
        "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(contract)
    record = PlatformContractRecord(
        id=record_id, run_id=outcome.payload["run_id"], tenant_id=tenant_id,
        authenticated_actor_id=reviewer,
        contract_type=contract["contract_type"], sha256=_canonical_digest(contract), contract_json=contract,
    )
    db.add(record)
    db.commit()
    return {**contract, "authenticated_reviewer_id": reviewer}


def _verified_local_kpi_replan_fabric_plan(db, proposal: PlatformContractRecord, tenant_id: str):
    decision_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(proposal.id))
    decision = _verified_local_kpi_replan_decision(db, decision_record, tenant_id) if decision_record else None
    plan_id = _replan_fabric_plan_id(proposal.id)
    plan_record = db.get(PlatformContractRecord, plan_id)
    if decision is None or not decision.get("replan_allowed") or plan_record is None:
        return None, None
    plan = plan_record.contract_json
    extension = plan.get("extensions", {}).get("rooflineos", {}).get("local_kpi_replan", {})
    try:
        _validate_platform_contract(plan)
        mission_record = db.get(PlatformContractRecord, extension.get("mission_ref"))
        evidence_record = db.get(PlatformContractRecord, extension.get("evidence_ref"))
        if mission_record is None or evidence_record is None:
            raise ValueError("Fabric plan mission or evidence record is missing")
        _validate_platform_contract(mission_record.contract_json)
        _validate_platform_contract(evidence_record.contract_json)
    except Exception as exc:
        raise HTTPException(500, "Stored local KPI replan Fabric plan is invalid") from exc
    reopening_record = db.get(PlatformContractRecord, decision["reopening_ref"])
    evidence_contract = evidence_record.contract_json
    mission_contract = mission_record.contract_json
    if (
        plan_record.tenant_id != tenant_id or plan_record.contract_type != "PlanBundle"
        or plan_record.id != plan_id or _canonical_digest(plan) != plan_record.sha256
        or plan_record.run_id != proposal.run_id
        or plan.get("id") != plan_id or plan.get("selected_candidate_id") is not None
        or plan.get("approval_required") is not True
        or plan.get("extensions", {}).get("rooflineos", {}).get("telemetry_mode") != "simulated_physics_kernel"
        or plan.get("extensions", {}).get("rooflineos", {}).get("claims_allowed") is not False
        or extension.get("meaning_review_required") is not True
        or extension.get("proposal_ref") != proposal.id
        or extension.get("proposal_sha256") != proposal.sha256
        or extension.get("replan_decision_ref") != decision["id"]
        or extension.get("replan_decision_sha256") != decision_record.sha256
        or extension.get("reopening_ref") != decision["reopening_ref"]
        or extension.get("reopening_sha256") != decision["reopening_sha256"]
        or plan.get("mission_ref") != mission_record.id
        or plan.get("mission_sha256") != mission_record.sha256
        or mission_record.contract_type != "MissionSpec" or _canonical_digest(mission_record.contract_json) != mission_record.sha256
        or evidence_record.contract_type != "EvidenceBundle" or _canonical_digest(evidence_record.contract_json) != evidence_record.sha256
        or evidence_record.sha256 != extension.get("evidence_sha256")
        or mission_contract.get("evidence_bundle_refs") != [evidence_record.id]
        or not evidence_contract.get("claims") or evidence_contract["claims"][0].get("claims_allowed") is not False
        or mission_record.tenant_id != tenant_id or evidence_record.tenant_id != tenant_id
        or mission_record.run_id != proposal.run_id or evidence_record.run_id != proposal.run_id
        or reopening_record is None or reopening_record.sha256 != decision["reopening_sha256"]
        or extension.get("source_benchmark_ref") != proposal.contract_json.get("benchmark_ref")
        or extension.get("source_benchmark_sha256") != proposal.contract_json.get("benchmark_sha256")
        or len(plan.get("candidates", [])) < 2
        or any(metric.get("evidence_class") != "simulated"
               for candidate in plan.get("candidates", []) for metric in candidate.get("metrics", []))
    ):
        raise HTTPException(500, "Stored Fabric plan no longer matches its accepted replan and evidence pins")
    request_data = extension.get("simulation_request")
    try:
        if not isinstance(request_data, dict):
            raise ValueError("Missing simulation request")
        replayed = plan_cluster(ClusterPlanRequest(**request_data), include_candidate_scenarios=True)
        feasible = {
            (item["precision"], item["kv_compression"], item["disaggregate"], item["draft_model"], item["kl_beta"]): item
            for item in replayed["candidate_scenarios"]
            if item["kv_gb_per_step"] <= request_data["device_memory_gb"]
        }
    except Exception as exc:
        raise HTTPException(500, "Stored Fabric simulation assumptions cannot be replayed") from exc
    expected_assumptions = [
        "All performance estimates are deterministic simulations, not measurements.",
        "The memory ceiling is operator-supplied and does not verify a physical device.",
        "The source local KPI measures planner computation only, not target model performance.",
    ]
    expected_verification = [
        "Independently review the comparison and assumptions before authorizing any simulation.",
        "Replace estimates with a named benchmark on a verified environment before making performance claims.",
    ]
    profile = mission_contract.get("workload", {}).get("profile", {})
    constraints = {item.get("name"): item.get("value") for item in mission_contract.get("constraints", [])}
    evidence_sources = evidence_contract.get("sources", [])
    if (
        profile.get("context_tokens") != request_data.get("seq_len")
        or constraints != {"ttft_ms": request_data.get("ttft_sla_ms"), "tpot_ms": request_data.get("tpot_sla_ms"), "device_memory_gb": request_data.get("device_memory_gb")}
        or not any(item.get("name") == "device_memory_gb" and item.get("hard_limit") is True for item in mission_contract.get("constraints", []))
        or evidence_contract.get("claims")[0].get("support_source_ids") != [decision["id"]]
        or len(evidence_sources) != 1 or evidence_sources[0].get("source_id") != decision["id"]
        or evidence_sources[0].get("sha256") != decision_record.sha256
        or mission_contract.get("outcome") != "Enumerate simulated candidates under the accepted replan comparison: " + decision["comparison"]
    ):
        raise HTTPException(500, "Fabric mission or evidence meaning no longer matches the accepted replan")
    if not 2 <= len(plan["candidates"]) <= 8:
        raise HTTPException(500, "Stored Fabric plan candidate count is outside its bounded contract")
    signatures = set()
    for candidate in plan["candidates"]:
        component = (candidate.get("components") or [{}])[0]
        signature = (component.get("precision"), component.get("kv_compression"), component.get("disaggregate"), component.get("draft_model"), component.get("kl_beta"))
        scenario = feasible.get(signature)
        signatures.add(signature)
        metrics = {metric.get("metric"): metric for metric in candidate.get("metrics", [])}
        token = hashlib.sha256(json.dumps([proposal.id, *signature], separators=(",", ":")).encode()).hexdigest()[:20]
        expected_metrics = (("ttft_ms", "ttft_ms"), ("tpot_ms", "tpot_ms"), ("tokens_per_sec", "tokens_per_sec"), ("kv_gb_per_step", "kv_gb_per_step"))
        if (
            scenario is None or candidate["candidate_id"] != f"fabric:kpi-replan-candidate:{token}"
            or len(candidate.get("components", [])) != 1 or len(metrics) != 4
            or component.get("device_memory_gb") != request_data.get("device_memory_gb")
            or component.get("simulated_feasible") is not True
            or candidate.get("assumptions") != expected_assumptions
            or candidate.get("verification_plan") != expected_verification
            or any(metrics.get(name, {}).get("value") != scenario[key]
                   or metrics.get(name, {}).get("evidence_class") != "simulated"
                   for name, key in expected_metrics)
        ):
            raise HTTPException(500, "Stored Fabric candidate differs from deterministic replay")
    if len(signatures) != len(plan["candidates"]):
        raise HTTPException(500, "Stored Fabric plan repeats a candidate scenario")
    review_record = db.get(PlatformContractRecord, _replan_fabric_review_id(plan_id))
    review = None
    if review_record:
        review = review_record.contract_json
        try:
            _validate_platform_contract(review)
        except Exception as exc:
            raise HTTPException(500, "Stored Fabric plan meaning review is invalid") from exc
        if (
            review_record.tenant_id != tenant_id or review_record.contract_type != "AgentLocalKpiReplanFabricPlanReview"
            or review_record.id != _replan_fabric_review_id(plan_id)
            or _canonical_digest(review) != review_record.sha256
            or (review_record.authenticated_actor_id is not None
                and review_record.authenticated_actor_id != review.get("reviewer_id"))
            or review.get("plan_ref") != plan_id or review.get("plan_sha256") != plan_record.sha256
            or review.get("proposal_ref") != proposal.id or review.get("proposal_sha256") != proposal.sha256
            or review.get("replan_decision_ref") != decision["id"]
            or review.get("replan_decision_sha256") != decision_record.sha256
            or review.get("reviewer_id") == extension.get("authored_by")
            or review.get("reviewer_id") == decision.get("reviewer_id")
            or review.get("local_simulation_authorized") is not False
        ):
            raise HTTPException(500, "Fabric plan meaning review lost its independent pinned plan")
        outcome = _verified_followup_outcome(db, proposal, tenant_id)
        outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
            LocalKpiOutcomeReviewRecord.outcome_id == outcome.id,
            LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
        ))
        proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
        rule = db.get(LocalKpiRuleRecord, outcome.rule_id)
        resolved = db.get(LocalKpiOutcomeRecord, decision["resolved_outcome_ref"])
        resolution = _verified_followup_resolution(db, resolved, tenant_id) if resolved else None
        if review.get("reviewer_id") in {
            outcome.evaluated_by, outcome_review.reviewer if outcome_review else None,
            proposal.contract_json.get("authored_by"), proposal_review.contract_json.get("reviewer_id") if proposal_review else None,
            rule.authored_by if rule else None, resolution.get("reviewer_id") if resolution else None,
        }:
            raise HTTPException(500, "Fabric Plan Meaning Review was not independent of its source evidence")
    return plan, review


@router.post("/follow-ups/{proposal_id}/replan-fabric-plans", status_code=201)
def create_local_kpi_replan_fabric_plan(
    proposal_id: str, body: LocalKpiReplanFabricPlanInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local AgentOS follow-up proposal")
    decision_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(proposal.id))
    decision = _verified_local_kpi_replan_decision(db, decision_record, tenant_id) if decision_record else None
    if decision is None or decision.get("decision") != "accept_replan":
        raise HTTPException(409, "An accepted independent KPI replan decision is required before Fabric plan generation")
    if (decision_record.authenticated_actor_id is None
            or decision_record.authenticated_actor_id != decision.get("reviewer_id")):
        raise HTTPException(409, "A mapped KPI replan decision actor is required before Fabric plan generation")
    stored = db.get(PlatformContractRecord, _replan_fabric_plan_id(proposal.id))
    if stored is not None:
        plan, review = _verified_local_kpi_replan_fabric_plan(db, proposal, tenant_id)
        saved_request = plan["extensions"]["rooflineos"]["local_kpi_replan"]["simulation_request"]
        if saved_request != body.model_dump(mode="json"):
            raise HTTPException(409, "This replan already has an immutable Fabric plan for different simulation assumptions")
        return {"plan": plan, "plan_sha256": stored.sha256, "meaning_review": review}

    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    _require_verified_outcome_evaluator(outcome)
    benchmark_record, benchmark = _verified_local_benchmark(db, outcome.benchmark_id, tenant_id)
    request_data = body.model_dump(mode="json")
    simulation = plan_cluster(ClusterPlanRequest(**request_data), include_candidate_scenarios=True)
    feasible = [item for item in simulation["candidate_scenarios"] if item["kv_gb_per_step"] <= body.device_memory_gb]
    if len(feasible) < 2:
        raise HTTPException(422, "The operator memory cap must allow at least two simulated Fabric candidates")
    chosen = []
    seen = set()
    for scenario in sorted(feasible, key=lambda item: (not item["sla_met"], item["total_ms"], -item["tokens_per_sec"])):
        signature = (scenario["precision"], scenario["kv_compression"], scenario["disaggregate"], scenario["draft_model"], scenario["kl_beta"])
        if signature not in seen:
            seen.add(signature)
            chosen.append(scenario)
        if len(chosen) == 8:
            break
    now = datetime.now(timezone.utc).isoformat()
    plan_id = _replan_fabric_plan_id(proposal.id)
    mission_id = f"fabric:kpi-replan-mission:{hashlib.sha256(proposal.id.encode()).hexdigest()[:24]}"
    evidence_id = f"fabric:kpi-replan-evidence:{hashlib.sha256(proposal.id.encode()).hexdigest()[:24]}"
    source = benchmark_record.contract_json
    producer = {"system": "fabric", "version": "1.0.0", "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": _producer_revision()}
    evidence = {
        "contract_type": "EvidenceBundle", "contract_version": "1.0.0", "id": evidence_id,
        "created_at": now, "producer": producer,
        "sources": [{"source_id": decision["id"], "repository": source["producer"]["repository"],
            "revision": source["producer"]["revision"], "revision_kind": "unknown",
            "source_ref": f"local-kpi-replan:{proposal.id}", "sha256": decision_record.sha256,
            "inspection_scope": "metadata_only", "access_class": "restricted",
            "location": "tenant-local AgentOS outcome review", "observed_at": source["created_at"]}],
        "claims": [{"claim_id": f"claim:{hashlib.sha256(proposal.id.encode()).hexdigest()[:24]}",
            "text": "An independent reviewer accepted this pinned local KPI comparison for candidate planning only; the planner-latency measurement remains unattested and is not a model or hardware result.",
            "support_source_ids": [decision["id"]], "counter_source_ids": [],
            "fundamental_limits": ["sample_support"],
            "disproof_test": "Recompute the pinned benchmark and inspect the prior resolution, later breach, and replan decision together.",
            "review_status": "draft_awaiting_meaning_review", "claims_allowed": False}],
    }
    mission = {
        "contract_type": "MissionSpec", "contract_version": "1.0.0", "id": mission_id,
        "created_at": now, "producer": producer,
        "title": "Revised local Fabric plan after reviewed KPI reopening",
        "outcome": "Enumerate simulated candidates under the accepted replan comparison: " + decision["comparison"],
        "decision_owner": decision["reviewer_id"],
        "workload": {"family": "serving", "profile": {"profile_version": "rooflineos.serving.v1",
            "modality": "text_generation", "hardware_id": "operator-supplied-memory-cap-unverified",
            "model_params_b": 7, "num_devices": 1, "context_tokens": body.seq_len, "target_bits": 16},
            "task_evaluation_ref": f"local-kpi-outcome:{outcome.id}"},
        "constraints": [
            {"name": "ttft_ms", "operator": "lte", "value": body.ttft_sla_ms, "unit": "ms"},
            {"name": "tpot_ms", "operator": "lte", "value": body.tpot_sla_ms, "unit": "ms"},
            {"name": "device_memory_gb", "operator": "lte", "value": body.device_memory_gb, "unit": "GB", "hard_limit": True}],
        "evidence_bundle_refs": [evidence_id], "risk_class": "analysis",
    }
    candidates = []
    for scenario in chosen:
        token = hashlib.sha256(json.dumps([proposal.id, scenario["precision"], scenario["kv_compression"], scenario["disaggregate"], scenario["draft_model"], scenario["kl_beta"]], separators=(",", ":")).encode()).hexdigest()[:20]
        candidates.append({
            "candidate_id": f"fabric:kpi-replan-candidate:{token}",
            "components": [{"kind": "simulated_roofline_scenario", "precision": scenario["precision"],
                "kv_compression": scenario["kv_compression"], "disaggregate": scenario["disaggregate"],
                "draft_model": scenario["draft_model"], "kl_beta": scenario["kl_beta"],
                "device_memory_gb": body.device_memory_gb, "simulated_feasible": True}],
            "assumptions": ["All performance estimates are deterministic simulations, not measurements.",
                "The memory ceiling is operator-supplied and does not verify a physical device.",
                "The source local KPI measures planner computation only, not target model performance."],
            "metrics": [{"metric": name, "unit": unit, "availability": "available", "value": scenario[key],
                "lower_bound": None, "upper_bound": None, "evidence_class": "simulated", "evidence_refs": [], "unavailable_reason": None}
                for name, key, unit in (("ttft_ms", "ttft_ms", "ms"), ("tpot_ms", "tpot_ms", "ms"), ("tokens_per_sec", "tokens_per_sec", "tokens/second"), ("kv_gb_per_step", "kv_gb_per_step", "GB/step"))],
            "verification_plan": ["Independently review the comparison and assumptions before authorizing any simulation.",
                "Replace estimates with a named benchmark on a verified environment before making performance claims."],
            "deployment_ref": None,
        })
    plan = {
        "contract_type": "PlanBundle", "contract_version": "1.0.0", "id": plan_id,
        "created_at": now, "producer": producer, "mission_ref": mission_id,
        "mission_sha256": _canonical_digest(mission), "candidates": candidates,
        "selected_candidate_id": None, "approval_required": True,
        "extensions": {"rooflineos": {"telemetry_mode": "simulated_physics_kernel", "claims_allowed": False,
            "local_kpi_replan": {"proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
                "replan_decision_ref": decision["id"], "replan_decision_sha256": decision_record.sha256,
                "reopening_ref": decision["reopening_ref"], "reopening_sha256": decision["reopening_sha256"],
                "source_benchmark_ref": benchmark_record.id, "source_benchmark_sha256": benchmark_record.sha256,
                "mission_ref": mission_id, "mission_sha256": _canonical_digest(mission),
                "evidence_ref": evidence_id, "evidence_sha256": _canonical_digest(evidence),
                "simulation_request": request_data, "meaning_review_required": True, "authored_by": reviewer}}},
    }
    for contract in (evidence, mission, plan):
        _validate_platform_contract(contract)
    records = [
        PlatformContractRecord(id=evidence_id, run_id=outcome.payload["run_id"], tenant_id=tenant_id,
            contract_type="EvidenceBundle", sha256=_canonical_digest(evidence), contract_json=evidence),
        PlatformContractRecord(id=mission_id, run_id=outcome.payload["run_id"], tenant_id=tenant_id,
            contract_type="MissionSpec", sha256=_canonical_digest(mission), contract_json=mission),
        PlatformContractRecord(id=plan_id, run_id=outcome.payload["run_id"], tenant_id=tenant_id,
            contract_type="PlanBundle", sha256=_canonical_digest(plan), contract_json=plan),
    ]
    db.add_all(records)
    db.commit()
    return {"plan": plan, "plan_sha256": _canonical_digest(plan), "meaning_review": None}


@router.post("/follow-ups/{proposal_id}/replan-fabric-plan-reviews", status_code=201)
def review_local_kpi_replan_fabric_plan(
    proposal_id: str, body: LocalKpiReplanFabricPlanReviewInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local AgentOS follow-up proposal")
    plan, prior_review = _verified_local_kpi_replan_fabric_plan(db, proposal, tenant_id)
    if plan is None:
        raise HTTPException(409, "Generate and verify a Fabric plan before its independent meaning review")
    record_id = _replan_fabric_review_id(plan["id"])
    existing = db.get(PlatformContractRecord, record_id)
    if existing:
        if existing.authenticated_actor_id is None or existing.authenticated_actor_id != existing.contract_json.get("reviewer_id"):
            raise HTTPException(409, "Stored Fabric plan review has unknown or inconsistent authenticated reviewer attribution")
        if (existing.authenticated_actor_id == reviewer
            and existing.contract_json.get("decision") == body.decision
            and existing.contract_json.get("rationale") == body.rationale.strip()):
            return existing.contract_json
        raise HTTPException(409, "This Fabric plan meaning review is append-only")
    decision_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(proposal.id))
    decision = _verified_local_kpi_replan_decision(db, decision_record, tenant_id)
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    _require_verified_outcome_evaluator(outcome)
    outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id, LocalKpiOutcomeReviewRecord.tenant_id == tenant_id))
    rule = db.get(LocalKpiRuleRecord, outcome.rule_id)
    resolved = db.get(LocalKpiOutcomeRecord, decision["resolved_outcome_ref"])
    resolution = _verified_followup_resolution(db, resolved, tenant_id) if resolved else None
    proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
    if reviewer in {decision["reviewer_id"], plan["extensions"]["rooflineos"]["local_kpi_replan"].get("authored_by"), outcome.evaluated_by, outcome_review.reviewer if outcome_review else None,
        proposal.contract_json.get("authored_by"), proposal_review.contract_json.get("reviewer_id") if proposal_review else None,
        rule.authored_by if rule else None, resolution.get("reviewer_id") if resolution else None}:
        raise HTTPException(403, "Fabric plan meaning reviewer must be independent of the proposal, evidence, resolution, and replan decision")
    review = {
        "contract_type": "AgentLocalKpiReplanFabricPlanReview", "contract_version": "1.9.0",
        "id": record_id, "created_at": datetime.now(timezone.utc).isoformat(),
        "producer": {"system": "agentos", "version": "1.0.0", "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": _producer_revision()},
        "tenant_id": tenant_id, "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "replan_decision_ref": decision["id"], "replan_decision_sha256": decision_record.sha256,
        "plan_ref": plan["id"], "plan_sha256": _canonical_digest(plan),
        "decision": body.decision, "rationale": body.rationale.strip(), "reviewer_id": reviewer,
        "local_simulation_authorized": False, "provider_calls": 0, "external_writes": 0,
        "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(review)
    db.add(PlatformContractRecord(id=record_id, run_id=outcome.payload["run_id"], tenant_id=tenant_id,
        authenticated_actor_id=reviewer,
        contract_type=review["contract_type"], sha256=_canonical_digest(review), contract_json=review))
    db.commit()
    return review


def _replayed_replan_fabric_scenario(plan: dict, selected_candidate_id: str):
    extension = plan["extensions"]["rooflineos"]["local_kpi_replan"]
    request_data = extension["simulation_request"]
    request = ClusterPlanRequest.model_validate(request_data)
    candidate = next((item for item in plan["candidates"] if item.get("candidate_id") == selected_candidate_id), None)
    component = next((item for item in candidate.get("components", []) if item.get("kind") == "simulated_roofline_scenario"), None) if candidate else None
    if candidate is None or component is None:
        raise HTTPException(422, "Choose a candidate from the independently reviewed Fabric PlanBundle")
    signature = tuple(component.get(key) for key in ("precision", "kv_compression", "disaggregate", "draft_model", "kl_beta"))
    scenarios = plan_cluster(request, include_candidate_scenarios=True)["candidate_scenarios"]
    scenario = next((item for item in scenarios if tuple(item.get(key) for key in ("precision", "kv_compression", "disaggregate", "draft_model", "kl_beta")) == signature), None)
    if (
        scenario is None or scenario["kv_gb_per_step"] > request_data["device_memory_gb"]
        or component.get("device_memory_gb") != request_data["device_memory_gb"]
        or component.get("simulated_feasible") is not True
    ):
        raise HTTPException(409, "The selected candidate no longer passes the reviewed simulated memory cap")
    metric_values = {item.get("metric"): item for item in candidate.get("metrics", [])}
    expected = {"ttft_ms": "ttft_ms", "tpot_ms": "tpot_ms", "tokens_per_sec": "tokens_per_sec", "kv_gb_per_step": "kv_gb_per_step"}
    if len(metric_values) != 4 or any(
        metric_values.get(name, {}).get("value") != scenario[key]
        or metric_values.get(name, {}).get("evidence_class") != "simulated"
        for name, key in expected.items()
    ):
        raise HTTPException(409, "The selected candidate estimates differ from deterministic Fabric replay")
    return request_data, scenario, candidate


def _verified_local_kpi_replan_simulation(db, proposal: PlatformContractRecord, tenant_id: str):
    plan, meaning_review = _verified_local_kpi_replan_fabric_plan(db, proposal, tenant_id)
    if plan is None or meaning_review is None or meaning_review.get("decision") != "accept_plan_meaning":
        return None, None
    auth_id = _replan_fabric_simulation_auth_id(plan["id"])
    auth_record = db.get(PlatformContractRecord, auth_id)
    if auth_record is None:
        return None, None
    auth = auth_record.contract_json
    decision_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(proposal.id))
    decision = _verified_local_kpi_replan_decision(db, decision_record, tenant_id) if decision_record else None
    plan_record = db.get(PlatformContractRecord, plan["id"])
    experiment_record = db.get(PlatformContractRecord, _replan_fabric_simulation_id(plan["id"]))
    try:
        _validate_platform_contract(auth)
        if experiment_record is None:
            raise ValueError("Simulation result is missing")
        experiment = experiment_record.contract_json
        _validate_platform_contract(experiment)
        request_data, scenario, _candidate = _replayed_replan_fabric_scenario(plan, auth["selected_candidate_id"])
    except Exception as exc:
        if isinstance(exc, HTTPException) and exc.status_code == 500:
            raise
        raise HTTPException(500, "Stored local Fabric simulation failed deterministic replay") from exc
    auth_sha = _canonical_digest(auth)
    result_sha = _canonical_digest({
        "authorization_sha256": auth_sha, "plan_sha256": plan_record.sha256,
        "selected_candidate_id": auth["selected_candidate_id"],
        "simulation_request": request_data, "scenario": scenario,
    })
    extension = experiment.get("extensions", {}).get("agentos", {})
    expected_observations = {"ttft_ms": scenario["ttft_ms"], "tpot_ms": scenario["tpot_ms"],
        "tokens_per_sec": scenario["tokens_per_sec"], "kv_gb_per_step": scenario["kv_gb_per_step"]}
    actual_observations = {item.get("metric"): item for item in experiment.get("observations", [])}
    if (
        auth_record.tenant_id != tenant_id or auth_record.contract_type != "AgentLocalKpiReplanFabricSimulationAuthorization"
        or auth_record.id != auth_id or _canonical_digest(auth) != auth_record.sha256
        or (auth_record.authenticated_actor_id is not None
            and auth_record.authenticated_actor_id != auth.get("reviewer_id"))
        or auth.get("tenant_id") != tenant_id or auth.get("proposal_ref") != proposal.id
        or auth.get("proposal_sha256") != proposal.sha256 or auth.get("plan_ref") != plan["id"]
        or auth.get("plan_sha256") != plan_record.sha256
        or auth.get("replan_decision_ref") != decision.get("id")
        or auth.get("replan_decision_sha256") != decision_record.sha256
        or auth.get("plan_review_ref") != meaning_review.get("id")
        or auth.get("plan_review_sha256") != db.get(PlatformContractRecord, meaning_review["id"]).sha256
        or auth.get("local_simulation_authorized") is not True
        or auth.get("reviewer_id") in {meaning_review.get("reviewer_id"), plan["extensions"]["rooflineos"]["local_kpi_replan"].get("authored_by"), decision.get("reviewer_id")}
        or auth_record.run_id != proposal.run_id or experiment_record.run_id != proposal.run_id
        or experiment_record.tenant_id != tenant_id or experiment_record.contract_type != "ExperimentRun"
        or experiment_record.id != _replan_fabric_simulation_id(plan["id"])
        or _canonical_digest(experiment) != experiment_record.sha256
        or experiment.get("status") != "passed" or experiment.get("plan_ref") != plan["id"]
        or experiment.get("mission_ref") != plan.get("mission_ref")
        or experiment.get("environment") != {"mode": "deterministic_simulation", "host": None}
        or experiment.get("attempt") != 1 or len(experiment.get("artifacts", [])) != 1
        or len(experiment.get("observations", [])) != len(expected_observations)
        or experiment.get("artifacts", [{}])[0].get("sha256") != result_sha
        or extension.get("simulation_authorization_ref") != auth_id
        or extension.get("simulation_authorization_sha256") != auth_record.sha256
        or extension.get("plan_sha256") != plan_record.sha256
        or extension.get("selected_candidate_id") != auth.get("selected_candidate_id")
        or extension.get("scenario_sha256") != _canonical_digest(scenario)
        or extension.get("provider_calls") != 0 or extension.get("external_writes") != 0
        or extension.get("execution_authorized") is not False or extension.get("deployment_authorized") is not False
        or extension.get("claims_allowed") is not False
        or extension.get("execution_scope") != "bounded_local_simulation_only"
        or extension.get("telemetry_mode") != "simulated_physics_kernel"
        or extension.get("hardware_evidence") != "unknown" or extension.get("live_kpi_evidence") != "unknown"
        or set(actual_observations) != set(expected_observations)
        or any(actual_observations[key].get("value") != value or actual_observations[key].get("evidence_class") != "simulated"
               for key, value in expected_observations.items())
        or not 0 < experiment.get("budgets", {}).get("wall_time_seconds", 0) <= 2
    ):
        raise HTTPException(500, "Stored local simulation lost its independent authorization or deterministic result pins")
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    _require_verified_outcome_evaluator(outcome)
    outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id, LocalKpiOutcomeReviewRecord.tenant_id == tenant_id))
    proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
    rule = db.get(LocalKpiRuleRecord, outcome.rule_id)
    resolved = db.get(LocalKpiOutcomeRecord, decision["resolved_outcome_ref"])
    resolution = _verified_followup_resolution(db, resolved, tenant_id) if resolved else None
    if auth.get("reviewer_id") in {
        outcome.evaluated_by, outcome_review.reviewer if outcome_review else None,
        proposal.contract_json.get("authored_by"), proposal_review.contract_json.get("reviewer_id") if proposal_review else None,
        rule.authored_by if rule else None, resolution.get("reviewer_id") if resolution else None,
    }:
        raise HTTPException(500, "Stored simulation authorization reused a reviewer from an earlier evidence gate")
    return auth, experiment


@router.post("/follow-ups/{proposal_id}/replan-fabric-simulations", status_code=201)
def authorize_and_run_local_kpi_replan_fabric_simulation(
    proposal_id: str, body: LocalKpiReplanFabricSimulationAuthorizationInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local AgentOS follow-up proposal")
    plan, meaning_review = _verified_local_kpi_replan_fabric_plan(db, proposal, tenant_id)
    if plan is None or meaning_review is None or meaning_review.get("decision") != "accept_plan_meaning":
        raise HTTPException(409, "An independently accepted Plan Meaning Review is required before local simulation")
    meaning_review_record = db.get(PlatformContractRecord, meaning_review["id"])
    if (meaning_review_record is None or meaning_review_record.authenticated_actor_id is None
            or meaning_review_record.authenticated_actor_id != meaning_review.get("reviewer_id")):
        raise HTTPException(409, "A mapped Plan Meaning Review actor is required before local simulation")
    auth_id = _replan_fabric_simulation_auth_id(plan["id"])
    existing = db.get(PlatformContractRecord, auth_id)
    if existing:
        auth, experiment = _verified_local_kpi_replan_simulation(db, proposal, tenant_id)
        if (existing.authenticated_actor_id is not None
            and existing.authenticated_actor_id == auth.get("reviewer_id") == reviewer
            and auth.get("selected_candidate_id") == body.selected_candidate_id
            and auth.get("rationale") == body.rationale.strip()):
            return {"authorization": auth, "authenticated_reviewer_id": existing.authenticated_actor_id,
                    "experiment": experiment}
        raise HTTPException(409, "This reviewed Fabric plan already has an append-only simulation authorization")

    decision_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(proposal.id))
    decision = _verified_local_kpi_replan_decision(db, decision_record, tenant_id)
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    _require_verified_outcome_evaluator(outcome)
    outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id, LocalKpiOutcomeReviewRecord.tenant_id == tenant_id))
    proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
    rule = db.get(LocalKpiRuleRecord, outcome.rule_id)
    resolved = db.get(LocalKpiOutcomeRecord, decision["resolved_outcome_ref"])
    resolution = _verified_followup_resolution(db, resolved, tenant_id) if resolved else None
    prior_review = db.get(PlatformContractRecord, meaning_review["id"])
    plan_author = plan["extensions"]["rooflineos"]["local_kpi_replan"].get("authored_by")
    if reviewer in {meaning_review.get("reviewer_id"), plan_author, decision.get("reviewer_id"), outcome.evaluated_by,
        outcome_review.reviewer if outcome_review else None, proposal.contract_json.get("authored_by"),
        proposal_review.contract_json.get("reviewer_id") if proposal_review else None,
        rule.authored_by if rule else None, resolution.get("reviewer_id") if resolution else None}:
        raise HTTPException(403, "Simulation authorization requires a reviewer independent of the plan and earlier evidence reviews")
    request_data, scenario, _candidate = _replayed_replan_fabric_scenario(plan, body.selected_candidate_id)
    started = time.monotonic()
    replayed = plan_cluster(ClusterPlanRequest.model_validate(request_data), include_candidate_scenarios=True)["candidate_scenarios"]
    signature = tuple(next(item for item in plan["candidates"] if item["candidate_id"] == body.selected_candidate_id)["components"][0].get(key)
        for key in ("precision", "kv_compression", "disaggregate", "draft_model", "kl_beta"))
    measured = next(item for item in replayed if tuple(item.get(key) for key in ("precision", "kv_compression", "disaggregate", "draft_model", "kl_beta")) == signature)
    elapsed = max(time.monotonic() - started, 0.000001)
    if _canonical_digest(measured) != _canonical_digest(scenario) or elapsed > 2:
        raise HTTPException(503, "Bounded deterministic Fabric simulation did not complete within its two-second limit")
    now = datetime.now(timezone.utc).isoformat()
    producer = {"system": "agentos", "version": "1.0.0", "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": _producer_revision()}
    plan_record = db.get(PlatformContractRecord, plan["id"])
    auth = {
        "contract_type": "AgentLocalKpiReplanFabricSimulationAuthorization", "contract_version": "1.9.0",
        "id": auth_id, "created_at": now, "producer": producer, "tenant_id": tenant_id,
        "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "replan_decision_ref": decision["id"], "replan_decision_sha256": decision_record.sha256,
        "plan_ref": plan["id"], "plan_sha256": plan_record.sha256,
        "plan_review_ref": meaning_review["id"], "plan_review_sha256": prior_review.sha256,
        "selected_candidate_id": body.selected_candidate_id, "decision": "authorize_bounded_local_simulation",
        "rationale": body.rationale.strip(), "reviewer_id": reviewer, "local_simulation_authorized": True,
        "provider_calls": 0, "external_writes": 0, "execution_authorized": False,
        "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(auth)
    auth_sha = _canonical_digest(auth)
    result_sha = _canonical_digest({"authorization_sha256": auth_sha, "plan_sha256": plan_record.sha256,
        "selected_candidate_id": body.selected_candidate_id, "simulation_request": request_data, "scenario": measured})
    observations = [{"metric": key, "unit": unit, "availability": "available", "value": measured[key],
        "lower_bound": None, "upper_bound": None, "evidence_class": "simulated",
        "evidence_refs": [body.selected_candidate_id], "unavailable_reason": None}
        for key, unit in (("ttft_ms", "ms"), ("tpot_ms", "ms"), ("tokens_per_sec", "tokens/second"), ("kv_gb_per_step", "GB/step"))]
    experiment = {
        "contract_type": "ExperimentRun", "contract_version": "1.0.0",
        "id": _replan_fabric_simulation_id(plan["id"]), "created_at": now, "producer": producer,
        "mission_ref": plan["mission_ref"], "plan_ref": plan["id"], "status": "passed",
        "environment": {"mode": "deterministic_simulation", "host": None},
        "budgets": {"wall_time_seconds": elapsed, "tokens": 0, "tool_calls": 0, "cost_usd": 0},
        "verifiers": [{"name": "accepted_plan_meaning_review", "status": "passed", "result_ref": meaning_review["id"]},
            {"name": "selected_candidate_memory_bound", "status": "passed", "result_ref": body.selected_candidate_id}],
        "artifacts": [{"artifact_id": f"artifact:simulation:{hashlib.sha256(plan["id"].encode()).hexdigest()[:24]}",
            "sha256": result_sha, "media_type": "application/json"}],
        "observations": observations, "attempt": 1,
        "extensions": {"agentos": {"execution_scope": "bounded_local_simulation_only",
            "simulation_authorization_ref": auth_id, "simulation_authorization_sha256": auth_sha,
            "plan_sha256": plan_record.sha256, "selected_candidate_id": body.selected_candidate_id,
            "scenario_sha256": _canonical_digest(measured), "telemetry_mode": "simulated_physics_kernel",
            "provider_calls": 0, "external_writes": 0, "execution_authorized": False,
            "deployment_authorized": False, "claims_allowed": False,
            "hardware_evidence": "unknown", "live_kpi_evidence": "unknown"}},
    }
    _validate_platform_contract(experiment)
    db.add(PlatformContractRecord(id=auth_id, run_id=outcome.payload["run_id"], tenant_id=tenant_id,
        authenticated_actor_id=reviewer,
        contract_type=auth["contract_type"], sha256=auth_sha, contract_json=auth))
    db.add(PlatformContractRecord(id=experiment["id"], run_id=outcome.payload["run_id"], tenant_id=tenant_id,
        contract_type="ExperimentRun", sha256=_canonical_digest(experiment), contract_json=experiment))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        saved_auth, saved_experiment = _verified_local_kpi_replan_simulation(db, proposal, tenant_id)
        saved_auth_record = db.get(PlatformContractRecord, auth_id)
        if (saved_auth and saved_auth_record is not None
            and saved_auth_record.authenticated_actor_id == reviewer == saved_auth.get("reviewer_id")
            and saved_auth.get("selected_candidate_id") == body.selected_candidate_id
            and saved_auth.get("rationale") == body.rationale.strip()):
            return {"authorization": saved_auth, "authenticated_reviewer_id": reviewer,
                    "experiment": saved_experiment}
        raise HTTPException(409, "A concurrent simulation authorization was recorded for this Fabric plan") from exc
    return {"authorization": auth, "authenticated_reviewer_id": reviewer,
            "experiment": experiment}


@router.post("/follow-ups/{proposal_id}/replan-fabric-measurements", status_code=201)
def authorize_and_measure_local_kpi_replan_fabric(
    proposal_id: str, body: LocalKpiReplanFabricMeasurementAuthorizationInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session),
):
    """Measure the local planner only after a separate, digest-pinned reviewer authorization."""
    tenant_id = atlas_principal_tenant(reviewer)
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local AgentOS follow-up proposal")
    plan, meaning_review = _verified_local_kpi_replan_fabric_plan(db, proposal, tenant_id)
    auth, experiment = _verified_local_kpi_replan_simulation(db, proposal, tenant_id)
    if plan is None or meaning_review is None or meaning_review.get("decision") != "accept_plan_meaning" or auth is None or experiment is None:
        raise HTTPException(409, "An accepted Plan Meaning Review and authorized local simulation are required before measurement")
    simulation_auth_record = db.get(PlatformContractRecord, auth["id"])
    if (simulation_auth_record is None or simulation_auth_record.authenticated_actor_id is None
            or simulation_auth_record.authenticated_actor_id != auth.get("reviewer_id")):
        raise HTTPException(409, "A mapped simulation authorization actor is required before measurement")
    auth_id = _replan_fabric_measurement_auth_id(plan["id"])
    benchmark_id = _replan_fabric_measurement_id(plan["id"])
    existing = db.get(PlatformContractRecord, auth_id)
    if existing:
        if existing.authenticated_actor_id is None or existing.authenticated_actor_id != existing.contract_json.get("reviewer_id"):
            raise HTTPException(409, "Stored measurement authorization has unknown or inconsistent authenticated reviewer attribution")
        benchmark, contract = _verified_local_benchmark(db, benchmark_id, tenant_id)
        if existing.authenticated_actor_id == reviewer and existing.contract_json.get("rationale") == body.rationale.strip():
            return {"authorization": existing.contract_json, "authenticated_reviewer_id": existing.authenticated_actor_id,
                    "benchmark": contract,
                    "measurement": db.get(PlatformContractRecord, _replan_fabric_measurement_summary_id(plan["id"])).contract_json}
        raise HTTPException(409, "This Fabric plan already has an append-only measurement authorization")
    decision_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(proposal.id))
    decision = _verified_local_kpi_replan_decision(db, decision_record, tenant_id)
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id, LocalKpiOutcomeReviewRecord.tenant_id == tenant_id))
    proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
    rule = db.get(LocalKpiRuleRecord, outcome.rule_id)
    prior_resolution = db.get(LocalKpiOutcomeRecord, decision.get("resolved_outcome_ref"))
    resolution = _verified_followup_resolution(db, prior_resolution, tenant_id) if prior_resolution else None
    plan_record = db.get(PlatformContractRecord, plan["id"])
    excluded = {
        meaning_review.get("reviewer_id"), auth.get("reviewer_id"),
        plan["extensions"]["rooflineos"]["local_kpi_replan"].get("authored_by"), decision.get("reviewer_id"),
        outcome.evaluated_by, outcome_review.reviewer if outcome_review else None,
        proposal.contract_json.get("authored_by"), proposal_review.contract_json.get("reviewer_id") if proposal_review else None,
        rule.authored_by if rule else None, resolution.get("reviewer_id") if resolution else None,
    }
    if reviewer in excluded:
        raise HTTPException(403, "Planner measurement requires a reviewer independent of all prior evidence and authorization gates")
    request_data = plan["extensions"]["rooflineos"]["local_kpi_replan"]["simulation_request"]
    request = ClusterPlanRequest.model_validate(request_data)
    try:
        measured = benchmark_plan_evaluation(lambda: plan_cluster(request, include_candidate_scenarios=True))
    except TimeoutError as exc:
        raise HTTPException(503, "Bounded local planner measurement exceeded its two-second wall-time cap") from exc
    now = datetime.now(timezone.utc).isoformat()
    producer = {"system": "agentos", "version": "1.0.0", "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": _producer_revision()}
    outcome_benchmark = db.get(PlatformContractRecord, outcome.benchmark_id)
    authorization = {
        "contract_type": "AgentLocalKpiReplanFabricMeasurementAuthorization", "contract_version": "1.9.0",
        "id": auth_id, "created_at": now, "producer": producer, "tenant_id": tenant_id,
        "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "plan_ref": plan["id"], "plan_sha256": plan_record.sha256,
        "plan_review_ref": meaning_review["id"],
        "plan_review_sha256": db.get(PlatformContractRecord, meaning_review["id"]).sha256,
        "simulation_authorization_ref": auth["id"],
        "simulation_authorization_sha256": simulation_auth_record.sha256, "experiment_ref": experiment["id"],
        "selected_candidate_id": auth["selected_candidate_id"], "source_benchmark_ref": outcome_benchmark.id,
        "source_benchmark_sha256": outcome_benchmark.sha256, "outcome_ref": outcome.id,
        "outcome_sha256": outcome.outcome_sha256, "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
        "decision": "authorize_bounded_local_measurement", "rationale": body.rationale.strip(),
        "reviewer_id": reviewer, "measurement_authorized": True, "provider_calls": 0, "external_writes": 0,
        "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(authorization)
    benchmark = {
        "contract_type": "LocalBenchmarkRun", "contract_version": "1.6.0", "id": benchmark_id,
        "created_at": now, "producer": producer,
        "run_id": f"agentos:local-kpi-replan-measurement:{hashlib.sha256(plan['id'].encode()).hexdigest()[:24]}",
        "tenant_id": tenant_id, "plan_ref": plan["id"], "plan_sha256": plan_record.sha256,
        "decision_ref": auth_id, "selected_candidate_id": auth["selected_candidate_id"],
        "measurement_authorization_ref": auth_id, "measurement_authorization_sha256": _canonical_digest(authorization),
        "source_benchmark_ref": outcome_benchmark.id, "source_benchmark_sha256": outcome_benchmark.sha256,
        "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256, "outcome_ref": outcome.id,
        "outcome_sha256": outcome.outcome_sha256, "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
        "benchmark": measured, "artifact_sha256": _canonical_digest({"plan_sha256": plan_record.sha256,
            "decision_ref": auth_id, "selected_candidate_id": auth["selected_candidate_id"], "benchmark": measured}),
        "execution_scope": "local_plan_calculation_only", "provider_calls": 0, "external_writes": 0,
        "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(benchmark)
    summary = {
        "contract_type": "AgentLocalKpiReplanFabricMeasurement", "contract_version": "1.9.0",
        "id": _replan_fabric_measurement_summary_id(plan["id"]), "created_at": now, "producer": producer,
        "tenant_id": tenant_id, "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "plan_ref": plan["id"], "plan_sha256": plan_record.sha256,
        "simulation_authorization_ref": auth["id"], "measurement_authorization_ref": auth_id,
        "measurement_authorization_sha256": _canonical_digest(authorization),
        "source_outcome_ref": outcome.id, "source_outcome_sha256": outcome.outcome_sha256,
        "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
        "benchmark_ref": benchmark_id, "benchmark_sha256": _canonical_digest(benchmark),
        "baseline_median_ms": float(outcome.payload["value"]), "measured_median_ms": measured["median_ms"],
        "median_delta_ms": measured["median_ms"] - float(outcome.payload["value"]),
        "change_from_baseline": "lower" if measured["median_ms"] < float(outcome.payload["value"]) else (
            "higher" if measured["median_ms"] > float(outcome.payload["value"]) else "unchanged"),
        "measured_sample_range_ms": measured["sample_range_ms"],
        "comparison": "within_target" if measured["median_ms"] <= rule.payload["target_max_ms"] else (
            "above_target_within_breach" if measured["median_ms"] <= rule.payload["breach_above_ms"] else "breach_threshold"),
        "human_kpi_evaluation_required": True, "evidence_class": "local_measured_unattested",
        "provider_calls": 0, "external_writes": 0, "execution_authorized": False,
        "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(summary)
    db.add(PlatformContractRecord(id=auth_id, run_id=proposal.run_id, tenant_id=tenant_id,
        authenticated_actor_id=reviewer,
        contract_type=authorization["contract_type"], sha256=_canonical_digest(authorization), contract_json=authorization))
    db.add(PlatformContractRecord(id=benchmark_id, run_id=proposal.run_id, tenant_id=tenant_id,
        contract_type="LocalBenchmarkRun", sha256=_canonical_digest(benchmark), contract_json=benchmark))
    db.add(PlatformContractRecord(id=summary["id"], run_id=proposal.run_id, tenant_id=tenant_id,
        contract_type=summary["contract_type"], sha256=_canonical_digest(summary), contract_json=summary))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        saved, saved_contract = _verified_local_benchmark(db, benchmark_id, tenant_id)
        saved_authorization = db.get(PlatformContractRecord, auth_id)
        if (saved.contract_json.get("measurement_authorization_ref") == auth_id
            and saved_authorization is not None
            and saved_authorization.authenticated_actor_id == reviewer == saved_authorization.contract_json.get("reviewer_id")):
            return {"authorization": saved_authorization.contract_json, "authenticated_reviewer_id": reviewer,
                    "benchmark": saved_contract, "measurement": db.get(PlatformContractRecord, _replan_fabric_measurement_summary_id(plan["id"])).contract_json}
        raise HTTPException(409, "A concurrent measurement authorization was recorded for this Fabric plan") from exc
    return {"authorization": authorization, "authenticated_reviewer_id": reviewer,
            "benchmark": benchmark, "measurement": summary}


def _serialize_followup_proposal(proposal: PlatformContractRecord, review: PlatformContractRecord | None) -> dict:
    contract = proposal.contract_json
    return {
        **contract,
        "sha256": proposal.sha256,
        "review": ({**review.contract_json, "sha256": review.sha256} if review else None),
    }


def _verified_followup_outcome(db, proposal: PlatformContractRecord, tenant_id: str) -> LocalKpiOutcomeRecord:
    contract = proposal.contract_json
    try:
        _validate_platform_contract(contract)
    except Exception as exc:
        raise HTTPException(500, f"AgentOS follow-up proposal contract is invalid for {proposal.id}") from exc
    if _canonical_digest(contract) != proposal.sha256 or contract.get("id") != proposal.id:
        raise HTTPException(500, f"AgentOS follow-up proposal digest mismatch for {proposal.id}")
    outcome = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.id == contract.get("outcome_ref"),
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ))
    outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == contract.get("outcome_ref"),
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    ))
    if (
        outcome is None or outcome_review is None
        or not _local_kpi_outcome_integrity_valid(outcome)
        or outcome_review.decision != "accept_for_internal_followup"
        or outcome_review.outcome_sha256 != outcome.outcome_sha256
        or outcome.payload.get("state") != "breach"
        or contract.get("source_run_id") != outcome.payload.get("run_id")
        or contract.get("outcome_sha256") != outcome.outcome_sha256
        or contract.get("rule_ref") != outcome.payload.get("rule_ref")
        or contract.get("rule_sha256") != outcome.payload.get("rule_sha256")
        or contract.get("benchmark_ref") != outcome.payload.get("benchmark_ref")
        or contract.get("benchmark_sha256") != outcome.payload.get("benchmark_sha256")
        or contract.get("authored_by") != outcome_review.reviewer
    ):
        raise HTTPException(409, "AgentOS follow-up proposal no longer matches its accepted, pinned KPI breach")
    rule = db.get(LocalKpiRuleRecord, outcome.payload.get("rule_ref"))
    rule_review = db.scalar(select(LocalKpiRuleReviewRecord).where(
        LocalKpiRuleReviewRecord.rule_id == outcome.payload.get("rule_ref"),
        LocalKpiRuleReviewRecord.tenant_id == tenant_id,
    ))
    if (
        rule is None or rule.tenant_id != tenant_id or _canonical_digest(rule.payload) != rule.rule_sha256
        or rule.rule_sha256 != contract.get("rule_sha256")
        or rule_review is None or rule_review.decision != "accept"
        or rule_review.rule_sha256 != rule.rule_sha256
    ):
        raise HTTPException(409, "AgentOS follow-up proposal lost its accepted KPI rule link")
    if rule.payload.get("contract_version") == "1.8.0":
        policy, policy_sha256 = _verified_kpi_interpretation(rule.payload)
        if (
            outcome.payload.get("interpretation_policy_version") != policy["policy_version"]
            or outcome.payload.get("interpretation_policy_sha256") != policy_sha256
        ):
            raise HTTPException(409, "AgentOS follow-up proposal lost its KPI interpretation policy link")
    benchmark, _ = _verified_local_benchmark(db, contract.get("benchmark_ref", ""), tenant_id)
    if benchmark.sha256 != contract.get("benchmark_sha256"):
        raise HTTPException(409, "AgentOS follow-up proposal lost its local benchmark link")
    return outcome


def _verified_local_benchmark(db, benchmark_id: str, tenant_id: str) -> tuple[PlatformContractRecord, dict]:
    benchmark = db.get(PlatformContractRecord, benchmark_id)
    if benchmark is None or benchmark.tenant_id != tenant_id or benchmark.contract_type != "LocalBenchmarkRun":
        raise HTTPException(404, "Unknown tenant-local benchmark")
    if _canonical_digest(benchmark.contract_json) != benchmark.sha256 or not verify_local_benchmark_contract(benchmark.contract_json):
        raise HTTPException(409, "Local benchmark failed its stored digest or sample integrity checks")
    contract = benchmark.contract_json
    measurement_auth_probe = db.get(PlatformContractRecord, contract.get("measurement_authorization_ref")) if contract.get("measurement_authorization_ref") else None
    if measurement_auth_probe is not None and measurement_auth_probe.contract_type == "AgentLocalKpiReplanFabricMeasurementAuthorization":
        auth_record = db.get(PlatformContractRecord, contract["measurement_authorization_ref"])
        proposal = db.get(PlatformContractRecord, contract.get("proposal_ref"))
        if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
            raise HTTPException(409, "Replan measurement has no tenant-local follow-up proposal")
        auth, experiment = _verified_local_kpi_replan_simulation(db, proposal, tenant_id)
        plan, meaning_review = _verified_local_kpi_replan_fabric_plan(db, proposal, tenant_id)
        outcome = _verified_followup_outcome(db, proposal, tenant_id)
        source_benchmark = db.get(PlatformContractRecord, outcome.benchmark_id)
        rule = db.get(LocalKpiRuleRecord, outcome.rule_id)
        outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
            LocalKpiOutcomeReviewRecord.outcome_id == outcome.id, LocalKpiOutcomeReviewRecord.tenant_id == tenant_id))
        proposal_review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
        replan_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(proposal.id))
        replan_decision = _verified_local_kpi_replan_decision(db, replan_record, tenant_id)
        resolved_row = db.get(LocalKpiOutcomeRecord, replan_decision.get("resolved_outcome_ref"))
        resolution = _verified_followup_resolution(db, resolved_row, tenant_id) if resolved_row else None
        prior_reviewer_ids = {
            meaning_review.get("reviewer_id"), auth.get("reviewer_id"),
            plan["extensions"]["rooflineos"]["local_kpi_replan"].get("authored_by"), replan_decision.get("reviewer_id"),
            outcome.evaluated_by, outcome_review.reviewer if outcome_review else None,
            proposal.contract_json.get("authored_by"), proposal_review.contract_json.get("reviewer_id") if proposal_review else None,
            rule.authored_by if rule else None, resolution.get("reviewer_id") if resolution else None,
        }
        expected = {
            "contract_type": "AgentLocalKpiReplanFabricMeasurementAuthorization",
            "tenant_id": tenant_id, "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
            "plan_ref": plan["id"], "plan_sha256": db.get(PlatformContractRecord, plan["id"]).sha256,
            "plan_review_ref": meaning_review["id"],
            "plan_review_sha256": db.get(PlatformContractRecord, meaning_review["id"]).sha256,
            "simulation_authorization_ref": auth["id"],
            "simulation_authorization_sha256": db.get(PlatformContractRecord, auth["id"]).sha256,
            "experiment_ref": experiment["id"], "selected_candidate_id": auth["selected_candidate_id"],
            "source_benchmark_ref": source_benchmark.id, "source_benchmark_sha256": source_benchmark.sha256,
            "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
            "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
            "measurement_authorized": True, "execution_authorized": False,
            "deployment_authorized": False, "claims_allowed": False,
        }
        if (auth_record is None or auth_record.tenant_id != tenant_id
            or auth_record.contract_type != expected["contract_type"] or _canonical_digest(auth_record.contract_json) != auth_record.sha256
            or any(auth_record.contract_json.get(k) != v for k, v in expected.items())
            or contract.get("measurement_authorization_sha256") != auth_record.sha256
            or contract.get("decision_ref") != auth_record.id or contract.get("plan_ref") != plan["id"]
            or contract.get("plan_sha256") != expected["plan_sha256"]
            or contract.get("proposal_sha256") != proposal.sha256 or contract.get("outcome_sha256") != outcome.outcome_sha256
            or contract.get("rule_sha256") != rule.rule_sha256 or contract.get("selected_candidate_id") != auth["selected_candidate_id"]
            or contract.get("source_benchmark_ref") != source_benchmark.id
            or contract.get("source_benchmark_sha256") != source_benchmark.sha256
            or auth_record.contract_json.get("reviewer_id") in prior_reviewer_ids):
            raise HTTPException(409, "Local planner measurement lost its independent authorization or source pins")
        summary_record = db.get(PlatformContractRecord, _replan_fabric_measurement_summary_id(plan["id"]))
        if summary_record is None or summary_record.tenant_id != tenant_id or summary_record.contract_type != "AgentLocalKpiReplanFabricMeasurement":
            raise HTTPException(409, "Local planner measurement is missing its durable KPI lineage summary")
        summary = summary_record.contract_json
        try:
            _validate_platform_contract(summary)
        except Exception as exc:
            raise HTTPException(409, "Local planner KPI lineage summary contract is invalid") from exc
        benchmark_values = contract["benchmark"]
        expected_comparison = "within_target" if benchmark_values["median_ms"] <= rule.payload["target_max_ms"] else (
            "above_target_within_breach" if benchmark_values["median_ms"] <= rule.payload["breach_above_ms"] else "breach_threshold")
        if (
            summary.get("id") != summary_record.id
            or summary_record.run_id != proposal.run_id
            or summary.get("tenant_id") != tenant_id
            or _canonical_digest(summary) != summary_record.sha256
            or summary.get("benchmark_ref") != benchmark.id or summary.get("benchmark_sha256") != benchmark.sha256
            or summary.get("measurement_authorization_ref") != auth_record.id
            or summary.get("measurement_authorization_sha256") != auth_record.sha256
            or summary.get("proposal_ref") != proposal.id or summary.get("proposal_sha256") != proposal.sha256
            or summary.get("plan_ref") != plan["id"] or summary.get("plan_sha256") != expected["plan_sha256"]
            or summary.get("simulation_authorization_ref") != auth["id"]
            or summary.get("source_outcome_ref") != outcome.id or summary.get("source_outcome_sha256") != outcome.outcome_sha256
            or summary.get("rule_ref") != rule.id or summary.get("rule_sha256") != rule.rule_sha256
            or summary.get("baseline_median_ms") != outcome.payload.get("value")
            or summary.get("measured_median_ms") != benchmark_values.get("median_ms")
            or summary.get("median_delta_ms") != benchmark_values.get("median_ms") - outcome.payload.get("value")
            or summary.get("measured_sample_range_ms") != benchmark_values.get("sample_range_ms")
            or summary.get("comparison") != expected_comparison
            or summary.get("human_kpi_evaluation_required") is not True
            or summary.get("evidence_class") != "local_measured_unattested"
            or summary.get("execution_authorized") is not False or summary.get("claims_allowed") is not False
        ):
            raise HTTPException(409, "Local planner measurement summary lost source or KPI comparison integrity")
        return benchmark, contract
    run = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == contract.get("run_id"), DepartmentRun.tenant_id == tenant_id,
    ))
    if run is not None and run.blueprint_id == "local-kpi-followup":
        authorization, _ = _followup_measurement_records(db, run.id, tenant_id)
        plan_review = db.get(PlatformContractRecord, contract.get("decision_ref"))
        work_plan = db.get(PlatformContractRecord, f"agentos:local-kpi-followup-work-plan:{run.id}")
        if (
            run.status != "completed" or authorization is None or plan_review is None or work_plan is None
            or plan_review.tenant_id != tenant_id or plan_review.contract_type != "AgentLocalKpiFollowupPlanReview"
            or _canonical_digest(plan_review.contract_json) != plan_review.sha256
            or plan_review.contract_json.get("decision") != "accept_work_plan_for_future_measurement"
            or work_plan.tenant_id != tenant_id or work_plan.contract_type != "AgentLocalKpiFollowupWorkPlan"
            or _canonical_digest(work_plan.contract_json) != work_plan.sha256
        ):
            raise HTTPException(409, "Follow-up benchmark lacks its accepted work plan or explicit measurement authorization")
        job = db.scalar(select(AgentRunJobRecord).where(
            AgentRunJobRecord.run_id == run.id, AgentRunJobRecord.tenant_id == tenant_id,
        ))
        try:
            context = _current_local_kpi_followup_context(db, {
                "_agent_run_id": run.id,
                "_platform_input": job.execution_context_json.get("input_contract") if job else None,
            })
        except (ValueError, KeyError, TypeError) as exc:
            raise HTTPException(409, "Follow-up source inputs no longer pass digest verification") from exc
        auth = authorization.contract_json
        pin_differences = []
        direct_pins = {
            "measurement_authorization_ref": (contract.get("measurement_authorization_ref"), authorization.id),
            "measurement_authorization_sha256": (contract.get("measurement_authorization_sha256"), authorization.sha256),
            "authorization_run_id": (auth.get("run_id"), run.id),
            "measurement_authorized": (auth.get("measurement_authorized"), True),
            "plan_review_ref": (auth.get("plan_review_ref"), plan_review.id),
            "plan_review_sha256": (auth.get("plan_review_sha256"), plan_review.sha256),
            "work_plan_ref": (auth.get("work_plan_ref"), work_plan.id),
            "work_plan_sha256": (auth.get("work_plan_sha256"), work_plan.sha256),
            "plan_ref": (contract.get("plan_ref"), auth.get("source_plan_ref")),
            "plan_sha256": (contract.get("plan_sha256"), auth.get("source_plan_sha256")),
            "selected_candidate_id": (contract.get("selected_candidate_id"), auth.get("selected_candidate_id")),
            "source_benchmark_ref": (contract.get("source_benchmark_ref"), auth.get("source_benchmark_ref")),
            "source_benchmark_sha256": (contract.get("source_benchmark_sha256"), auth.get("source_benchmark_sha256")),
            **{key: (contract.get(key), auth.get(key)) for key in (
                "proposal_ref", "proposal_sha256", "outcome_ref", "outcome_sha256", "rule_ref", "rule_sha256",
            )},
        }
        pin_differences.extend(key for key, (observed, expected) in direct_pins.items() if observed != expected)
        pin_differences.extend(f"authorization.{key}" for key in (
            "proposal_ref", "proposal_sha256", "outcome_ref", "outcome_sha256", "rule_ref", "rule_sha256",
        ) if auth.get(key) != context[key])
        if auth.get("source_benchmark_ref") != context["benchmark_ref"]:
            pin_differences.append("authorization.source_benchmark_ref")
        if auth.get("source_benchmark_sha256") != context["benchmark_sha256"]:
            pin_differences.append("authorization.source_benchmark_sha256")
        pin_differences.extend(f"work_plan.{key}" for key in (
            "proposal_ref", "proposal_sha256", "proposal_review_ref", "proposal_review_sha256",
            "outcome_ref", "outcome_sha256", "rule_ref", "rule_sha256", "benchmark_ref", "benchmark_sha256",
        ) if work_plan.contract_json.get(key) != context[key])
        pin_differences.extend(f"plan_review.{key}" for key in (
            "proposal_ref", "proposal_sha256", "outcome_ref", "outcome_sha256",
        ) if plan_review.contract_json.get(key) != context[key])
        if pin_differences:
            raise HTTPException(409, "Follow-up benchmark does not match its approved source pins: " + ", ".join(pin_differences))
        source_benchmark, _ = _verified_local_benchmark(db, auth["source_benchmark_ref"], tenant_id)
        if source_benchmark.sha256 != auth["source_benchmark_sha256"]:
            raise HTTPException(409, "Follow-up measurement lost its original benchmark source")
        return benchmark, contract
    decision = db.scalar(select(AgentPlanReviewDecisionRecord).where(
        AgentPlanReviewDecisionRecord.run_id == contract.get("run_id"),
        AgentPlanReviewDecisionRecord.tenant_id == tenant_id,
    ))
    if (
        run is None or run.status != "completed" or run.blueprint_id != "roofline-plan-review"
        or decision is None or decision.payload.get("decision") != "accept_for_local_simulation"
        or decision.payload.get("selected_candidate_id") != contract.get("selected_candidate_id")
        or decision.payload.get("plan_sha256") != contract.get("plan_sha256")
    ):
        raise HTTPException(409, "Benchmark is not tied to an independently approved candidate in this tenant")
    decision_contract = db.get(PlatformContractRecord, decision.payload.get("id"))
    if (
        decision_contract is None or decision_contract.tenant_id != tenant_id
        or decision_contract.contract_type != "AgentPlanReviewDecision"
        or _canonical_digest(decision_contract.contract_json) != decision_contract.sha256
        or decision_contract.contract_json != decision.payload
        or decision_contract.sha256 != _canonical_digest(decision.payload)
    ):
        raise HTTPException(409, "Plan decision contract failed its stored integrity check")
    return benchmark, contract


@router.post("/follow-ups/{proposal_id}/measurements", status_code=201)
def authorize_and_measure_local_kpi_followup(
    proposal_id: str,
    body: LocalKpiMeasurementAuthorizationInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    """Record a distinct measurement authorization, then run the five-sample local adapter once."""
    tenant_id = atlas_principal_tenant(reviewer)
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local KPI follow-up proposal")
    followup_review = db.get(PlatformContractRecord, f"{proposal_id}:review")
    if (
        followup_review is None or followup_review.tenant_id != tenant_id
        or followup_review.contract_type != "AgentLocalKpiFollowupReview"
        or _canonical_digest(followup_review.contract_json) != followup_review.sha256
        or followup_review.contract_json.get("decision") != "accept_for_internal_followup"
    ):
        raise HTTPException(409, "An independently accepted follow-up proposal is required")
    run_id = str(uuid5(NAMESPACE_URL, f"frontier-signal-atlas:local-kpi-followup:{tenant_id}:{proposal_id}"))
    run = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == run_id, DepartmentRun.tenant_id == tenant_id,
    ))
    if run is None or run.status != "completed" or run.blueprint_id != "local-kpi-followup":
        raise HTTPException(409, "The AgentOS follow-up work plan must be prepared and independently approved first")
    job = db.get(AgentRunJobRecord, f"agentos:job:{run_id}") or db.scalar(select(AgentRunJobRecord).where(
        AgentRunJobRecord.run_id == run_id, AgentRunJobRecord.tenant_id == tenant_id,
    ))
    try:
        context = _current_local_kpi_followup_context(db, {
            "_agent_run_id": run_id,
            "_platform_input": job.execution_context_json.get("input_contract") if job else None,
        })
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(409, "Pinned follow-up inputs changed; start a fresh AgentOS work plan") from exc
    plan_review = db.get(PlatformContractRecord, f"agentos:local-kpi-followup-plan-review:{run_id}")
    work_plan = db.get(PlatformContractRecord, f"agentos:local-kpi-followup-work-plan:{run_id}")
    if (
        plan_review is None or work_plan is None or plan_review.tenant_id != tenant_id
        or work_plan.tenant_id != tenant_id or plan_review.contract_type != "AgentLocalKpiFollowupPlanReview"
        or work_plan.contract_type != "AgentLocalKpiFollowupWorkPlan"
        or _canonical_digest(plan_review.contract_json) != plan_review.sha256
        or _canonical_digest(work_plan.contract_json) != work_plan.sha256
        or plan_review.contract_json.get("decision") != "accept_work_plan_for_future_measurement"
    ):
        raise HTTPException(409, "A digest-verified, independently approved work plan is required")
    for key in (
        "proposal_ref", "proposal_sha256", "proposal_review_ref", "proposal_review_sha256",
        "outcome_ref", "outcome_sha256", "rule_ref", "rule_sha256", "benchmark_ref", "benchmark_sha256",
    ):
        if work_plan.contract_json.get(key) != context.get(key):
            raise HTTPException(409, "The approved work plan no longer matches its pinned KPI inputs")
    if any(plan_review.contract_json.get(key) != context[key] for key in (
        "proposal_ref", "proposal_sha256", "outcome_ref", "outcome_sha256",
    )):
        raise HTTPException(409, "The accepted work-plan review no longer matches its pinned KPI inputs")
    try:
        run_events = verified_agent_run_events(db, run)
    except ValueError as exc:
        raise HTTPException(409, "AgentOS run event history failed integrity verification") from exc
    starter = next((event.get("started_by") for event in run_events if event.get("event_type") == "run_started"), None)
    previous_reviewer = plan_review.contract_json.get("reviewer_id")
    if not starter:
        raise HTTPException(409, "AgentOS run has no authenticated starter")
    if reviewer in {
        starter, previous_reviewer, context["proposal_author"], context["proposal_reviewer"],
        context["outcome_evaluator"], context["rule_author"],
    }:
        raise HTTPException(403, "A new independent reviewer must authorize the repeat measurement")

    authorization, measurement = _followup_measurement_records(db, run_id, tenant_id)
    authorization_id = f"agentos:local-kpi-followup-measurement-authorization:{run_id}"
    measurement_id = f"agentos:local-kpi-followup-measurement:{run_id}"
    baseline_record, baseline = _verified_local_benchmark(db, context["benchmark_ref"], tenant_id)
    if authorization is not None:
        saved = authorization.contract_json
        if saved.get("reviewer_id") != reviewer or saved.get("rationale") != body.rationale.strip():
            raise HTTPException(409, "This measurement authorization is append-only")
        expected_auth_pins = {
            "run_id": run_id, "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
            "work_plan_ref": work_plan.id, "work_plan_sha256": work_plan.sha256,
            "plan_review_ref": plan_review.id, "plan_review_sha256": plan_review.sha256,
            "outcome_ref": context["outcome_ref"], "outcome_sha256": context["outcome_sha256"],
            "rule_ref": context["rule_ref"], "rule_sha256": context["rule_sha256"],
            "source_benchmark_ref": baseline_record.id, "source_benchmark_sha256": baseline_record.sha256,
            "source_plan_ref": baseline["plan_ref"], "source_plan_sha256": baseline["plan_sha256"],
            "selected_candidate_id": baseline["selected_candidate_id"],
        }
        if any(saved.get(key) != value for key, value in expected_auth_pins.items()) or saved.get("measurement_authorized") is not True:
            raise HTTPException(409, "Saved measurement authorization no longer matches the reviewed source pins")
        if measurement is not None:
            return {"authorization": saved, "authorization_sha256": authorization.sha256,
                    "measurement": measurement.contract_json, "measurement_sha256": measurement.sha256}
    else:
        outcome = db.get(LocalKpiOutcomeRecord, context["outcome_ref"])
        rule = db.get(LocalKpiRuleRecord, context["rule_ref"])
        if outcome is None or rule is None or rule.tenant_id != tenant_id:
            raise HTTPException(409, "The pinned KPI outcome or rule is unavailable")
        authorization_payload = {
            "contract_type": "AgentLocalKpiFollowupMeasurementAuthorization", "contract_version": "1.9.0",
            "id": authorization_id, "created_at": datetime.now(timezone.utc).isoformat(),
            "producer": {"system": "agentos", "version": "1.0.0", "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": _producer_revision()},
            "tenant_id": tenant_id, "run_id": run_id,
            "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
            "work_plan_ref": work_plan.id, "work_plan_sha256": work_plan.sha256,
            "plan_review_ref": plan_review.id, "plan_review_sha256": plan_review.sha256,
            "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
            "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
            "source_benchmark_ref": baseline_record.id, "source_benchmark_sha256": baseline_record.sha256,
            "source_plan_ref": baseline["plan_ref"], "source_plan_sha256": baseline["plan_sha256"],
            "selected_candidate_id": baseline["selected_candidate_id"],
            "reviewer_id": reviewer, "rationale": body.rationale.strip(),
            "measurement_authorized": True, "provider_calls": 0, "external_writes": 0,
            "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
        }
        _validate_platform_contract(authorization_payload)
        authorization = PlatformContractRecord(
            id=authorization_id, run_id=run_id, tenant_id=tenant_id,
            contract_type=authorization_payload["contract_type"],
            sha256=_canonical_digest(authorization_payload), contract_json=authorization_payload,
        )
        db.add(authorization)
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(409, "Another reviewer authorized this measurement concurrently; refresh and inspect it") from exc

    auth = authorization.contract_json
    if auth.get("source_benchmark_ref") != baseline_record.id or auth.get("source_benchmark_sha256") != baseline_record.sha256:
        raise HTTPException(409, "Measurement authorization source benchmark no longer matches the accepted proposal")
    outcome = db.get(LocalKpiOutcomeRecord, auth["outcome_ref"])
    rule = db.get(LocalKpiRuleRecord, auth["rule_ref"])
    origin_record, origin_benchmark = baseline_record, baseline
    while True:
        origin_run = db.scalar(select(DepartmentRun).where(
            DepartmentRun.id == origin_benchmark["run_id"], DepartmentRun.tenant_id == tenant_id,
        ))
        if origin_run is not None and origin_run.blueprint_id == "roofline-plan-review":
            break
        if origin_run is None or origin_run.blueprint_id != "local-kpi-followup" or not origin_benchmark.get("source_benchmark_ref"):
            raise HTTPException(409, "The pinned benchmark chain does not resolve to its original reviewed Fabric plan")
        origin_record, origin_benchmark = _verified_local_benchmark(
            db, origin_benchmark["source_benchmark_ref"], tenant_id,
        )
    source_run = origin_run
    import_node = db.scalar(select(WorkNodeRecord).where(
        WorkNodeRecord.run_id == source_run.id, WorkNodeRecord.tenant_id == tenant_id,
        WorkNodeRecord.role == "import_plan", WorkNodeRecord.status == "passed",
    )) if source_run else None
    imported = import_node.output_json if import_node else {}
    plan = imported.get("plan_bundle") if isinstance(imported, dict) else None
    if (
        not isinstance(plan, dict) or plan.get("id") != baseline["plan_ref"]
        or _canonical_digest(plan) != baseline["plan_sha256"]
    ):
        raise HTTPException(409, "The original Fabric plan no longer matches the pinned benchmark digest")
    candidate = next((item for item in plan.get("candidates", []) if item.get("candidate_id") == baseline["selected_candidate_id"]), None)
    extension = (plan.get("extensions") or {}).get("rooflineos", {})
    simulation_request = extension.get("simulation_request")
    component = next((item for item in candidate.get("components", []) if item.get("kind") == "simulated_roofline_scenario"), None) if candidate else None
    if not isinstance(simulation_request, dict) or component is None:
        raise HTTPException(409, "The pinned plan lacks its deterministic Fabric measurement inputs")
    try:
        simulation_input = ClusterPlanRequest.model_validate({key: value for key, value in simulation_request.items() if key in ClusterPlanRequest.model_fields})
    except Exception as exc:
        raise HTTPException(409, "The pinned Fabric measurement inputs are no longer valid") from exc
    signature = tuple(component.get(key) for key in ("precision", "kv_compression", "disaggregate", "draft_model", "kl_beta"))
    expected_scenario_digest = None

    def evaluate_selected_scenario():
        nonlocal expected_scenario_digest
        scenario = next((item for item in plan_cluster(simulation_input, include_candidate_scenarios=True)["candidate_scenarios"] if tuple(
            item.get(key) for key in ("precision", "kv_compression", "disaggregate", "draft_model", "kl_beta")
        ) == signature), None)
        if scenario is None:
            raise RuntimeError("Pinned Fabric candidate is no longer returned by the deterministic planner")
        digest = _canonical_digest(scenario)
        if expected_scenario_digest is None:
            expected_scenario_digest = digest
        elif digest != expected_scenario_digest:
            raise RuntimeError("Fabric candidate output changed during the repeated local benchmark")
        return scenario

    measurement_started = time.perf_counter()
    scenario = evaluate_selected_scenario()
    metrics = {item.get("metric"): item for item in candidate.get("metrics", [])}
    if (
        scenario["kv_gb_per_step"] > component.get("device_memory_gb", 0)
        or component.get("simulated_feasible") is not True
        or component.get("feasibility_basis") != "kv_gb_per_step <= operator_supplied_device_memory_gb"
        or component.get("sla_met") is not scenario["sla_met"]
        or any(metrics.get(key, {}).get("value") != scenario[value] for key, value in (
            ("ttft_ms", "ttft_ms"), ("tpot_ms", "tpot_ms"),
            ("tokens_per_sec", "tokens_per_sec"), ("kv_gb_per_step", "kv_gb_per_step"),
        ))
    ):
        raise HTTPException(409, "The selected local Fabric candidate no longer matches its pinned simulation")
    try:
        measured = benchmark_plan_evaluation(evaluate_selected_scenario)
    except TimeoutError as exc:
        raise HTTPException(503, "The fixed five-sample local KPI measurement exceeded its two-second budget") from exc
    total_wall_time = time.perf_counter() - measurement_started
    if total_wall_time > 2.0:
        raise HTTPException(503, "The full repeated local KPI measurement exceeded its two-second budget")
    measured["total_wall_time_seconds"] = total_wall_time
    if outcome is None or rule is None or rule.tenant_id != tenant_id:
        raise HTTPException(409, "The pinned outcome or KPI rule is unavailable")
    benchmark_id = f"agentos:local-kpi-followup-benchmark:{run_id}"
    measurement_id = f"agentos:local-kpi-followup-measurement:{run_id}"
    now = datetime.now(timezone.utc).isoformat()
    producer = {"system": "agentos", "version": "1.0.0", "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": _producer_revision()}
    benchmark_contract = {
        "contract_type": "LocalBenchmarkRun", "contract_version": "1.6.0",
        "id": benchmark_id, "created_at": now, "producer": producer,
        "run_id": run_id, "tenant_id": tenant_id, "plan_ref": baseline["plan_ref"],
        "plan_sha256": baseline["plan_sha256"], "decision_ref": plan_review.id,
        "selected_candidate_id": baseline["selected_candidate_id"], "benchmark": measured,
        "artifact_sha256": _canonical_digest({"plan_sha256": baseline["plan_sha256"], "decision_ref": plan_review.id, "selected_candidate_id": baseline["selected_candidate_id"], "benchmark": measured}),
        "execution_scope": "local_plan_calculation_only", "measurement_authorization_ref": authorization.id,
        "measurement_authorization_sha256": authorization.sha256, "source_benchmark_ref": baseline_record.id,
        "source_benchmark_sha256": baseline_record.sha256, "proposal_ref": proposal.id,
        "proposal_sha256": proposal.sha256, "outcome_ref": outcome.id,
        "outcome_sha256": outcome.outcome_sha256, "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
        "provider_calls": 0, "external_writes": 0,
        "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(benchmark_contract)
    summary = {
        "contract_type": "AgentLocalKpiFollowupMeasurement", "contract_version": "1.9.0",
        "id": measurement_id, "created_at": now, "producer": producer,
        "tenant_id": tenant_id, "run_id": run_id,
        "authorization_ref": authorization.id, "authorization_sha256": authorization.sha256,
        "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
        "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
        "source_benchmark_ref": baseline_record.id, "source_benchmark_sha256": baseline_record.sha256,
        "benchmark_ref": benchmark_id, "benchmark_sha256": _canonical_digest(benchmark_contract),
        "baseline_median_ms": float(outcome.payload["value"]),
        "measured_median_ms": measured["median_ms"],
        "median_delta_ms": measured["median_ms"] - float(outcome.payload["value"]),
        "change_from_baseline": "lower" if measured["median_ms"] < float(outcome.payload["value"]) else (
            "higher" if measured["median_ms"] > float(outcome.payload["value"]) else "unchanged"
        ),
        "measured_sample_range_ms": measured["sample_range_ms"],
        "comparison": "within_target" if measured["median_ms"] <= rule.payload["target_max_ms"] else (
            "above_target_within_breach" if measured["median_ms"] <= rule.payload["breach_above_ms"] else "breach_threshold"
        ),
        "human_kpi_evaluation_required": True, "evidence_class": "local_measured_unattested",
        "provider_calls": 0, "external_writes": 0,
        "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(summary)
    if db.get(PlatformContractRecord, benchmark_id) or db.get(PlatformContractRecord, measurement_id):
        raise HTTPException(409, "A follow-up measurement artifact already exists; refresh and inspect its durable record")
    benchmark_record = PlatformContractRecord(
        id=benchmark_id, run_id=run_id, tenant_id=tenant_id,
        contract_type="LocalBenchmarkRun", sha256=_canonical_digest(benchmark_contract), contract_json=benchmark_contract,
    )
    summary_record = PlatformContractRecord(
        id=measurement_id, run_id=run_id, tenant_id=tenant_id,
        contract_type=summary["contract_type"], sha256=_canonical_digest(summary), contract_json=summary,
    )
    db.add_all([benchmark_record, summary_record])
    run.events = [*(run.events or []), {
        "event_type": "agent_local_kpi_followup_measurement_completed",
        "authorization_ref": authorization.id, "authorization_sha256": authorization.sha256,
        "measurement_ref": measurement_id, "measurement_sha256": _canonical_digest(summary),
        "benchmark_ref": benchmark_id, "benchmark_sha256": _canonical_digest(benchmark_contract),
        "median_ms": measured["median_ms"], "sample_range_ms": measured["sample_range_ms"],
        "provider_calls": 0, "external_writes": 0, "claims_allowed": False,
    }]
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        saved_authorization, saved_measurement = _followup_measurement_records(db, run_id, tenant_id)
        if saved_authorization and saved_measurement:
            return {"authorization": saved_authorization.contract_json, "authorization_sha256": saved_authorization.sha256,
                    "measurement": saved_measurement.contract_json, "measurement_sha256": saved_measurement.sha256}
        raise HTTPException(409, "Follow-up measurement conflicted; refresh and inspect the saved record") from exc
    return {"authorization": authorization.contract_json, "authorization_sha256": authorization.sha256,
            "measurement": summary, "measurement_sha256": _canonical_digest(summary)}


@router.get("")
def list_local_kpis(reviewer: str = Depends(require_atlas_capability("operations.read")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    rules = list(db.scalars(select(LocalKpiRuleRecord).where(
        LocalKpiRuleRecord.tenant_id == tenant_id,
    ).order_by(LocalKpiRuleRecord.created_at, LocalKpiRuleRecord.id)))
    rule_reviews = {
        item.rule_id: item for item in db.scalars(select(LocalKpiRuleReviewRecord).where(
            LocalKpiRuleReviewRecord.tenant_id == tenant_id,
        ))
    }
    outcomes = list(db.scalars(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ).order_by(LocalKpiOutcomeRecord.created_at.desc(), LocalKpiOutcomeRecord.id.desc())))
    outcome_reviews = {
        item.outcome_id: item for item in db.scalars(select(LocalKpiOutcomeReviewRecord).where(
            LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
        ))
    }
    provenance_rows = list(db.scalars(select(LocalKpiLabProvenanceLinkRecord).where(
        LocalKpiLabProvenanceLinkRecord.tenant_id == tenant_id,
    ).order_by(LocalKpiLabProvenanceLinkRecord.created_at)))
    provenance_by_outcome: dict[str, list[dict]] = {}
    for link in provenance_rows:
        packet = db.scalar(select(LabAuditReviewPacketRecord).where(
            LabAuditReviewPacketRecord.id == link.packet_id,
            LabAuditReviewPacketRecord.tenant_id == tenant_id,
        ))
        try:
            packet_archive = json.loads(packet.archive_json) if packet else None
            recomputed_packet_report = verify_lab_audit(packet_archive) if packet_archive is not None else None
        except (TypeError, ValueError):
            recomputed_packet_report = None
        packet_review = db.scalar(select(LabAuditReviewDecisionRecord).where(
            LabAuditReviewDecisionRecord.id == link.packet_review_id,
            LabAuditReviewDecisionRecord.tenant_id == tenant_id,
        ))
        latest_packet_review = db.scalar(select(LabAuditReviewDecisionRecord).where(
            LabAuditReviewDecisionRecord.packet_id == link.packet_id,
            LabAuditReviewDecisionRecord.tenant_id == tenant_id,
        ).order_by(LabAuditReviewDecisionRecord.created_at.desc(), LabAuditReviewDecisionRecord.id.desc()).limit(1))
        outcome = next((item for item in outcomes if item.id == link.outcome_id), None)
        outcome_review = outcome_reviews.get(link.outcome_id)
        pinned = {"id": link.id, "tenant_id": link.tenant_id, "outcome_id": link.outcome_id,
                  "packet_id": link.packet_id, "packet_sha256": link.packet_sha256,
                  "report_sha256": link.report_sha256, "packet_review_id": link.packet_review_id,
                  "packet_review_sha256": link.packet_review_sha256, "outcome_sha256": link.outcome_sha256,
                  "outcome_review_id": link.outcome_review_id, "outcome_review_sha256": link.outcome_review_sha256,
                  "linked_by": link.linked_by, "created_at": link.created_at}
        valid = bool(packet and packet_review and outcome and outcome_review
                     and packet_archive is not None
                     and _canonical_digest(packet_archive) == packet.archive_sha256
                     and recomputed_packet_report is not None
                     and recomputed_packet_report.get("valid") is True
                     and _canonical_digest(recomputed_packet_report) == packet.report_sha256
                     and packet.evidence_class == "deterministic_local_lab_simulation"
                     and packet.archive_sha256 == link.packet_sha256 and packet.report_sha256 == link.report_sha256
                     and packet_review.decision == "accept_for_internal_review"
                     and packet_review.reviewer != packet.uploaded_by
                     and latest_packet_review is not None and latest_packet_review.id == packet_review.id
                     and packet_review.packet_sha256 == link.packet_sha256
                     and packet_review.report_sha256 == link.report_sha256
                     and _canonical_digest({"id": packet_review.id, "packet_id": packet_review.packet_id,
                         "tenant_id": packet_review.tenant_id,
                         "reviewer": packet_review.reviewer, "decision": packet_review.decision,
                         "rationale": packet_review.rationale, "packet_sha256": packet_review.packet_sha256,
                         "report_sha256": packet_review.report_sha256, "created_at": packet_review.created_at}) == link.packet_review_sha256
                     and outcome.outcome_sha256 == link.outcome_sha256
                     and outcome_review.id == link.outcome_review_id
                     and outcome_review.outcome_sha256 == link.outcome_sha256
                     and outcome_review.decision in {"accept_for_internal_followup", "accept_as_resolved"}
                     and outcome_review.reviewer != outcome.evaluated_by
                     and _canonical_digest({"id": outcome_review.id, "outcome_id": outcome_review.outcome_id,
                         "decision": outcome_review.decision, "reviewer": outcome_review.reviewer,
                         "rationale": outcome_review.rationale, "outcome_sha256": outcome_review.outcome_sha256,
                         "created_at": outcome_review.created_at}) == link.outcome_review_sha256
                     and _canonical_digest(pinned) == link.link_sha256)
        if not valid:
            raise HTTPException(500, f"Local KPI lab provenance link integrity check failed for {link.id}")
        provenance_by_outcome.setdefault(link.outcome_id, []).append({
            **pinned, "link_sha256": link.link_sha256, "integrity_valid": True,
            "lab_evidence_class": packet.evidence_class,
            "kpi_evidence_class": outcome.payload.get("evidence_class", "local_measured_unattested"),
        })
    for rule in rules:
        if _canonical_digest(rule.payload) != rule.rule_sha256:
            raise HTTPException(500, f"Local KPI rule integrity check failed for {rule.id}")
        if rule.payload.get("contract_version") == "1.8.0":
            _verified_kpi_interpretation(rule.payload)
        review = rule_reviews.get(rule.id)
        if review and review.rule_sha256 != rule.rule_sha256:
            raise HTTPException(500, f"Local KPI rule review digest mismatch for {rule.id}")
    for outcome in outcomes:
        if not _local_kpi_outcome_integrity_valid(outcome):
            raise HTTPException(500, f"Local KPI outcome integrity check failed for {outcome.id}")
        review = outcome_reviews.get(outcome.id)
        if review and review.outcome_sha256 != outcome.outcome_sha256:
            raise HTTPException(500, f"Local KPI outcome review digest mismatch for {outcome.id}")
    contracts = list(db.scalars(select(PlatformContractRecord).where(
        PlatformContractRecord.tenant_id == tenant_id,
        PlatformContractRecord.contract_type == "LocalBenchmarkRun",
    ).order_by(PlatformContractRecord.created_at.desc(), PlatformContractRecord.id.desc()).limit(100)))
    benchmarks = []
    for row in contracts:
        if (
            _canonical_digest(row.contract_json) == row.sha256
            and verify_local_benchmark_contract(row.contract_json)
        ):
            benchmark = row.contract_json
            measurement_auth = db.get(PlatformContractRecord, benchmark.get("measurement_authorization_ref")) if benchmark.get("measurement_authorization_ref") else None
            measurement_kind = (
                "replan_measurement" if measurement_auth and measurement_auth.contract_type == "AgentLocalKpiReplanFabricMeasurementAuthorization"
                else "followup_measurement" if benchmark.get("proposal_ref") else "initial_measurement"
            )
            benchmarks.append({
                "id": row.id, "sha256": row.sha256,
                "run_id": benchmark["run_id"], "plan_ref": benchmark["plan_ref"],
                "selected_candidate_id": benchmark["selected_candidate_id"],
                "median_ms": benchmark["benchmark"]["median_ms"],
                "followup_proposal_ref": benchmark.get("proposal_ref"),
                "measurement_kind": measurement_kind,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            })
    benchmark_by_id = {item["id"]: item for item in benchmarks}
    source_runs_by_outcome = {}
    for outcome in outcomes:
        benchmark = benchmark_by_id.get(outcome.benchmark_id)
        if benchmark is None:
            try:
                benchmark_record, benchmark_contract = _verified_local_benchmark(db, outcome.benchmark_id, tenant_id)
            except HTTPException as exc:
                raise HTTPException(500, f"Local KPI outcome source benchmark failed verification for {outcome.id}") from exc
            benchmark = {
                "id": benchmark_record.id,
                "sha256": benchmark_record.sha256,
                "run_id": benchmark_contract.get("run_id"),
            }
        if (outcome.payload.get("benchmark_sha256") != benchmark["sha256"]
                or outcome.payload.get("run_id") != benchmark["run_id"]):
            raise HTTPException(500, f"Local KPI outcome source pins do not match verified benchmark {outcome.benchmark_id}")
        source_run = db.scalar(select(DepartmentRun).where(
            DepartmentRun.id == benchmark["run_id"], DepartmentRun.tenant_id == tenant_id,
        ))
        if source_run is None:
            continue
        try:
            event_records = verified_agent_run_event_records(db, source_run)
        except ValueError as exc:
            raise HTTPException(409, "AgentOS source run event history failed integrity verification") from exc
        latest_event = event_records[-1] if event_records else None
        source_runs_by_outcome[outcome.id] = {
            "id": source_run.id,
            "status": source_run.status,
            "created_by": source_run.created_by,
            "event_count": len(event_records),
            "latest_event_type": (latest_event.event_json or {}).get("event_type") if latest_event else None,
            "latest_event_sequence": latest_event.sequence if latest_event else None,
            "latest_event_sha256": latest_event.event_sha256 if latest_event else None,
        }
    followup_rows = list(db.scalars(select(PlatformContractRecord).where(
        PlatformContractRecord.tenant_id == tenant_id,
        PlatformContractRecord.contract_type == "AgentLocalKpiFollowupProposal",
    ).order_by(PlatformContractRecord.created_at.desc(), PlatformContractRecord.id.desc())))
    followup_proposals = []
    for proposal in followup_rows:
        outcome = _verified_followup_outcome(db, proposal, tenant_id)
        rule = db.get(LocalKpiRuleRecord, outcome.payload.get("rule_ref"))
        review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
        if review is not None:
            if (
                review.tenant_id != tenant_id or review.contract_type != "AgentLocalKpiFollowupReview"
                or _canonical_digest(review.contract_json) != review.sha256
                or review.contract_json.get("proposal_sha256") != proposal.sha256
                or review.contract_json.get("proposal_ref") != proposal.id
                or review.contract_json.get("outcome_ref") != proposal.contract_json.get("outcome_ref")
                or review.contract_json.get("outcome_sha256") != proposal.contract_json.get("outcome_sha256")
                or review.contract_json.get("reviewer_id") in {
                    proposal.contract_json.get("authored_by"),
                    outcome.evaluated_by, rule.authored_by,
                }
            ):
                raise HTTPException(500, f"Local KPI follow-up review integrity check failed for {proposal.id}")
            try:
                _validate_platform_contract(review.contract_json)
            except Exception as exc:
                raise HTTPException(500, f"Local KPI follow-up review contract is invalid for {proposal.id}") from exc
        serialized_proposal = _serialize_followup_proposal(proposal, review)
        reopening = _reopening_for_trigger(db, outcome, tenant_id)
        serialized_proposal["reopening"] = reopening
        decision_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(proposal.id)) if reopening else None
        serialized_proposal["replan_decision"] = (
            _verified_local_kpi_replan_decision(db, decision_record, tenant_id) if decision_record else None
        )
        serialized_proposal["replan_decision_authenticated_reviewer_id"] = (
            decision_record.authenticated_actor_id if decision_record else None
        )
        fabric_plan, plan_meaning_review = _verified_local_kpi_replan_fabric_plan(db, proposal, tenant_id)
        serialized_proposal["replan_fabric_plan"] = fabric_plan
        serialized_proposal["replan_fabric_plan_sha256"] = (
            _canonical_digest(fabric_plan) if fabric_plan else None
        )
        serialized_proposal["replan_fabric_plan_review"] = plan_meaning_review
        plan_review_record = (
            db.get(PlatformContractRecord, plan_meaning_review["id"])
            if plan_meaning_review else None
        )
        serialized_proposal["replan_fabric_plan_review_authenticated_reviewer_id"] = (
            plan_review_record.authenticated_actor_id if plan_review_record else None
        )
        simulation_authorization, replan_experiment = _verified_local_kpi_replan_simulation(db, proposal, tenant_id)
        serialized_proposal["replan_simulation_authorization"] = simulation_authorization
        simulation_auth_record = (
            db.get(PlatformContractRecord, simulation_authorization["id"])
            if simulation_authorization else None
        )
        serialized_proposal["replan_simulation_authorization_authenticated_reviewer_id"] = (
            simulation_auth_record.authenticated_actor_id if simulation_auth_record else None
        )
        serialized_proposal["replan_experiment"] = replan_experiment
        serialized_proposal["replan_measurement_authorization_authenticated_reviewer_id"] = None
        if fabric_plan:
            measurement_record = db.get(PlatformContractRecord, _replan_fabric_measurement_id(fabric_plan["id"]))
            if measurement_record:
                _, measurement_contract = _verified_local_benchmark(db, measurement_record.id, tenant_id)
                measurement_auth = db.get(PlatformContractRecord, _replan_fabric_measurement_auth_id(fabric_plan["id"]))
                serialized_proposal["replan_measurement_authorization"] = measurement_auth.contract_json
                serialized_proposal["replan_measurement_authorization_authenticated_reviewer_id"] = measurement_auth.authenticated_actor_id
                serialized_proposal["replan_benchmark"] = measurement_contract
            else:
                serialized_proposal["replan_measurement_authorization"] = None
                serialized_proposal["replan_benchmark"] = None
        followup_proposals.append(serialized_proposal)
    proposal_by_outcome = {item["outcome_ref"]: item for item in followup_proposals}
    resolutions = {}
    repeat_outcomes = set()
    for row in outcomes:
        benchmark = db.get(PlatformContractRecord, row.benchmark_id)
        if benchmark and benchmark.contract_json.get("proposal_ref"):
            repeat_outcomes.add(row.id)
        record = db.get(PlatformContractRecord, _followup_resolution_id(row.id))
        if record:
            try:
                resolutions[row.id] = _verified_followup_resolution(db, row, tenant_id)
            except Exception as exc:
                if isinstance(exc, HTTPException) and exc.status_code == 500:
                    raise
                raise HTTPException(500, f"Local KPI follow-up resolution integrity check failed for {row.id}") from exc
    repeat_measurement_metadata = {}
    repeat_measurement_runs = {}
    for outcome_id, resolution in resolutions.items():
        measurement_record = db.get(PlatformContractRecord, resolution["repeat_measurement_ref"])
        if measurement_record is None or measurement_record.tenant_id != tenant_id:
            raise HTTPException(500, f"Local KPI resolution lost its tenant-local repeat measurement for {outcome_id}")
        repeat_measurement_metadata[outcome_id] = {
            "contract_type": measurement_record.contract_type,
            "plan_ref": measurement_record.contract_json.get("plan_ref"),
        }
        measurement_run = db.scalar(select(DepartmentRun).where(
            DepartmentRun.id == measurement_record.run_id, DepartmentRun.tenant_id == tenant_id,
        ))
        if measurement_run is not None:
            try:
                event_records = verified_agent_run_event_records(db, measurement_run)
            except ValueError as exc:
                raise HTTPException(409, "AgentOS repeat measurement run event history failed integrity verification") from exc
            latest_event = event_records[-1] if event_records else None
            repeat_measurement_runs[outcome_id] = {
                "id": measurement_run.id,
                "status": measurement_run.status,
                "created_by": measurement_run.created_by,
                "event_count": len(event_records),
                "latest_event_type": (latest_event.event_json or {}).get("event_type") if latest_event else None,
                "latest_event_sequence": latest_event.sequence if latest_event else None,
                "latest_event_sha256": latest_event.event_sha256 if latest_event else None,
            }
    reopenings_by_resolved = {}
    reopening_rows = db.scalars(select(PlatformContractRecord).where(
        PlatformContractRecord.tenant_id == tenant_id,
        PlatformContractRecord.contract_type == "AgentLocalKpiOutcomeReopening",
    ))
    for reopening in reopening_rows:
        verified = _verified_kpi_outcome_reopening(db, reopening, tenant_id)
        reopenings_by_resolved[verified["resolved_outcome_ref"]] = verified
    runs = list(db.scalars(select(DepartmentRun).where(
        DepartmentRun.tenant_id == tenant_id,
        DepartmentRun.blueprint_id == "local-kpi-followup",
    ).order_by(DepartmentRun.created_at.desc())))
    try:
        events_by_run = {candidate.id: verified_agent_run_events(db, candidate) for candidate in runs}
    except ValueError as exc:
        logger.error("AgentOS event history verification failed while listing local KPIs: %s", exc)
        raise HTTPException(409, "AgentOS run event history failed integrity verification") from exc
    for proposal in followup_proposals:
        run = next((candidate for candidate in runs if any(
            event.get("event_type") == "agent_local_kpi_followup"
            and event.get("proposal_ref") == proposal["id"]
            and event.get("proposal_sha256") == proposal["sha256"]
            for event in events_by_run[candidate.id]
        )), None)
        proposal["agentos_run"] = None
        if run is not None:
            plan_record = db.get(PlatformContractRecord, f"agentos:local-kpi-followup-work-plan:{run.id}")
            plan_review = db.get(PlatformContractRecord, f"agentos:local-kpi-followup-plan-review:{run.id}")
            human_gate = db.scalar(select(WorkNodeRecord).where(
                WorkNodeRecord.run_id == run.id, WorkNodeRecord.tenant_id == tenant_id,
                WorkNodeRecord.gate_type == "human",
            ))
            proposal["agentos_run"] = {
                "id": run.id, "status": run.status,
                "work_plan_sha256": plan_record.sha256 if plan_record else None,
                "human_gate_status": human_gate.status if human_gate else None,
                "plan_review": plan_review.contract_json if plan_review else None,
            }
            authorization, measurement = _followup_measurement_records(db, run.id, tenant_id)
            proposal["measurement_authorization"] = authorization.contract_json if authorization else None
            proposal["measurement"] = measurement.contract_json if measurement else None
        else:
            proposal["measurement_authorization"] = None
            proposal["measurement"] = None
    return {
        "metric_scope": "tenant-private operational KPI; Fabric plan calculation only",
        "metric": "plan_evaluation_latency",
        "unit": "ms",
        "rules": [_serialize_rule(row, rule_reviews.get(row.id)) for row in rules],
        "benchmarks": benchmarks,
        "outcomes": [
            {**_serialize_outcome(row, outcome_reviews.get(row.id)),
             "source_agentos_run": source_runs_by_outcome.get(row.id),
             "follow_up_proposal": proposal_by_outcome.get(row.id),
             "repeat_followup_measurement": row.id in repeat_outcomes,
             "follow_up_resolution": resolutions.get(row.id),
             "follow_up_resolution_agentos_run": repeat_measurement_runs.get(row.id),
             "repeat_measurement_contract_type": repeat_measurement_metadata.get(row.id, {}).get("contract_type"),
             "repeat_measurement_plan_ref": repeat_measurement_metadata.get(row.id, {}).get("plan_ref"),
             "reopened_by": reopenings_by_resolved.get(row.id)}
             | {"lab_provenance_links": provenance_by_outcome.get(row.id, [])}
            for row in outcomes
        ],
        "follow_up_proposals": followup_proposals,
        "evidence_limits": [
            "Local planner timing is not target-model performance, hardware evidence, or a public Atlas KPI.",
            "Evaluations are private candidates and do not change a public watchlist status or claim.",
            "A breach remains pending human follow-up; this endpoint does not execute or deploy a plan.",
        ],
    }


class LocalKpiLabProvenanceInput(BaseModel):
    packet_id: str = Field(min_length=1, max_length=200)


@router.post("/outcomes/{outcome_id}/lab-provenance-links", status_code=201)
def link_lab_packet_to_local_kpi_outcome(
    outcome_id: str, body: LocalKpiLabProvenanceInput,
    actor: str = Depends(require_atlas_capability("operations.manage")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(actor)
    outcome = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.id == outcome_id, LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ))
    if outcome is None:
        raise HTTPException(404, "Unknown tenant-owned local KPI outcome")
    if not _local_kpi_outcome_integrity_valid(outcome):
        raise HTTPException(409, "Local KPI outcome failed its stored digest or actor consistency check")
    outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id,
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    ))
    if outcome_review is None or outcome_review.outcome_sha256 != outcome.outcome_sha256 or outcome_review.decision not in {"accept_for_internal_followup", "accept_as_resolved"}:
        raise HTTPException(409, "KPI outcome requires a valid independent acceptance before provenance linking")
    if actor in {outcome.evaluated_by, outcome_review.reviewer}:
        raise HTTPException(409, "Outcome evaluator and outcome reviewer cannot author its provenance link")
    packet = db.scalar(select(LabAuditReviewPacketRecord).where(
        LabAuditReviewPacketRecord.id == body.packet_id,
        LabAuditReviewPacketRecord.tenant_id == tenant_id,
    ))
    if packet is None:
        raise HTTPException(404, "Unknown tenant-owned lab audit packet")
    try:
        archive = json.loads(packet.archive_json)
    except (TypeError, ValueError) as exc:
        raise HTTPException(409, "Retained lab packet archive is not valid JSON") from exc
    report = verify_lab_audit(archive)
    if (packet.report_sha256 != _canonical_digest(packet.report_json)
            or packet.report_sha256 != _canonical_digest(report)
            or report.get("valid") is not True
            or packet.evidence_class != "deterministic_local_lab_simulation"):
        raise HTTPException(409, "Lab packet report failed integrity verification")
    packet_review = db.scalar(select(LabAuditReviewDecisionRecord).where(
        LabAuditReviewDecisionRecord.packet_id == packet.id,
        LabAuditReviewDecisionRecord.tenant_id == tenant_id,
    ).order_by(LabAuditReviewDecisionRecord.created_at.desc(), LabAuditReviewDecisionRecord.id.desc()).limit(1))
    if packet_review is None or packet_review.decision != "accept_for_internal_review" or packet_review.packet_sha256 != packet.archive_sha256 or packet_review.report_sha256 != packet.report_sha256:
        raise HTTPException(409, "Lab packet requires a current independent internal-review acceptance")
    if actor in {packet.uploaded_by, packet_review.reviewer}:
        raise HTTPException(409, "Packet uploader and packet reviewer cannot author its provenance link")
    existing = db.scalar(select(LocalKpiLabProvenanceLinkRecord).where(
        LocalKpiLabProvenanceLinkRecord.tenant_id == tenant_id,
        LocalKpiLabProvenanceLinkRecord.outcome_id == outcome.id,
        LocalKpiLabProvenanceLinkRecord.packet_id == packet.id,
    ))
    if existing:
        raise HTTPException(409, "This KPI outcome is already linked to that packet")
    now = datetime.now(timezone.utc).isoformat()
    review_digest = _canonical_digest({"id": packet_review.id, "packet_id": packet_review.packet_id,
        "tenant_id": packet_review.tenant_id,
        "reviewer": packet_review.reviewer, "decision": packet_review.decision,
        "rationale": packet_review.rationale, "packet_sha256": packet_review.packet_sha256,
        "report_sha256": packet_review.report_sha256, "created_at": packet_review.created_at})
    values = {"id": str(uuid4()), "tenant_id": tenant_id, "outcome_id": outcome.id,
        "packet_id": packet.id, "packet_sha256": packet.archive_sha256, "report_sha256": packet.report_sha256,
        "packet_review_id": packet_review.id, "packet_review_sha256": review_digest,
        "outcome_sha256": outcome.outcome_sha256, "outcome_review_id": outcome_review.id,
        "outcome_review_sha256": _canonical_digest({"id": outcome_review.id, "outcome_id": outcome_review.outcome_id,
            "decision": outcome_review.decision, "reviewer": outcome_review.reviewer,
            "rationale": outcome_review.rationale, "outcome_sha256": outcome_review.outcome_sha256,
            "created_at": outcome_review.created_at}), "linked_by": actor, "created_at": now}
    row = LocalKpiLabProvenanceLinkRecord(**values, link_sha256=_canonical_digest(values))
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "This KPI outcome is already linked to that packet") from exc
    return {**values, "link_sha256": row.link_sha256,
        "lab_evidence_class": packet.evidence_class,
        "kpi_evidence_class": outcome.payload.get("evidence_class", "local_measured_unattested"),
        "integrity_valid": True}


@router.post("/rules", status_code=201)
def create_local_kpi_rule(body: LocalKpiRuleInput, reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    now = datetime.now(timezone.utc).isoformat()
    rule_id = f"local-kpi-rule:{uuid4().hex}"
    rule = {
        "contract_type": "LocalKpiRule", "contract_version": "1.8.0",
        "id": rule_id, "created_at": now,
        "producer": {
            "system": "signal_desk", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": _producer_revision(),
        },
        "tenant_id": tenant_id,
        "policy_id": "local-fabric-plan-latency-v1",
        "name": body.name.strip(),
        "metric": "plan_evaluation_latency",
        "scope": "fabric_plan_candidate_enumeration",
        "unit": "ms",
        "direction": "lower_is_better",
        "target_max_ms": body.target_max_ms,
        "breach_above_ms": body.breach_above_ms,
        "interpretation_policy": LOCAL_KPI_INTERPRETATION_POLICY_V1,
        "interpretation_policy_sha256": _canonical_digest(LOCAL_KPI_INTERPRETATION_POLICY_V1),
        "rationale": body.rationale.strip(),
        "authored_by": reviewer,
        "created_at": now,
        "claims_allowed": False,
    }
    _validate_platform_contract(rule)
    row = LocalKpiRuleRecord(
        id=rule_id, tenant_id=tenant_id,
        authored_by=reviewer, created_at=now, rule_sha256=_canonical_digest(rule), payload=rule,
    )
    db.add(row)
    db.commit()
    return _serialize_rule(row, None)


@router.post("/rules/{rule_id}/reviews", status_code=201)
def review_local_kpi_rule(rule_id: str, body: LocalKpiRuleReviewInput, reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    rule = db.scalar(select(LocalKpiRuleRecord).where(
        LocalKpiRuleRecord.id == rule_id, LocalKpiRuleRecord.tenant_id == tenant_id,
    ))
    if rule is None:
        raise HTTPException(404, "Unknown local KPI rule")
    if reviewer == rule.authored_by:
        raise HTTPException(403, "A different reviewer must approve the local KPI mapping")
    if _canonical_digest(rule.payload) != rule.rule_sha256:
        raise HTTPException(409, "Local KPI rule failed its stored digest check")
    if rule.payload.get("contract_version") == "1.8.0":
        _verified_kpi_interpretation(rule.payload)
    existing = db.scalar(select(LocalKpiRuleReviewRecord).where(
        LocalKpiRuleReviewRecord.rule_id == rule.id, LocalKpiRuleReviewRecord.tenant_id == tenant_id,
    ))
    if existing:
        if (
            existing.rule_sha256 == rule.rule_sha256
            and existing.reviewer == reviewer
            and existing.decision == body.decision
            and existing.rationale == body.rationale.strip()
        ):
            return _serialize_rule(rule, existing)
        raise HTTPException(409, "This local KPI rule already has an append-only review")
    now = datetime.now(timezone.utc).isoformat()
    review = LocalKpiRuleReviewRecord(
        id=f"local-kpi-rule-review:{uuid4().hex}", rule_id=rule.id, tenant_id=tenant_id,
        rule_sha256=rule.rule_sha256, decision=body.decision, reviewer=reviewer,
        rationale=body.rationale.strip(), created_at=now,
    )
    db.add(review)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Local KPI rule review conflicted; refresh and inspect the saved review") from exc
    return _serialize_rule(rule, review)


@router.post("/rules/{rule_id}/evaluate", status_code=201)
def evaluate_local_kpi_rule(rule_id: str, body: LocalKpiEvaluateInput, reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    rule = db.scalar(select(LocalKpiRuleRecord).where(
        LocalKpiRuleRecord.id == rule_id, LocalKpiRuleRecord.tenant_id == tenant_id,
    ))
    if rule is None:
        raise HTTPException(404, "Unknown local KPI rule")
    if _canonical_digest(rule.payload) != rule.rule_sha256:
        raise HTTPException(409, "Local KPI rule failed its stored digest check")
    review = db.scalar(select(LocalKpiRuleReviewRecord).where(
        LocalKpiRuleReviewRecord.rule_id == rule.id, LocalKpiRuleReviewRecord.tenant_id == tenant_id,
    ))
    if review is None or review.decision != "accept" or review.rule_sha256 != rule.rule_sha256:
        raise HTTPException(409, "An independently accepted KPI mapping is required before evaluation")
    policy_versioned = rule.payload.get("contract_version") == "1.8.0"
    if policy_versioned:
        interpretation_policy, interpretation_policy_sha256 = _verified_kpi_interpretation(rule.payload)
    else:
        # Preserve pre-1.8 rule behavior while new rule approvals adopt the
        # explicit, digest-pinned criteria contract.
        interpretation_policy = LOCAL_KPI_INTERPRETATION_POLICY_V1
        interpretation_policy_sha256 = _canonical_digest(interpretation_policy)
    if reviewer == rule.authored_by:
        raise HTTPException(403, "The KPI rule author cannot run its evaluation")
    benchmark, contract = _verified_local_benchmark(db, body.benchmark_id, tenant_id)
    metric = contract["benchmark"]
    if (metric.get("metric"), metric.get("benchmark_scope"), metric.get("unit")) != (
        rule.payload["metric"], rule.payload["scope"], rule.payload["unit"],
    ):
        raise HTTPException(422, "Benchmark metric, scope, or unit does not match the reviewed KPI rule")
    existing = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
        LocalKpiOutcomeRecord.request_key == body.request_key,
    ))
    if existing:
        if not _local_kpi_outcome_integrity_valid(existing):
            raise HTTPException(500, "Saved local KPI outcome failed its digest check")
        same = existing.rule_id == rule.id and existing.benchmark_id == benchmark.id
        if not same:
            raise HTTPException(409, "The evaluation request key was already used for another rule or benchmark")
        saved_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
            LocalKpiOutcomeReviewRecord.outcome_id == existing.id,
            LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
        ))
        return _serialize_outcome(existing, saved_review)

    value = metric["median_ms"]
    target = rule.payload["target_max_ms"]
    breach = rule.payload["breach_above_ms"]
    if policy_versioned:
        state = _classify_local_kpi_value(value, target, breach, interpretation_policy)
    else:
        if not math.isfinite(value):
            raise HTTPException(409, "Benchmark median is not a finite value")
        state = "on_track" if value <= target else "watch" if value <= breach else "breach"
    now = datetime.now(timezone.utc).isoformat()
    outcome_id = f"local-kpi-outcome:{uuid4().hex}"
    payload = {
        "contract_type": "LocalKpiEvaluation", "contract_version": "1.8.0" if policy_versioned else "1.7.0",
        "id": outcome_id, "created_at": now,
        "producer": {
            "system": "signal_desk", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": _producer_revision(),
        },
        "tenant_id": tenant_id,
        "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
        "rule_review_ref": review.id,
        "benchmark_ref": benchmark.id, "benchmark_sha256": benchmark.sha256,
        "run_id": contract["run_id"], "plan_ref": contract["plan_ref"],
        "selected_candidate_id": contract["selected_candidate_id"],
        "metric": "plan_evaluation_latency", "scope": "fabric_plan_candidate_enumeration",
        "value": value, "unit": "ms", "target_max_ms": target,
        "breach_above_ms": breach, "state": state,
        "follow_up_state": "awaiting_human_followup" if state == "breach" else "none",
        "review_required": True, "evidence_class": "local_measured_unattested",
        "hardware_evidence": "unknown", "model_kpi_evidence": "unknown",
        "evaluator": reviewer, "request_key": body.request_key,
        "provider_calls": 0, "external_writes": 0,
        "execution_authorized": False, "deployment_authorized": False,
        "claims_allowed": False,
    }
    if policy_versioned:
        payload["interpretation_policy_version"] = interpretation_policy["policy_version"]
        payload["interpretation_policy_sha256"] = interpretation_policy_sha256
    _validate_platform_contract(payload)
    outcome_sha256 = _canonical_digest(payload)
    row = LocalKpiOutcomeRecord(
        id=outcome_id, tenant_id=tenant_id, rule_id=rule.id, benchmark_id=benchmark.id,
        evaluated_by=reviewer, request_key=body.request_key, created_at=now, outcome_sha256=outcome_sha256,
        payload=payload,
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Local KPI evaluation conflicted; refresh and inspect the saved outcome") from exc
    return _serialize_outcome(row, None)


@router.post("/outcomes/{outcome_id}/reviews", status_code=201)
def review_local_kpi_outcome(outcome_id: str, body: LocalKpiOutcomeReviewInput, reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    outcome = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.id == outcome_id, LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ))
    if outcome is None:
        raise HTTPException(404, "Unknown local KPI outcome")
    evaluator = _require_verified_outcome_evaluator(outcome)
    if reviewer == evaluator:
        raise HTTPException(403, "A different reviewer must review the KPI outcome")
    repeat_lineage = _verified_repeat_measurement_for_outcome(db, outcome, tenant_id)
    if repeat_lineage is not None:
        benchmark, _measurement, _proposal = repeat_lineage
        authorization = db.get(PlatformContractRecord, benchmark.contract_json.get("measurement_authorization_ref"))
        if authorization is not None and authorization.contract_type == "AgentLocalKpiReplanFabricMeasurementAuthorization":
            plan = db.get(PlatformContractRecord, benchmark.contract_json.get("plan_ref"))
            plan_review = db.get(PlatformContractRecord, authorization.contract_json.get("plan_review_ref"))
            simulation_authorization = db.get(PlatformContractRecord, authorization.contract_json.get("simulation_authorization_ref"))
            source_outcome = db.get(LocalKpiOutcomeRecord, authorization.contract_json.get("outcome_ref"))
            source_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
                LocalKpiOutcomeReviewRecord.outcome_id == source_outcome.id,
                LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
            )) if source_outcome else None
            source_proposal = db.get(PlatformContractRecord, authorization.contract_json.get("proposal_ref"))
            source_proposal_review = db.get(PlatformContractRecord, _followup_review_id(source_proposal.id)) if source_proposal else None
            source_replan_record = db.get(PlatformContractRecord, _outcome_replan_decision_id(source_proposal.id)) if source_proposal else None
            source_replan = _verified_local_kpi_replan_decision(db, source_replan_record, tenant_id) if source_replan_record else None
            prior_resolution = db.get(LocalKpiOutcomeRecord, source_replan.get("resolved_outcome_ref")) if source_replan else None
            resolution = _verified_followup_resolution(db, prior_resolution, tenant_id) if prior_resolution else None
            rule = db.get(LocalKpiRuleRecord, outcome.rule_id)
            independent_from = {
                authorization.contract_json.get("reviewer_id"),
                plan_review.contract_json.get("reviewer_id") if plan_review else None,
                simulation_authorization.contract_json.get("reviewer_id") if simulation_authorization else None,
                plan.contract_json.get("extensions", {}).get("rooflineos", {}).get("local_kpi_replan", {}).get("authored_by") if plan else None,
                source_outcome.evaluated_by if source_outcome else None,
                source_review.reviewer if source_review else None,
                source_proposal.contract_json.get("authored_by") if source_proposal else None,
                source_proposal_review.contract_json.get("reviewer_id") if source_proposal_review else None,
                rule.authored_by if rule else None,
                resolution.get("reviewer_id") if resolution else None,
            }
            if reviewer in independent_from:
                raise HTTPException(403, "Meaning Review of a replan KPI outcome must be independent of its plan, simulation, measurement, and source gates")
    if body.decision == "accept_for_internal_followup" and outcome.payload.get("state") != "breach":
        raise HTTPException(422, "Only a verified KPI breach can be accepted for internal follow-up")
    if body.decision == "accept_as_resolved" and (
        outcome.payload.get("state") != "on_track" or repeat_lineage is None
    ):
        raise HTTPException(422, "Only an on-track repeat measurement can resolve a previously accepted breach")
    existing = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id,
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    ))
    if existing:
        if (
            existing.outcome_sha256 == outcome.outcome_sha256
            and existing.reviewer == reviewer
            and existing.decision == body.decision
            and existing.rationale == body.rationale.strip()
        ):
            proposal = db.get(PlatformContractRecord, _followup_proposal_id(outcome.id))
            if body.decision == "accept_for_internal_followup" and proposal is None:
                raise HTTPException(500, "Accepted local KPI breach is missing its durable follow-up proposal")
            resolution = _verified_followup_resolution(db, outcome, tenant_id)
            reopening = _reopening_for_trigger(db, outcome, tenant_id)
            return {
                **_serialize_outcome(outcome, existing),
                "follow_up_proposal": (
                    _serialize_followup_proposal(proposal, db.get(PlatformContractRecord, _followup_review_id(proposal.id)))
                    if proposal else None
                ),
                "follow_up_resolution": resolution,
                "reopening": reopening,
            }
        raise HTTPException(409, "This local KPI outcome already has an append-only review")
    now = datetime.now(timezone.utc).isoformat()
    review = LocalKpiOutcomeReviewRecord(
        id=f"local-kpi-outcome-review:{uuid4().hex}", outcome_id=outcome.id,
        tenant_id=tenant_id, outcome_sha256=outcome.outcome_sha256,
        decision=body.decision, reviewer=reviewer, rationale=body.rationale.strip(), created_at=now,
    )
    db.add(review)
    proposal = None
    if body.decision == "accept_for_internal_followup":
        proposal_contract = {
            "contract_type": "AgentLocalKpiFollowupProposal", "contract_version": "1.9.0" if repeat_lineage else "1.8.0",
            "id": _followup_proposal_id(outcome.id), "created_at": now,
            "producer": {
                "system": "agentos", "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
                "revision": _producer_revision(),
            },
            "tenant_id": tenant_id, "source_run_id": outcome.payload["run_id"],
            "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
            "rule_ref": outcome.payload["rule_ref"], "rule_sha256": outcome.payload["rule_sha256"],
            "benchmark_ref": outcome.payload["benchmark_ref"], "benchmark_sha256": outcome.payload["benchmark_sha256"],
            "authored_by": reviewer,
            "objective": "Investigate the local Fabric planner latency breach with a fresh, bounded sample set.",
            "proposed_steps": [
                "repeat_five_sample_local_planner_benchmark",
                "compare_median_and_sample_spread_to_pinned_breach",
                "return_threshold_or_workflow_changes_for_operator_review",
            ],
            "state": "awaiting_independent_review", "review_required": True,
            "scope": "tenant_local_fabric_plan_candidate_enumeration_only",
            "evidence_class": "local_measured_unattested", "hardware_evidence": "unknown",
            "model_kpi_evidence": "unknown", "provider_calls": 0, "external_writes": 0,
            "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
        }
        if repeat_lineage:
            benchmark, measurement, preceding = repeat_lineage
            proposal_contract.update({
                "continuation_of": preceding.id, "continuation_of_sha256": preceding.sha256,
                "repeat_measurement_ref": measurement.id, "repeat_measurement_sha256": measurement.sha256,
                "baseline_median_ms": measurement.contract_json["baseline_median_ms"],
                "measured_median_ms": measurement.contract_json["measured_median_ms"],
                "median_delta_ms": measurement.contract_json["median_delta_ms"],
                "change_from_baseline": measurement.contract_json["change_from_baseline"],
            })
        _validate_platform_contract(proposal_contract)
        proposal = PlatformContractRecord(
            id=proposal_contract["id"], run_id=outcome.payload["run_id"], tenant_id=tenant_id,
            contract_type=proposal_contract["contract_type"],
            sha256=_canonical_digest(proposal_contract), contract_json=proposal_contract,
        )
        db.add(proposal)
    reopening = None
    if body.decision == "accept_for_internal_followup" and proposal is not None:
        reopening = _record_reopening_for_accepted_breach(db, outcome, review, proposal, tenant_id)
    resolution = None
    if repeat_lineage and body.decision in {"accept_for_internal_followup", "accept_as_resolved"}:
        benchmark, measurement, preceding = repeat_lineage
        resolved = body.decision == "accept_as_resolved"
        resolution_contract = {
            "contract_type": "AgentLocalKpiFollowupResolution", "contract_version": "1.9.0",
            "id": _followup_resolution_id(outcome.id), "created_at": now,
            "producer": {
                "system": "agentos", "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
                "revision": _producer_revision(),
            },
            "tenant_id": tenant_id, "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
            "outcome_review_id": review.id, "reviewer_id": reviewer,
            "review_decision": body.decision, "review_rationale": body.rationale.strip(),
            "preceding_proposal_ref": preceding.id, "preceding_proposal_sha256": preceding.sha256,
            "repeat_measurement_ref": measurement.id, "repeat_measurement_sha256": measurement.sha256,
            "repeat_benchmark_ref": benchmark.id, "repeat_benchmark_sha256": benchmark.sha256,
            "resolution": "resolved" if resolved else "breach_persists",
            "continuation_proposal_ref": proposal.id if proposal else None,
            "continuation_proposal_sha256": proposal.sha256 if proposal else None,
            "evidence_class": "local_measured_unattested", "provider_calls": 0,
            "external_writes": 0, "execution_authorized": False,
            "deployment_authorized": False, "claims_allowed": False,
        }
        _validate_platform_contract(resolution_contract)
        resolution = PlatformContractRecord(
            id=resolution_contract["id"], run_id=outcome.payload["run_id"], tenant_id=tenant_id,
            contract_type=resolution_contract["contract_type"],
            sha256=_canonical_digest(resolution_contract), contract_json=resolution_contract,
        )
        db.add(resolution)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Local KPI outcome review conflicted; refresh and inspect the saved outcome") from exc
    return {
        **_serialize_outcome(outcome, review),
        "follow_up_proposal": _serialize_followup_proposal(proposal, None) if proposal else None,
        "follow_up_resolution": resolution.contract_json if resolution else None,
        "reopening": reopening,
    }


@router.post("/follow-ups/{proposal_id}/reviews", status_code=201)
def review_local_kpi_followup(
    proposal_id: str, body: LocalKpiOutcomeReviewInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local AgentOS follow-up proposal")
    if _canonical_digest(proposal.contract_json) != proposal.sha256:
        raise HTTPException(409, "AgentOS follow-up proposal failed its stored digest check")
    if body.decision == "accept_as_resolved":
        raise HTTPException(422, "Proposal reviews cannot resolve KPI outcomes")
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    _require_verified_outcome_evaluator(outcome)
    rule = db.get(LocalKpiRuleRecord, outcome.payload.get("rule_ref"))
    if reviewer in {proposal.contract_json.get("authored_by"), outcome.evaluated_by, rule.authored_by}:
        raise HTTPException(403, "A different reviewer must review the AgentOS follow-up proposal")
    review_id = _followup_review_id(proposal.id)
    existing = db.get(PlatformContractRecord, review_id)
    if existing is not None:
        saved = existing.contract_json
        if (
            existing.tenant_id == tenant_id and existing.contract_type == "AgentLocalKpiFollowupReview"
            and _canonical_digest(saved) == existing.sha256
            and saved.get("proposal_sha256") == proposal.sha256
            and saved.get("reviewer_id") == reviewer
            and saved.get("decision") == body.decision
            and saved.get("rationale") == body.rationale.strip()
        ):
            return _serialize_followup_proposal(proposal, existing)
        raise HTTPException(409, "This AgentOS follow-up proposal already has an append-only review")
    now = datetime.now(timezone.utc).isoformat()
    review_contract = {
        "contract_type": "AgentLocalKpiFollowupReview", "contract_version": "1.8.0",
        "id": review_id, "created_at": now,
        "producer": {
            "system": "agentos", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": _producer_revision(),
        },
        "tenant_id": tenant_id, "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
        "decision": body.decision, "rationale": body.rationale.strip(), "reviewer_id": reviewer,
        "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(review_contract)
    review = PlatformContractRecord(
        id=review_id, run_id=proposal.run_id, tenant_id=tenant_id,
        contract_type=review_contract["contract_type"],
        sha256=_canonical_digest(review_contract), contract_json=review_contract,
    )
    db.add(review)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "AgentOS follow-up review conflicted; refresh and inspect the saved review") from exc
    return _serialize_followup_proposal(proposal, review)
