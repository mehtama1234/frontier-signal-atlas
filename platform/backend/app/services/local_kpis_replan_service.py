"""Replan decision, Fabric plan, simulation, and measurement services for local KPIs."""
from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..db.local_kpis_models import (
    LocalKpiOutcomeRecord,
    LocalKpiOutcomeReviewRecord,
    LocalKpiRuleRecord,
)
from ..db.models import PlatformContractRecord
from ..schemas.fabric import ClusterPlanRequest
from ..schemas.local_kpis import (
    LocalKpiReplanDecisionInput,
    LocalKpiReplanFabricMeasurementAuthorizationInput,
    LocalKpiReplanFabricPlanInput,
    LocalKpiReplanFabricPlanReviewInput,
    LocalKpiReplanFabricSimulationAuthorizationInput,
)
from ..services.agent_dag import _producer_revision, _validate_platform_contract
from ..services.fabric_router import plan_cluster
from ..services.local_benchmark import benchmark_plan_evaluation
from ..services.local_kpis_service import (
    _canonical_digest,
    _followup_review_id,
    _outcome_reopening_id,
    _outcome_replan_decision_id,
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
    _verified_followup_outcome,
    _verified_followup_resolution,
    _verified_local_benchmark,
    _verified_local_kpi_replan_decision,
    _verified_local_kpi_replan_fabric_plan,
    _verified_local_kpi_replan_simulation,
)


def review_local_kpi_replan_decision_service(
    db,
    proposal_id: str,
    body: LocalKpiReplanDecisionInput,
    reviewer: str,
    tenant_id: str,
) -> dict:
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


def create_local_kpi_replan_fabric_plan_service(
    db,
    proposal_id: str,
    body: LocalKpiReplanFabricPlanInput,
    reviewer: str,
    tenant_id: str,
) -> dict:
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
    benchmark_record, _benchmark = _verified_local_benchmark(db, outcome.benchmark_id, tenant_id)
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


def review_local_kpi_replan_fabric_plan_service(
    db,
    proposal_id: str,
    body: LocalKpiReplanFabricPlanReviewInput,
    reviewer: str,
    tenant_id: str,
) -> dict:
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local AgentOS follow-up proposal")
    plan, _prior_review = _verified_local_kpi_replan_fabric_plan(db, proposal, tenant_id)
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


def authorize_and_run_local_kpi_replan_fabric_simulation_service(
    db,
    proposal_id: str,
    body: LocalKpiReplanFabricSimulationAuthorizationInput,
    reviewer: str,
    tenant_id: str,
) -> dict:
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
        "artifacts": [{"artifact_id": f"artifact:simulation:{hashlib.sha256(plan['id'].encode()).hexdigest()[:24]}",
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


def authorize_and_measure_local_kpi_replan_fabric_service(
    db,
    proposal_id: str,
    body: LocalKpiReplanFabricMeasurementAuthorizationInput,
    reviewer: str,
    tenant_id: str,
    benchmark_fn=benchmark_plan_evaluation,
) -> dict:
    """Measure the local planner only after a separate, digest-pinned reviewer authorization."""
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
        _benchmark, contract = _verified_local_benchmark(db, benchmark_id, tenant_id)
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
        measured = benchmark_fn(lambda: plan_cluster(request, include_candidate_scenarios=True))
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
        _saved, saved_contract = _verified_local_benchmark(db, benchmark_id, tenant_id)
        saved_authorization = db.get(PlatformContractRecord, auth_id)
        if (saved_contract.get("measurement_authorization_ref") == auth_id
            and saved_authorization is not None
            and saved_authorization.authenticated_actor_id == reviewer == saved_authorization.contract_json.get("reviewer_id")):
            return {"authorization": saved_authorization.contract_json, "authenticated_reviewer_id": reviewer,
                    "benchmark": saved_contract, "measurement": db.get(PlatformContractRecord, _replan_fabric_measurement_summary_id(plan["id"])).contract_json}
        raise HTTPException(409, "A concurrent measurement authorization was recorded for this Fabric plan") from exc
    return {"authorization": authorization, "authenticated_reviewer_id": reviewer,
            "benchmark": benchmark, "measurement": summary}
