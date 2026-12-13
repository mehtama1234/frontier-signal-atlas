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
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..db.local_kpis_models import (
    LOCAL_KPI_INTERPRETATION_POLICY_V1,
    LocalKpiLabProvenanceLinkRecord,
    LocalKpiOutcomeRecord,
    LocalKpiOutcomeReviewRecord,
    LocalKpiRuleRecord,
    LocalKpiRuleReviewRecord,
    _reject_delete,
    _reject_update,
)
from ..db.models import AgentRunJobRecord, DepartmentRun, LabAuditReviewPacketRecord, LabAuditReviewDecisionRecord, PlatformContractRecord, WorkNodeRecord, verified_agent_run_event_records, verified_agent_run_events
from ..db.session import session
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
from ..schemas.local_kpis import (
    LocalKpiEvaluateInput,
    LocalKpiOutcomeReviewInput,
    LocalKpiReplanDecisionInput,
    LocalKpiReplanFabricMeasurementAuthorizationInput,
    LocalKpiReplanFabricPlanInput,
    LocalKpiReplanFabricPlanReviewInput,
    LocalKpiReplanFabricSimulationAuthorizationInput,
    LocalKpiRuleInput,
    LocalKpiRuleReviewInput,
)
from .agents import AgentPlanReviewDecisionRecord

from ..services.local_kpis_service import (  # noqa: F401
    _canonical_digest,
    _classify_local_kpi_value,
    _followup_measurement_records,
    _followup_proposal_id,
    _followup_resolution_id,
    _followup_review_id,
    _local_kpi_outcome_integrity_valid,
    _outcome_reopening_id,
    _outcome_replan_decision_id,
    _record_reopening_for_accepted_breach,
    _reopening_for_trigger,
    _replan_fabric_measurement_auth_id,
    _replan_fabric_measurement_id,
    _replan_fabric_measurement_summary_id,
    _replan_fabric_plan_id,
    _replan_fabric_review_id,
    _replan_fabric_simulation_auth_id,
    _replan_fabric_simulation_id,
    _replayed_replan_fabric_scenario,
    _require_verified_outcome_evaluator,
    _serialize_followup_proposal,
    _serialize_outcome,
    _serialize_rule,
    _verified_followup_outcome,
    _verified_followup_resolution,
    _verified_kpi_interpretation,
    _verified_kpi_outcome_reopening,
    _verified_local_benchmark,
    _verified_local_kpi_replan_decision,
    _verified_local_kpi_replan_fabric_plan,
    _verified_local_kpi_replan_simulation,
    _verified_repeat_measurement_for_outcome,
)

router = APIRouter(prefix="/operations/local-kpis")
logger = logging.getLogger(__name__)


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
