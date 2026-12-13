"""Pure helper, ID-derivation, serialization, and verification services for local KPIs."""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select

from ..db.local_kpis_models import (
    LOCAL_KPI_INTERPRETATION_POLICY_V1,
    LocalKpiOutcomeRecord,
    LocalKpiOutcomeReviewRecord,
    LocalKpiRuleRecord,
    LocalKpiRuleReviewRecord,
)
from ..db.models import AgentRunJobRecord, DepartmentRun, PlatformContractRecord
from ..schemas.fabric import ClusterPlanRequest
from ..services.agent_dag import (
    _current_local_kpi_followup_context,
    _producer_revision,
    _validate_platform_contract,
)
from ..services.fabric_router import plan_cluster
from ..services.local_benchmark import verify_local_benchmark_contract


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
    from ..routers.agents import AgentPlanReviewDecisionRecord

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
