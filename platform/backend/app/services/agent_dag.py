import ast
import importlib.util
import json
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

from jsonschema import Draft202012Validator, FormatChecker

from sqlalchemy import select

from ..db.models import (
    AgentRunCancellationRecord,
    DepartmentRun,
    LabDefinition,
    PlatformContractRecord,
    ProviderCallAttemptRecord,
    ProviderCallResultRecord,
    ThemeRecord,
    WatchlistSignal,
    WorkNodeRecord,
    verified_agent_run_events,
)
from ..db.session import ROOT, Session
from ..routers.decisions import DecisionRun
from ..routers.outcomes import OutcomeRecord
from ..services.outcome_provenance import agent_verifier_origin_snapshot
from ..services.rooflineos_task_evaluation import RooflineTaskEvaluationError, verify_rooflineos_task_evaluation
from ..schemas.fabric import SpeculativeWorkload
from ..services.atlas_service import record
from ..services.fabric_router import speculative_simulate
from ..services.lab_runner import execute
from ..services.model_router import (
    EXTRACTION_QUESTION,
    MAX_PROVIDER_CALLS_PER_EXTRACTION,
    MAX_PROVIDER_CALLS_PER_RUN,
    ModelRouter,
    ProviderCallAuditError,
    ProviderCallBudgetExceeded,
    ProviderCallCancelled,
)
from ..services.phase_reference import _survival_rate
from ..services.provenance import producer_revision as _producer_revision

PLANS = {
    "research-paper-to-mml": [
        ("ingest", "no_think", "json_schema"),
        ("extract", "no_think", "citation_pin"),
        ("why_ladder", "think", "json_schema"),
        ("lab_check", "no_think", "shell_exit_0"),
        ("meaning_review", "think", "human"),
        ("publish", "no_think", "json_schema"),
    ],
    "2027-watchlist-audit": [
        ("fetch_kpi", "no_think", "json_schema"),
        ("red_team", "think", "json_schema"),
        ("threshold_check", "no_think", "json_schema"),
        ("kelly_survival", "think", "deterministic_sim"),
    ],
    "code-pr-verifier-dept": [
        ("spec", "think", "json_schema"),
        ("implement", "think", "json_schema"),
        ("pytest", "no_think", "shell_exit_0"),
        ("security_lint", "no_think", "ast_check"),
    ],
    "roofline-plan-review": [
        ("import_plan", "no_think", "json_schema"),
        ("verify_plan_provenance", "no_think", "content_hashes"),
        ("verify_plan_bounds", "no_think", "resource_bounds"),
        ("verify_plan_policy", "no_think", "safety_policy"),
        ("record_plan_verification", "no_think", "json_schema"),
    ],
    "decision-outcome-replan": [
        ("pin_reopening", "no_think", "content_hashes"),
        ("draft_replan", "think", "json_schema"),
        ("verify_replan", "no_think", "safety_policy"),
        ("review_replan", "think", "human"),
    ],
    "local-kpi-followup": [
        ("pin_local_kpi_followup", "no_think", "content_hashes"),
        ("draft_local_kpi_followup_work_plan", "no_think", "json_schema"),
        ("verify_local_kpi_followup_work_plan", "no_think", "safety_policy"),
        ("review_local_kpi_followup_work_plan", "think", "human"),
    ],
}


@lru_cache(maxsize=1)
def _platform_contract_validator():
    schema_path = Path(__file__).resolve().parents[4] / "contracts/platform/v1/schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def _validate_platform_contract(value: dict) -> None:
    _platform_contract_validator().validate(value)


def _canonical_digest(value: dict) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _current_replan_context(db, prior: dict) -> dict:
    """Re-read and verify the exact unresolved outcome when each replan gate runs."""
    from ..routers.decisions import DecisionRun
    from ..routers.outcomes import OutcomeOrigin, OutcomeRecord, _resolve_origin, snapshot, unresolved_reopening_ids

    agent_run = db.get(DepartmentRun, prior.get("_agent_run_id"))
    context = prior.get("_platform_input")
    if (
        agent_run is None
        or agent_run.blueprint_id != "decision-outcome-replan"
        or not isinstance(context, dict)
        or set(context) != {"decision_run_id", "opening_sample_id", "tenant_id"}
        or context["tenant_id"] != agent_run.tenant_id
    ):
        raise ValueError("AgentOS replan context is missing or mismatched")
    decision = db.scalar(
        select(DecisionRun).where(
            DecisionRun.id == context["decision_run_id"],
            DecisionRun.tenant_id == agent_run.tenant_id,
        )
    )
    if decision is None or not decision.signed_review:
        raise ValueError("The linked signed DecisionRun is no longer available in this tenant")
    opening = db.get(OutcomeRecord, (decision.id, context["opening_sample_id"]))
    rows = list(db.scalars(select(OutcomeRecord).where(OutcomeRecord.run_id == decision.id)))
    if opening is None or not opening.reopen or opening.sample_id not in unresolved_reopening_ids(rows):
        raise ValueError("The linked DecisionOutcome reopening is no longer unresolved")
    event_ref = next(
        (event for event in verified_agent_run_events(db, agent_run)
         if event.get("event_type") == "decision_outcome_replan"),
        None,
    )
    opening_snapshot = snapshot(opening)
    opening_sha256 = _canonical_digest(opening_snapshot)
    decision_sha256 = _canonical_digest({"evidence": decision.evidence, "review": decision.signed_review})
    origin = opening.payload.get("origin_observation")
    if not isinstance(origin, dict) or len(origin.get("sha256", "")) != 64:
        raise ValueError("The reopening has no valid pinned origin")
    resolved_origin = _resolve_origin(
        db,
        decision,
        OutcomeOrigin.model_validate({"kind": origin.get("kind"), "id": origin.get("id")}),
        agent_run.tenant_id,
    )
    if resolved_origin != origin:
        raise ValueError("The pinned origin changed since the reopening was recorded")
    if (
        event_ref is None
        or event_ref.get("decision_run_id") != decision.id
        or event_ref.get("opening_sample_id") != opening.sample_id
        or event_ref.get("opening_sha256") != opening_sha256
        or event_ref.get("decision_snapshot_sha256") != decision_sha256
        or event_ref.get("origin_observation") != origin
    ):
        raise ValueError("Reopening evidence changed after the replan was queued")
    return {
        "decision_run_id": decision.id,
        "decision_snapshot_sha256": decision_sha256,
        "opening_sample_id": opening.sample_id,
        "opening_sha256": opening_sha256,
        "origin_observation": origin,
        "additional_evidence_required": opening.payload.get("additional_evidence_required"),
    }


def _verified_local_kpi_followup_input(db, value: dict, tenant_id: str) -> dict:
    """Recheck the accepted proposal and all source digests for this tenant."""
    from ..db.models import PlatformContractRecord
    from ..routers.local_kpis import (
        LocalKpiRuleRecord, _verified_followup_outcome,
        _verified_local_kpi_replan_decision,
    )

    base_fields = frozenset({
        "tenant_id", "proposal_ref", "proposal_sha256", "proposal_review_ref", "proposal_review_sha256",
    })
    replan_fields = frozenset({"replan_decision_ref", "replan_decision_sha256"})
    value_fields = frozenset(value) if isinstance(value, dict) else frozenset()
    if value_fields not in {base_fields, base_fields | replan_fields} or value.get("tenant_id") != tenant_id:
        raise ValueError("Local KPI follow-up input is missing or belongs to another tenant")
    proposal = db.get(PlatformContractRecord, value["proposal_ref"])
    review = db.get(PlatformContractRecord, value["proposal_review_ref"])
    if (
        proposal is None or proposal.tenant_id != tenant_id
        or proposal.contract_type != "AgentLocalKpiFollowupProposal"
        or _canonical_digest(proposal.contract_json) != proposal.sha256
        or proposal.sha256 != value["proposal_sha256"]
        or review is None or review.tenant_id != tenant_id
        or review.contract_type != "AgentLocalKpiFollowupReview"
        or _canonical_digest(review.contract_json) != review.sha256
        or review.sha256 != value["proposal_review_sha256"]
        or review.contract_json.get("proposal_ref") != proposal.id
        or review.contract_json.get("proposal_sha256") != proposal.sha256
        or review.contract_json.get("decision") != "accept_for_internal_followup"
    ):
        raise ValueError("The local KPI follow-up proposal or its accepted review changed")
    _validate_platform_contract(proposal.contract_json)
    _validate_platform_contract(review.contract_json)
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    if outcome.evaluated_by is None:
        raise ValueError("The local KPI outcome evaluator identity is unknown; a new independent follow-up cannot be authorized")
    rule = db.get(LocalKpiRuleRecord, outcome.payload["rule_ref"])
    if rule is None or rule.tenant_id != tenant_id:
        raise ValueError("The local KPI follow-up rule is missing from this tenant")
    if (
        review.contract_json.get("outcome_ref") != outcome.id
        or review.contract_json.get("outcome_sha256") != outcome.outcome_sha256
    ):
        raise ValueError("The accepted follow-up review no longer matches its KPI breach")
    result = {
        "tenant_id": tenant_id,
        "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "proposal_review_ref": review.id, "proposal_review_sha256": review.sha256,
        "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
        "rule_ref": outcome.payload["rule_ref"], "rule_sha256": outcome.payload["rule_sha256"],
        "benchmark_ref": outcome.payload["benchmark_ref"], "benchmark_sha256": outcome.payload["benchmark_sha256"],
        "proposal_author": proposal.contract_json["authored_by"],
        "proposal_reviewer": review.contract_json["reviewer_id"],
        "outcome_evaluator": outcome.evaluated_by,
        "rule_author": rule.authored_by,
    }
    if replan_fields <= value_fields:
        decision_record = db.get(PlatformContractRecord, value["replan_decision_ref"])
        if (
            decision_record is None or decision_record.tenant_id != tenant_id
            or decision_record.sha256 != value["replan_decision_sha256"]
        ):
            raise ValueError("The independent replan decision is missing or changed")
        if (decision_record.authenticated_actor_id is None
                or decision_record.authenticated_actor_id != decision_record.contract_json.get("reviewer_id")):
            raise ValueError("The independent replan decision actor is missing or inconsistent")
        decision = _verified_local_kpi_replan_decision(db, decision_record, tenant_id)
        if (
            decision.get("decision") != "accept_replan" or not decision.get("replan_allowed")
            or decision.get("proposal_ref") != proposal.id
            or decision.get("proposal_sha256") != proposal.sha256
        ):
            raise ValueError("The reopening has no accepted independent replan decision")
        result.update({
            "replan_decision_ref": decision_record.id,
            "replan_decision_sha256": decision_record.sha256,
            "reopening_ref": decision["reopening_ref"],
            "reopening_sha256": decision["reopening_sha256"],
            "replan_reviewer": decision["reviewer_id"],
            "replan_comparison": decision["comparison"],
        })
    return result


def _current_local_kpi_followup_context(db, prior: dict) -> dict:
    run = db.get(DepartmentRun, prior.get("_agent_run_id"))
    if run is None or run.blueprint_id != "local-kpi-followup":
        raise ValueError("AgentOS local KPI follow-up run is missing")
    context = _verified_local_kpi_followup_input(db, prior.get("_platform_input"), run.tenant_id)
    event_ref = next((item for item in verified_agent_run_events(db, run) if item.get("event_type") == "agent_local_kpi_followup"), None)
    required_keys = [
        "proposal_ref", "proposal_sha256", "proposal_review_ref", "proposal_review_sha256",
        "outcome_ref", "outcome_sha256", "rule_ref", "rule_sha256", "benchmark_ref", "benchmark_sha256",
    ]
    if "replan_decision_ref" in context:
        required_keys.extend(["replan_decision_ref", "replan_decision_sha256", "reopening_ref", "reopening_sha256"])
    if event_ref is None or any(event_ref.get(key) != context[key] for key in required_keys):
        raise ValueError("Pinned local KPI follow-up inputs changed after the DAG was queued")
    return context


def _record_plan_review_contracts(db, run, run_nodes):
    """Append shared contracts once imported MissionSpec and PlanBundle are valid."""
    run_events = verified_agent_run_events(db, run)
    if any(e.get("event_type") == "platform_contracts_recorded" for e in run_events):
        return
    imported = next((n.output_json for n in run_nodes if n.role == "import_plan" and n.status == "passed"), None)
    if not isinstance(imported, dict):
        return
    mission, plan = imported["mission_spec"], imported["plan_bundle"]
    created = run.created_at
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    created_at = created.isoformat()
    execution_id = f"agentos:execution-plan:{run.id}"
    run_id = f"agentos:experiment:{run.id}"
    decision_id = f"agentos:decision:{run.id}"
    budget_event = next((e for e in run_events if e.get("event_type") == "budget_configured"), {})
    configured = budget_event.get("budget", {})
    producer = {
        "system": "agentos", "version": "1.0.0",
        "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
        "revision": _producer_revision(),
    }
    execution_plan = {
        "contract_type": "ExecutionPlan", "contract_version": "1.0.0", "id": execution_id, "created_at": created_at,
        "producer": producer,
        "mission_ref": mission["id"], "mission_sha256": _canonical_digest(mission),
        "plan_ref": plan["id"], "plan_sha256": _canonical_digest(plan),
        "workflow_id": "roofline-plan-review", "workflow_revision": "1.0.0",
        "scope": "contract_verification_only",
        "budgets": [
            {"resource": "input_size", "unit": "bytes", "value": configured.get("max_input_bytes", 1024 * 1024), "scope": "per_run", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "launch"},
            {"resource": "verifier_steps", "unit": "steps", "value": configured.get("max_verifier_steps", len(PLANS["roofline-plan-review"])), "scope": "per_run", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "advance"},
            {"resource": "wall_time", "unit": "seconds", "value": configured.get("max_wall_time_seconds_per_advance", 10), "scope": "per_advance", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "advance"},
            {"resource": "wall_time", "unit": "seconds", "value": configured.get("max_run_wall_time_seconds", 120), "scope": "cumulative_active_per_run", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "before_step_and_provider_attempt"},
            {"resource": "provider_calls", "unit": "calls", "value": configured.get("provider_calls", 0), "scope": "per_run", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "launch"},
            {"resource": "external_writes", "unit": "writes", "value": configured.get("external_writes", 0), "scope": "per_run", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "launch"},
        ],
        "stop_conditions": ["Any verifier fails or escalates.", "Any configured hard ceiling is exhausted.", "A human decision is required before any execution or Atlas promotion."],
        "provider_policy": "no_provider", "approval_required": True, "execution_authorized": False,
    }
    failures = [n for n in run_nodes if n.status == "escalated" and "budget" not in (n.gate_log or "").lower()]
    incomplete = any(n.status in {"escalated", "skipped"} for n in run_nodes)
    terminal_status = "failed" if failures else ("escalated" if incomplete else "passed")
    summary = next((n.output_json for n in reversed(run_nodes) if n.role == "record_plan_verification" and n.status == "passed"), None)
    verifier_records = []
    for node in run_nodes:
        status = "passed" if node.status == "passed" else "failed" if node.status == "escalated" else "skipped" if node.status == "skipped" else "needs_human" if node.status == "verifying" else "skipped"
        verifier_records.append({"name": node.role, "status": status, "result_ref": node.id})
    artifact_value = summary or {"run_id": run.id, "status": run.status, "verifiers": verifier_records}
    artifacts = [{"artifact_id": f"agentos:verification-summary:{run.id}", "sha256": _canonical_digest(artifact_value), "media_type": "application/json"}]
    unavailable = lambda metric, unit: {"metric": metric, "unit": unit, "availability": "unavailable", "value": None, "unavailable_reason": "No matching target measurement was supplied to AgentOS.", "evidence_class": "unavailable"}
    source_task_evaluation = imported.get("task_evaluation_run")
    source_task_validation = imported.get("task_evaluation_validation")
    observations = [unavailable("task_quality", "score")]
    source_artifacts = []
    if isinstance(source_task_evaluation, dict) and isinstance(source_task_validation, dict):
        source_quality = dict(source_task_validation["task_quality"])
        observations[0] = source_quality
        source_run_artifact = source_task_evaluation["artifacts"][0]
        source_artifacts.append(dict(source_run_artifact))
        source_latency = next((item for item in source_task_evaluation.get("observations", []) if item.get("metric") == "evaluator_client_round_trip_p95"), None)
        observations.append(dict(source_latency) if isinstance(source_latency, dict) else unavailable("evaluator_client_round_trip_p95", "ms"))
    else:
        observations.append(unavailable("evaluator_client_round_trip_p95", "ms"))
    observations.extend([unavailable("ttft", "ms"), unavailable("tpot", "ms"), unavailable("goodput", "requests/s"), unavailable("target_hardware_telemetry", "record")])
    summary_text = "Plan contract verification only; linked RooflineOS task-evaluation evidence is preserved with its original evidence class." if source_task_validation else "No target execution or task evaluation was attached; only plan contract verification ran."
    source_summary = ({
        "experiment_run_ref": source_task_validation["experiment_run_ref"],
        "experiment_run_sha256": source_task_validation["experiment_run_sha256"],
        "report_sha256": source_task_validation["report_sha256"],
        "report_signature_verified": source_task_validation["report_signature_verified"],
        "report_signing_key_id": source_task_validation["report_signing_key_id"],
        "report_origin": source_task_validation["report_origin"],
        "task_evaluation_ref": source_task_validation["task_evaluation_ref"],
        "suite_sha256": source_task_validation["suite_sha256"],
        "evaluator_revision": source_task_validation["evaluator_revision"],
        "latency_summary": source_task_validation["latency_summary"],
        "target_attestation": source_task_validation["target_attestation"],
        "target_endpoint_attested": source_task_validation["target_attestation"].get("verified") is True,
        "model_manifest_attested": source_task_validation["target_attestation"].get("model_manifest_attestation", {}).get("verified") is True,
        "model_identity_verified": False,
        "hardware_attested": False,
        "target_identity_verified": False,
        "claims_allowed": False,
        "execution_authorized": False,
    } if source_task_validation else None)
    experiment = {
        "contract_type": "ExperimentRun", "contract_version": "1.0.0", "id": run_id, "created_at": created_at,
        "producer": producer,
        "mission_ref": mission["id"], "plan_ref": plan["id"], "status": terminal_status,
        "environment": {"mode": "sandbox", "host": None},
        "budgets": {"wall_time_seconds": max(0.001, time.monotonic() - getattr(run, "_platform_started_monotonic", time.monotonic())), "tokens": 0, "tool_calls": 0, "cost_usd": 0},
        "verifiers": verifier_records, "artifacts": [*artifacts, *source_artifacts],
        "observations": observations,
        "attempt": 1,
        "extensions": {"agentos": {"execution_scope": "contract_verification_only", "execution_plan_ref": execution_id, "execution_plan_sha256": _canonical_digest(execution_plan), "provider_calls": 0, "external_writes": 0, "summary": summary_text, **({
            "source_task_evaluation": source_summary,
            "declared_task_report_origin": source_summary["report_origin"],
            "task_report_origin_verified": source_summary["report_signature_verified"],
            "target_endpoint_attested": source_summary["target_endpoint_attested"],
            "model_manifest_attested": source_summary["model_manifest_attested"],
            "model_identity_verified": False,
            "hardware_attested": False,
            "target_identity_verified": False,
            "client_latency_summary": ({
                **(source_summary.get("latency_summary") or {}),
                "source_evidence_class": (source_summary.get("latency_summary") or {}).get("evidence_class", "unavailable"),
                "evidence_class": (source_summary.get("latency_summary") or {}).get("evidence_class", "unavailable"),
            }),
        } if source_summary else {})}},
    }
    failed = terminal_status == "failed"
    receipt = {
        "contract_type": "DecisionReceipt", "contract_version": "1.0.0", "id": decision_id, "created_at": created_at,
        "producer": producer, "mission_ref": mission["id"], "plan_ref": plan["id"], "run_refs": [run_id],
        "decision": "hold", "rationale": "Plan contract verifiers failed; human review is required." if failed else "Plan contract review is incomplete or passed; hold pending human review and supported target SLO, identity, and hardware evidence.",
        "gate_status": "failed" if failed else "incomplete", "approvals": [], "claims_allowed": False,
        "extensions": {"agentos": {"execution_plan_ref": execution_id, "execution_plan_sha256": _canonical_digest(execution_plan), "execution_authorized": False, "atlas_promotion_authorized": False, **({"source_task_evaluation": source_summary} if source_summary else {})}},
    }
    _validate_platform_contract(execution_plan)
    _validate_platform_contract(experiment)
    _validate_platform_contract(receipt)
    for contract in (execution_plan, experiment, receipt):
        db.add(PlatformContractRecord(
            id=contract["id"], run_id=run.id, tenant_id=run.tenant_id, contract_type=contract["contract_type"],
            sha256=_canonical_digest(contract), contract_json=contract,
        ))
    run.events = [*(run.events or []), {
        "event_type": "platform_contracts_recorded",
        "contract_refs": [execution_id, run_id, decision_id],
        "contract_sha256": {execution_id: _canonical_digest(execution_plan), run_id: _canonical_digest(experiment), decision_id: _canonical_digest(receipt)},
    }]
    db.commit()


def _record_local_kpi_followup_work_plan(db, run, prior: dict) -> None:
    work_plan = prior.get("local_kpi_followup_work_plan")
    expected_sha = prior.get("local_kpi_followup_work_plan_sha256")
    if not isinstance(work_plan, dict) or expected_sha != _canonical_digest(work_plan):
        raise ValueError("Verified local KPI work plan is missing or has changed")
    _validate_platform_contract(work_plan)
    existing = db.get(PlatformContractRecord, work_plan["id"])
    if existing is not None:
        if (
            existing.tenant_id != run.tenant_id or existing.run_id != run.id
            or existing.contract_type != work_plan["contract_type"] or existing.sha256 != expected_sha
            or existing.contract_json != work_plan
        ):
            raise ValueError("A conflicting local KPI follow-up work plan already exists")
        return
    db.add(PlatformContractRecord(
        id=work_plan["id"], run_id=run.id, tenant_id=run.tenant_id,
        contract_type=work_plan["contract_type"], sha256=expected_sha, contract_json=work_plan,
    ))
    run.events = [*(run.events or []), {
        "event_type": "agent_local_kpi_followup_work_plan_recorded",
        "proposal_ref": work_plan["proposal_ref"], "proposal_sha256": work_plan["proposal_sha256"],
        "outcome_ref": work_plan["outcome_ref"], "outcome_sha256": work_plan["outcome_sha256"],
        "work_plan_ref": work_plan["id"], "work_plan_sha256": expected_sha,
        "measurement_authorized": False, "execution_authorized": False,
    }]


def nodes(db, id, tenant_id: str | None = None):
    filters = [WorkNodeRecord.run_id == id]
    if tenant_id is not None:
        filters.append(WorkNodeRecord.tenant_id == tenant_id)
    return list(
        db.scalars(
            select(WorkNodeRecord)
            .where(*filters)
            .order_by(WorkNodeRecord.step_order)
        )
    )


def event(db, r, n, status, log, **extra):
    n.status = status
    n.gate_log += log + "\n"
    entry = dict(
        node_id=n.id,
        status=status,
        retries=n.retries,
        gate_log=log,
        tokens_used=r.total_tokens_used,
    )
    if extra:
        entry.update(extra)
    r.events = [*r.events, entry]
    db.commit()


def produce(
    db, role, prior, *, max_provider_calls=None, provider_timeout_seconds=10,
    before_provider_call=None, after_provider_call=None, cancel_check=None,
):
    if role == "pin_local_kpi_followup":
        return {**prior, "local_kpi_followup_context": _current_local_kpi_followup_context(db, prior)}
    if role == "draft_local_kpi_followup_work_plan":
        context = _current_local_kpi_followup_context(db, prior)
        agent_run = db.get(DepartmentRun, prior.get("_agent_run_id"))
        if agent_run is None:
            raise ValueError("AgentOS local KPI follow-up run disappeared before work plan drafting")
        work_plan = {
            "contract_type": "AgentLocalKpiFollowupWorkPlan", "contract_version": "1.9.0",
            "id": f"agentos:local-kpi-followup-work-plan:{agent_run.id}",
            "created_at": agent_run.created_at.isoformat(),
            "producer": {
                "system": "agentos", "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
                "revision": _producer_revision(),
            },
            "tenant_id": context["tenant_id"], "run_id": agent_run.id,
            "proposal_ref": context["proposal_ref"], "proposal_sha256": context["proposal_sha256"],
            "proposal_review_ref": context["proposal_review_ref"], "proposal_review_sha256": context["proposal_review_sha256"],
            "outcome_ref": context["outcome_ref"], "outcome_sha256": context["outcome_sha256"],
            "rule_ref": context["rule_ref"], "rule_sha256": context["rule_sha256"],
            "benchmark_ref": context["benchmark_ref"], "benchmark_sha256": context["benchmark_sha256"],
            "work_items": [
                "repeat_five_sample_local_planner_benchmark",
                "compare_median_and_sample_spread_to_pinned_breach",
                "return_threshold_or_workflow_changes_for_operator_review",
            ],
            "budget": {"sample_count": 5, "max_wall_time_seconds": 2, "provider_calls": 0, "external_writes": 0},
            "state": "awaiting_human_work_plan_review", "human_review_required": True,
            "measurement_authorized": False, "execution_authorized": False,
            "deployment_authorized": False, "claims_allowed": False,
        }
        if "replan_decision_ref" in context:
            work_plan.update({
                "reopening_ref": context["reopening_ref"],
                "reopening_sha256": context["reopening_sha256"],
                "replan_decision_ref": context["replan_decision_ref"],
                "replan_decision_sha256": context["replan_decision_sha256"],
            })
        _validate_platform_contract(work_plan)
        return {**prior, "local_kpi_followup_work_plan": work_plan,
                "local_kpi_followup_work_plan_sha256": _canonical_digest(work_plan)}
    if role == "verify_local_kpi_followup_work_plan":
        context = _current_local_kpi_followup_context(db, prior)
        work_plan = prior.get("local_kpi_followup_work_plan")
        if not isinstance(work_plan, dict):
            raise ValueError("No AgentOS local KPI follow-up work plan is available for verification")
        _validate_platform_contract(work_plan)
        if (
            prior.get("local_kpi_followup_work_plan_sha256") != _canonical_digest(work_plan)
            or any(work_plan.get(key) != context.get(key) for key in (
                "proposal_ref", "proposal_sha256", "proposal_review_ref", "proposal_review_sha256",
                "outcome_ref", "outcome_sha256", "rule_ref", "rule_sha256", "benchmark_ref", "benchmark_sha256",
                "reopening_ref", "reopening_sha256", "replan_decision_ref", "replan_decision_sha256",
            ))
            or work_plan.get("tenant_id") != context["tenant_id"]
            or work_plan.get("run_id") != prior.get("_agent_run_id")
        ):
            raise ValueError("Work plan does not preserve the current tenant-bound KPI follow-up proposal")
        return {**prior, "local_kpi_followup_verification": {
            "status": "passed", "proposal_sha256": context["proposal_sha256"],
            "outcome_sha256": context["outcome_sha256"],
            "work_plan_sha256": prior["local_kpi_followup_work_plan_sha256"],
            "method": "recheck_tenant_and_all_source_digests_before_human_gate",
            "measurement_authorized": False, "execution_authorized": False, "claims_allowed": False,
        }}
    if role == "pin_reopening":
        context = _current_replan_context(db, prior)
        required = context.get("additional_evidence_required")
        if not isinstance(required, str) or not required.strip():
            raise ValueError("The reopening does not state the additional evidence required")
        return {**prior, "replan_context": context}
    if role == "draft_replan":
        context = prior.get("replan_context")
        if not isinstance(context, dict):
            raise ValueError("A verified reopening is required before drafting a replan")
        agent_run = db.get(DepartmentRun, prior.get("_agent_run_id"))
        if agent_run is None:
            raise ValueError("AgentOS run disappeared before the replan draft")
        proposal = {
            "contract_type": "AgentReplanProposal",
            "contract_version": "1.0.0",
            "id": f"agentos:replan-proposal:{agent_run.id}",
            "created_at": agent_run.created_at.isoformat(),
            "producer": {
                "system": "agentos",
                "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
                "revision": _producer_revision(),
            },
            "source_decision_run_id": context["decision_run_id"],
            "source_decision_sha256": context["decision_snapshot_sha256"],
            "opening_sample_id": context["opening_sample_id"],
            "origin_observation": context["origin_observation"],
            "additional_evidence_required": context["additional_evidence_required"],
            "next_steps": [
                "pin_independent_source",
                "run_bounded_local_verifiers",
                "return_to_human_meaning_review",
            ],
            "state": "awaiting_additional_evidence",
            "provider_calls": 0,
            "external_writes": 0,
            "claims_allowed": False,
            "execution_authorized": False,
            "human_review_required": True,
        }
        _validate_platform_contract(proposal)
        return {
            **prior,
            "replan_proposal": proposal,
            "replan_proposal_sha256": _canonical_digest(proposal),
        }
    if role == "verify_replan":
        context = _current_replan_context(db, prior)
        proposal = prior.get("replan_proposal")
        if not isinstance(proposal, dict):
            raise ValueError("No replan proposal is available for verification")
        _validate_platform_contract(proposal)
        if (
            proposal.get("source_decision_run_id") != context["decision_run_id"]
            or proposal.get("source_decision_sha256") != context["decision_snapshot_sha256"]
            or proposal.get("opening_sample_id") != context["opening_sample_id"]
            or proposal.get("origin_observation") != context["origin_observation"]
            or proposal.get("additional_evidence_required") != context["additional_evidence_required"]
            or prior.get("replan_proposal_sha256") != _canonical_digest(proposal)
        ):
            raise ValueError("Replan proposal does not preserve the current pinned reopening")
        return {
            **prior,
            "replan_verification": {
                "status": "passed",
                "method": "tenant_and_hash_recheck_before_human_gate",
                "proposal_sha256": prior["replan_proposal_sha256"],
                "claims_allowed": False,
                "execution_authorized": False,
            },
        }
    if role == "import_plan":
        payload = prior.get("_platform_input")
        required_payload = {"mission_spec", "evidence_bundles", "plan_bundle"}
        if (not isinstance(payload, dict) or not required_payload.issubset(payload)
                or set(payload).difference(required_payload | {"task_evaluation_run"})):
            raise ValueError("Expected MissionSpec, EvidenceBundle list, and PlanBundle inputs")
        mission = payload["mission_spec"]
        evidence_bundles = payload["evidence_bundles"]
        plan = payload["plan_bundle"]
        if not isinstance(evidence_bundles, list) or not evidence_bundles:
            raise ValueError("At least one EvidenceBundle is required")
        for contract in [mission, *evidence_bundles, plan]:
            if not isinstance(contract, dict):
                raise ValueError("Every cross-repository input must be a contract object")
            _validate_platform_contract(contract)
        if mission["contract_type"] != "MissionSpec" or plan["contract_type"] != "PlanBundle":
            raise ValueError("Expected MissionSpec and PlanBundle contract types")
        if plan["producer"]["system"] not in {"rooflineos", "fabric"}:
            raise ValueError("PlanBundle producer is not an allowed FabricOS/RooflineOS system")
        bundles = {bundle["id"]: bundle for bundle in evidence_bundles}
        if len(bundles) != len(evidence_bundles) or set(mission["evidence_bundle_refs"]) != set(bundles):
            raise ValueError("EvidenceBundle IDs must uniquely and exactly match MissionSpec references")
        imported = {
            "mission_spec": mission,
            "evidence_bundles": evidence_bundles,
            "plan_bundle": plan,
            "mission_sha256": _canonical_digest(mission),
            "evidence_bundle_sha256": {key: _canonical_digest(bundles[key]) for key in sorted(bundles)},
            "plan_sha256": _canonical_digest(plan),
        }
        source_run = payload.get("task_evaluation_run")
        if source_run is not None:
            if not isinstance(source_run, dict):
                raise ValueError("RooflineOS task evaluation must be an ExperimentRun contract")
            _validate_platform_contract(source_run)
            agent_run = db.get(DepartmentRun, prior.get("_agent_run_id"))
            if agent_run is None:
                raise ValueError("AgentOS run context is missing for task-evaluation verification")
            try:
                source_validation = verify_rooflineos_task_evaluation(
                    source_run, mission=mission, plan=plan, tenant_id=agent_run.tenant_id,
                )
            except RooflineTaskEvaluationError as exc:
                raise ValueError(str(exc)) from exc
            imported["task_evaluation_run"] = source_run
            imported["task_evaluation_validation"] = source_validation
        return imported
    if role == "verify_plan_provenance":
        plan = prior.get("plan_bundle", {})
        extension = (plan.get("extensions") or {}).get("rooflineos", {})
        if plan.get("mission_ref") != prior.get("mission_spec", {}).get("id"):
            raise ValueError("PlanBundle mission_ref does not match the supplied MissionSpec")
        if plan.get("mission_sha256") != prior.get("mission_sha256"):
            raise ValueError("PlanBundle MissionSpec digest does not match the supplied MissionSpec")
        if extension.get("evidence_bundle_sha256") != prior.get("evidence_bundle_sha256"):
            raise ValueError("PlanBundle evidence digests do not match the supplied EvidenceBundles")
        return {**prior, "provenance_verifier": {"status": "passed", "method": "independent_canonical_sha256_recomputation"}}
    if role == "verify_plan_bounds":
        mission = prior.get("mission_spec", {})
        plan = prior.get("plan_bundle", {})
        candidates = plan.get("candidates", [])
        profile = mission.get("workload", {}).get("profile", {})
        if not 2 <= len(candidates) <= 10:
            raise ValueError("PlanBundle must carry between 2 and 10 candidate plans")
        if profile.get("num_devices", 1) > 512:
            raise ValueError("MissionSpec exceeds the supported device-count bound of 512")
        feasible = [
            candidate for candidate in candidates
            if any(component.get("simulated_feasible") is True for component in candidate.get("components", []))
        ]
        if len(feasible) < 2:
            raise ValueError("At least two candidates must pass the declared simulated resource-fit gate")
        for candidate in candidates:
            for metric in candidate.get("metrics", []):
                if metric.get("evidence_class") not in {"analytical", "simulated"}:
                    raise ValueError("Plan verifier only accepts analytical or simulated candidate metrics")
        return {**prior, "bounds_verifier": {"status": "passed", "candidate_count": len(candidates), "simulated_feasible_count": len(feasible)}}
    if role == "verify_plan_policy":
        mission = prior.get("mission_spec", {})
        plan = prior.get("plan_bundle", {})
        extension = (plan.get("extensions") or {}).get("rooflineos", {})
        if mission.get("risk_class", "analysis") not in {"analysis", "sandbox_experiment"}:
            raise ValueError("AgentOS review path only accepts analysis or sandbox plans")
        if plan.get("selected_candidate_id") is not None or plan.get("approval_required") is not True:
            raise ValueError("PlanBundle must remain unselected and require approval")
        if extension.get("telemetry_mode") != "simulated_physics_kernel" or extension.get("claims_allowed") is not False:
            raise ValueError("Simulated plans must remain explicitly simulated with claims_allowed=false")
        if any(candidate.get("deployment_ref") is not None for candidate in plan.get("candidates", [])):
            raise ValueError("This AgentOS workflow does not accept a deployable execution reference")
        if mission.get("risk_class") == "sandbox_experiment" and not any(
            claim.get("claims_allowed") is True
            for bundle in prior.get("evidence_bundles", []) for claim in bundle.get("claims", [])
        ):
            raise ValueError("Sandbox plan review requires at least one reviewed evidence claim")
        return {**prior, "policy_verifier": {"status": "passed", "execution_authorized": False, "claims_allowed": False}}
    if role == "record_plan_verification":
        return {
            "mission_ref": prior["mission_spec"]["id"],
            "plan_ref": prior["plan_bundle"]["id"],
            "mission_sha256": prior["mission_sha256"],
            "plan_sha256": prior["plan_sha256"],
            "evidence_bundle_sha256": prior["evidence_bundle_sha256"],
            "candidate_count": prior["bounds_verifier"]["candidate_count"],
            "simulated_feasible_count": prior["bounds_verifier"]["simulated_feasible_count"],
            "verifier_results": {
                "provenance": prior["provenance_verifier"],
                "bounds": prior["bounds_verifier"],
                "policy": prior["policy_verifier"],
            },
            "plan_review_state": "verifiers_passed_pending_human_decision",
            "claims_allowed": False,
            "execution_authorized": False,
            "telemetry_mode": "contract_validation_only",
        }
    if role == "ingest":
        if prior.get("_live_source_text") is not None:
            source_text = str(prior["_live_source_text"])
            lines = [ln.strip() for ln in source_text.splitlines() if ln.strip()]
            if not lines:
                raise ValueError("Empty live source_text")
            packet_lines = {f"S{i + 1}": line for i, line in enumerate(lines)}
            source_sha256 = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
            return {
                "live_source": True,
                "source_text": source_text,
                "source_sha256": source_sha256,
                "packet_lines": packet_lines,
                "router_mode": prior.get("_router_mode", "local_replay"),
            }
        lab_keys = {
            (lab.repo_id, lab.topic)
            for lab in db.scalars(select(LabDefinition))
        }
        def _valid_theme(t):
            mml = t.mml_json or {}
            ev = mml.get("evidence") or {}
            wl = mml.get("why_ladder") or {}
            if not (ev.get("source_sha256") and ev.get("source") and t.deep_survey_md and wl.get("disproof_test")):
                return False
            if (t.repo_id, t.slug) not in lab_keys and (t.repo_id, t.title) not in lab_keys:
                return False
            root = (ROOT / t.repo_id).resolve()
            path = (root / ev["source"]).resolve()
            if not path.is_file() or not path.is_relative_to(root):
                return False
            data = path.read_bytes()
            return ev["source_sha256"] in {
                hashlib.sha256(b).hexdigest()
                for b in (data, data.replace(b"\r\n", b"\n"))
            }

        t = next(
            (
                t
                for t in db.scalars(select(ThemeRecord).order_by(ThemeRecord.id))
                if _valid_theme(t)
            ),
            None,
        )
        if not t:
            raise ValueError("No evidence-pinned MML source available")
        return {"theme_id": t.id}
    if role in ("extract", "why_ladder", "lab_check"):
        if prior.get("live_source"):
            if role == "extract":
                router = ModelRouter()
                router.timeout_s = provider_timeout_seconds
                res = router.route_extraction(
                    question=EXTRACTION_QUESTION,
                    packet_lines=prior["packet_lines"],
                    mode=prior.get("router_mode", "local_replay"),
                    max_provider_calls=(
                        MAX_PROVIDER_CALLS_PER_EXTRACTION
                        if max_provider_calls is None else max_provider_calls
                    ),
                    before_provider_call=before_provider_call,
                    after_provider_call=after_provider_call,
                    cancel_check=cancel_check,
                )
                ans = res["answer"]
                if ans != "ABSENT" and ans not in prior["packet_lines"]:
                    raise ValueError("Citation outside live source packet")
                cited_span = prior["packet_lines"].get(ans, "ABSENT")
                return {
                    **prior,
                    "sha256": prior["source_sha256"],
                    "extraction": res,
                    "cited_span": cited_span,
                }
            if role == "why_ladder":
                cited = prior.get("cited_span") or ""
                if not cited:
                    raise ValueError("Missing extracted span for why_ladder")
                ladder = {
                    "what_changed": cited,
                    "why_it_helps": "Routes extraction through a deterministic verifier gate before invoking larger models.",
                    "why_that_matters": "Reduces wasted compute while preserving citation grounding.",
                    "fundamental_limit": "information",
                    "simple_picture": "A junior clerk checks the index first and only calls a specialist when the citation lacks keyword support.",
                    "disproof_test": "If escalated 7B citations fail to improve grounded span overlap over unverified 1.5B outputs.",
                }
                return {**prior, "why_ladder": ladder}
            if not prior.get("why_ladder", {}).get("disproof_test"):
                raise ValueError("Missing disproof test in live source why_ladder")
            return {
                **prior,
                "metrics": {
                    "live_source_verified": 1,
                    "estimated_cpu_s": prior["extraction"]["estimated_cpu_s"],
                    "escalated": int(bool(prior["extraction"]["escalated"])),
                },
            }
        t = db.get(ThemeRecord, prior["theme_id"])
        if role == "extract":
            evidence = t.mml_json["evidence"]
            root = (ROOT / t.repo_id).resolve()
            path = (root / evidence["source"]).resolve()
            if not path.is_relative_to(root):
                raise ValueError("Citation outside repository")
            data = path.read_bytes()
            if evidence["source_sha256"] not in {
                hashlib.sha256(b).hexdigest()
                for b in (data, data.replace(b"\r\n", b"\n"))
            }:
                raise ValueError("Citation digest mismatch")
            return {**prior, "sha256": evidence["source_sha256"]}
        if role == "why_ladder":
            ladder = t.mml_json["why_ladder"]
            if not ladder.get("disproof_test"):
                raise ValueError("Missing disproof test")
            return {**prior, "why_ladder": ladder}
        lab = db.scalar(
            select(LabDefinition).where(
                LabDefinition.repo_id == t.repo_id,
                LabDefinition.topic.in_([t.slug, t.title]),
            )
        )
        if not lab:
            raise ValueError("No matching verified lab")
        return {**prior, "metrics": execute(Path(lab.file_path))["metrics"]}
    if role == "publish":
        return {**prior, "review_status": "accepted"}
    if role == "fetch_kpi":
        s = db.scalar(select(WatchlistSignal).order_by(WatchlistSignal.id))
        if not s:
            raise ValueError("No watchlist source available")
        return record(s)
    if role in ("red_team", "threshold_check"):
        if not all(
            prior.get(k)
            for k in (
                "bear_disproof_2027",
                "bull_confirmation_2027",
                "baseline_dec_2026",
            )
        ):
            raise ValueError("Incomplete disproof thresholds")
        return {**prior, "reviewed": True}
    if role == "kelly_survival":
        return {**prior, "survival_pct": _survival_rate(1.0, 0.65)}
    if role == "spec":
        return {
            "contract": "Clamp probabilities to [0, 1]",
            "examples": [[-1, 0], [0.4, 0.4], [2, 1]],
        }
    if role == "implement":
        return {**prior, "source": "def clamp(p):\n    return max(0, min(1, p))\n"}
    if role == "pytest":
        with tempfile.TemporaryDirectory() as tmp:
            test = Path(tmp) / "test_contract.py"
            test.write_text(
                prior["source"]
                + "\ndef test_contract():\n    for x,y in "
                + repr(prior["examples"])
                + ":\n        assert clamp(x) == y\n"
            )
            pytest_spec = importlib.util.find_spec("pytest")
            if pytest_spec is None or pytest_spec.origin is None:
                raise ValueError("pytest is required for the isolated verifier")
            pytest_site_packages = str(Path(pytest_spec.origin).parents[1])
            runner = (
                "import sys; "
                f"sys.path.insert(0, {pytest_site_packages!r}); "
                "import pytest; "
                f"raise SystemExit(pytest.main(['-q', {str(test)!r}]))"
            )
            proc = subprocess.run(
                [sys.executable, "-I", "-c", runner],
                cwd=tmp,
                capture_output=True,
                timeout=120,
            )
            if proc.returncode:
                output = proc.stdout.decode(errors="replace") + proc.stderr.decode(errors="replace")
                raise ValueError(output[-1200:])
        return {**prior, "pytest": "passed"}
    tree = ast.parse(prior["source"])
    if any(
        isinstance(n, (ast.Import, ast.ImportFrom, ast.Attribute))
        for n in ast.walk(tree)
    ):
        raise ValueError("Source exceeds permitted arithmetic subset")
    return {**prior, "lint": "passed"}


def _emit_flywheel_alert(db, r, n, reason):
    sample_id = str(uuid5(NAMESPACE_URL, f"flywheel:{r.id}:{n.id}:{n.retries}"))
    origin_observation = {
        "kind": "agent_verifier_event",
        "id": f"agent-run:{r.id}:node:{n.id}:attempt:{n.retries}",
        "agent_run_id": r.id,
        "node_id": n.id,
        "attempt": n.retries,
    }
    link = next(
        (e for e in verified_agent_run_events(db, r) if e.get("event_type") == "decision_run_link"),
        None,
    )
    decision_run_id = link.get("decision_run_id") if link else None
    decision_run = db.get(DecisionRun, decision_run_id) if decision_run_id else None
    if decision_run is None or decision_run.tenant_id != r.tenant_id or not decision_run.signed_review:
        decision_run_id = None
    alert = {
        "event_type": "flywheel_alert",
        "node_id": n.id,
        "role": n.role,
        "gate_type": n.gate_type,
        "status": "halted",
        "reason": reason,
        "decision_run_id": decision_run_id,
        "origin_observation": origin_observation,
        "additional_evidence_required": None,
    }
    if decision_run_id is not None:
        origin_observation = agent_verifier_origin_snapshot(alert, decision_run_id)
        alert["origin_observation"] = origin_observation
    additional_evidence_required = (
        "Provide the revision-pinned input and verifier artifact for this attempt, "
        "then show an independent passing verifier result before closing the reopening."
    )
    observation = {
        "sample_id": sample_id,
        "source": "agent_os_verifier_gate",
        "observer": f"agent_dag:{n.role}",
        "environment": "shadow",
        "audited": 1,
        "unsupported": 1,
        "condition_observed": True,
        "note": f"Halted verifier gate on {n.role} ({n.gate_type}): {reason[:200]}",
        "origin_observation": origin_observation,
        "additional_evidence_required": additional_evidence_required,
    }
    if decision_run is not None and decision_run.signed_review:
        existing = db.get(OutcomeRecord, (decision_run.id, sample_id))
        if existing is None:
            db.add(
                OutcomeRecord(
                    run_id=decision_run.id,
                    sample_id=sample_id,
                    recorded_at=datetime.now(timezone.utc).isoformat(),
                    payload=observation,
                    reopen=True,
                )
            )
    alert["additional_evidence_required"] = additional_evidence_required
    alert["shadow_observation"] = observation
    alert["tokens_used"] = r.total_tokens_used
    alert["tokens_saved"] = r.tokens_saved_by_routing
    r.events = [
        *r.events,
        alert,
    ]
    db.commit()


class AgentRunCancelled(Exception):
    pass


class AgentRunWallTimeExceeded(ProviderCallBudgetExceeded):
    pass


def _apply_cancellation_if_requested(db, run: DepartmentRun) -> bool:
    if run is None:
        return False
    request = db.get(AgentRunCancellationRecord, run.id)
    if request is None:
        return False
    if not any(item.get("event_type") == "run_cancelled" for item in verified_agent_run_events(db, run)):
        run.status = "aborted"
        run.events = [
            *(run.events or []),
            {
                "event_type": "run_cancelled",
                "request_record_id": f"agentos:cancel:{run.id}",
                "requested_at": request.requested_at,
                "cancellation_mode": "cooperative_between_steps_and_interruptible_local_provider_transport",
            },
        ]
        db.commit()
    return True


def advance(
    id, inject=None, source_text=None, router_mode="local_replay", input_contract=None,
    max_verifier_steps=None, run_deadline_at=None,
):
    with Session() as db:
        r = db.get(DepartmentRun, id)
        if _apply_cancellation_if_requested(db, r):
            return
        is_plan_review = r.blueprint_id == "roofline-plan-review"
        is_outcome_replan = r.blueprint_id == "decision-outcome-replan"
        is_local_kpi_followup = r.blueprint_id == "local-kpi-followup"
        if is_plan_review and max_verifier_steps is None:
            budget_event = next((e for e in verified_agent_run_events(db, r) if e.get("event_type") == "budget_configured"), {})
            max_verifier_steps = budget_event.get("budget", {}).get("max_verifier_steps", len(PLANS[r.blueprint_id]))
        prior = {"_platform_input": input_contract} if input_contract is not None else (
            {"_live_source_text": source_text, "_router_mode": router_mode}
            if source_text is not None else {}
        )
        if is_plan_review or is_outcome_replan:
            prior["_agent_run_id"] = id
        if is_local_kpi_followup:
            prior["_agent_run_id"] = id
        advance_started = time.monotonic()
        external_provider_mode = router_mode in {"llamacpp_http", "openai_compat"}
        budget_event = next(
            (event for event in verified_agent_run_events(db, r) if event.get("event_type") == "budget_configured"),
            {},
        )
        provider_budget_contract = None
        provider_budget_sha256 = None
        provider_budget = None
        provider_calls_used = 0
        current_node = None

        def remaining_run_seconds() -> float | None:
            if run_deadline_at is None:
                return None
            return max(0.0, float(run_deadline_at) - time.time())

        def exhaust_wall_time(node, boundary: str) -> None:
            reason = f"Active run wall-time budget exhausted before {boundary}"
            budget_seconds = float(budget_event.get("budget", {}).get("max_run_wall_time_seconds", 120))
            active_time_seconds = (
                max(0.0, budget_seconds - (float(run_deadline_at) - time.time()))
                if run_deadline_at is not None else budget_seconds
            )
            r.status = "halted"
            node.status = "escalated"
            node.gate_log = (node.gate_log or "") + reason + ".\n"
            r.events = [
                *(r.events or []),
                {
                    "event_type": "run_wall_time_budget_exhausted",
                    "node_id": node.id,
                    "budget_seconds": budget_seconds,
                    "active_time_seconds": round(active_time_seconds, 6),
                    "boundary": boundary,
                    "enforcement": "cooperative_before_step_or_provider_attempt",
                },
            ]
            event(db, r, node, "escalated", reason)
            _emit_flywheel_alert(db, r, node, reason)
            db.commit()

        def enforce_wall_time(node, boundary: str) -> float | None:
            remaining = remaining_run_seconds()
            if remaining is not None and remaining <= 0:
                exhaust_wall_time(node, boundary)
                return 0.0
            return remaining
        if external_provider_mode:
            contract_row = db.get(PlatformContractRecord, f"agentos:provider-budget:{id}")
            try:
                if contract_row is None or contract_row.run_id != id or contract_row.contract_type != "AgentProviderBudget":
                    raise ValueError("missing or mismatched persisted AgentProviderBudget contract")
                provider_budget_contract = contract_row.contract_json
                budget_contract_version = provider_budget_contract.get("contract_version", "1.0.0")
                expected_policy_version = (
                    "research-paper-to-mml.external-provider.v2"
                    if budget_contract_version == "1.2.0"
                    else "research-paper-to-mml.external-provider.v1"
                )
                provider_budget_sha256 = _canonical_digest(provider_budget_contract)
                if provider_budget_sha256 != contract_row.sha256:
                    raise ValueError("persisted AgentProviderBudget digest mismatch")
                _validate_platform_contract(provider_budget_contract)
                if (
                    provider_budget_contract.get("run_ref") != id
                    or provider_budget_contract.get("workflow_ref") != r.blueprint_id
                    or provider_budget_contract.get("router_mode") != router_mode
                    or budget_event.get("contract_ref") != contract_row.id
                    or budget_event.get("contract_sha256") != contract_row.sha256
                    or budget_event.get("policy_version") != expected_policy_version
                    or budget_event.get("budget", {}).get("provider_call_budget") != provider_budget_contract.get("provider_calls")
                    or budget_event.get("budget", {}).get("max_provider_calls_per_run") != provider_budget_contract.get("provider_calls", {}).get("value")
                    or (
                        budget_contract_version == "1.2.0"
                        and budget_event.get("budget", {}).get("max_run_wall_time_seconds")
                        != provider_budget_contract.get("run_wall_time", {}).get("value")
                    )
                ):
                    raise ValueError("run configuration does not match persisted AgentProviderBudget contract")
                provider_budget = int(provider_budget_contract["provider_calls"]["value"])
            except Exception as exc:
                r.status = "halted"
                r.events = [
                    *(r.events or []),
                    {"event_type": "provider_budget_contract_invalid", "reason": str(exc)},
                ]
                db.commit()
                return
            provider_calls_used = len(list(db.scalars(
                select(ProviderCallAttemptRecord).where(
                    ProviderCallAttemptRecord.run_id == id,
                    ProviderCallAttemptRecord.tenant_id == r.tenant_id,
                )
            )))

        def record_provider_call_attempt():
            nonlocal provider_calls_used
            if _apply_cancellation_if_requested(db, r):
                raise AgentRunCancelled("Agent run cancellation requested before provider call")
            if enforce_wall_time(current_node, "provider attempt") == 0:
                raise AgentRunWallTimeExceeded(
                    "Agent run active wall-time budget exhausted",
                    provider_calls=provider_calls_used,
                )
            if provider_budget is None or provider_calls_used >= provider_budget:
                raise ProviderCallBudgetExceeded(
                    "per-run provider-call budget exhausted",
                    provider_calls=0,
                )
            provider_calls_used += 1
            attempt_id = str(uuid4())
            db.add(ProviderCallAttemptRecord(
                id=attempt_id,
                run_id=id,
                tenant_id=r.tenant_id,
                budget_contract_sha256=provider_budget_sha256,
                attempt_index=provider_calls_used,
            ))
            r.events = [
                *(r.events or []),
                {
                    "event_type": "provider_call_attempt",
                    "attempt": provider_calls_used,
                    "budget": provider_budget,
                    "budget_mode": (
                        "bounded_explicit_source_with_fabric_operator_policy"
                        if budget_event.get("budget_source") == "fabric_operator_policy"
                        else "bounded_explicit_source_only"
                    ),
                    "attempt_record_id": attempt_id,
                    "budget_contract_sha256": provider_budget_sha256,
                    "budget_source": budget_event.get(
                        "budget_source", provider_budget_contract["provider_calls"]["provenance"]
                    ),
                    "fabric_budget_ref": budget_event.get("fabric_budget_ref"),
                    "fabric_budget_sha256": budget_event.get("fabric_budget_sha256"),
                },
            ]
            try:
                db.commit()
            except Exception:
                db.rollback()
                raise

        def provider_cancellation_requested() -> bool:
            return _apply_cancellation_if_requested(db, r)

        def record_provider_call_result(duration_seconds: float, status: str):
            attempt = db.scalar(select(ProviderCallAttemptRecord).where(
                ProviderCallAttemptRecord.run_id == id,
                ProviderCallAttemptRecord.tenant_id == r.tenant_id,
                ProviderCallAttemptRecord.attempt_index == provider_calls_used,
            ))
            if attempt is None or attempt.budget_contract_sha256 != provider_budget_sha256:
                raise ValueError("provider call result has no matching persisted attempt reservation")
            db.add(ProviderCallResultRecord(
                attempt_id=attempt.id,
                run_id=id,
                tenant_id=r.tenant_id,
                status=status,
                duration_seconds=round(duration_seconds, 6),
                duration_source="client_monotonic_clock",
            ))
            r.events = [
                *(r.events or []),
                {
                    "event_type": "provider_call_completed",
                    "attempt": provider_calls_used,
                    "duration_seconds": round(duration_seconds, 6),
                    "duration_source": "client_monotonic_clock",
                    "status": status,
                    "attempt_record_id": attempt.id,
                    "budget_source": budget_event.get(
                        "budget_source", provider_budget_contract["provider_calls"]["provenance"]
                    ),
                    "fabric_budget_ref": budget_event.get("fabric_budget_ref"),
                    "fabric_budget_sha256": budget_event.get("fabric_budget_sha256"),
                },
            ]
            try:
                db.commit()
            except Exception:
                db.rollback()
                raise

        if is_plan_review:
            r._platform_started_monotonic = advance_started
        verifier_step_nodes = {node.id for node in nodes(db, id, r.tenant_id)}
        verifier_steps_used = sum(
            1 for entry in verified_agent_run_events(db, r)
            if entry.get("status") == "verifying" and entry.get("node_id") in verifier_step_nodes
        )
        for n in nodes(db, id, r.tenant_id):
            current_node = n
            if _apply_cancellation_if_requested(db, r):
                return
            if n.status == "passed":
                prior = n.output_json
                continue
            if enforce_wall_time(n, "DAG step") == 0:
                return
            if is_plan_review and verifier_steps_used >= max_verifier_steps:
                r.status = "halted"
                event(db, r, n, "skipped", "Verifier-step budget exhausted before this node")
                _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
                return
            if is_plan_review and time.monotonic() - advance_started >= 10:
                r.status = "halted"
                event(db, r, n, "escalated", "10-second per-advance wall-time budget exceeded")
                _emit_flywheel_alert(db, r, n, "10-second per-advance wall-time budget exceeded")
                if is_plan_review:
                    _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
                return
            if n.gate_type == "human":
                r.status = "halted"
                n.output_json = prior
                event(db, r, n, "verifying", "Awaiting meaning review")
                return
            while True:
                if enforce_wall_time(n, "DAG step attempt") == 0:
                    return
                if _apply_cancellation_if_requested(db, r):
                    return
                if is_plan_review and verifier_steps_used >= max_verifier_steps:
                    r.status = "halted"
                    event(db, r, n, "escalated", "Verifier-step budget exhausted before retry")
                    _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
                    return
                if is_plan_review:
                    verifier_steps_used += 1
                event(db, r, n, "running", "Started " + n.role)
                try:
                    event(db, r, n, "verifying", "Checking " + n.gate_type)
                    if inject == n.role and n.retries == 0:
                        raise ValueError("Injected gate failure")
                    if external_provider_mode and n.role == "extract" and prior.get("live_source"):
                        remaining_for_call = enforce_wall_time(n, "provider attempt")
                        if remaining_for_call == 0:
                            raise AgentRunWallTimeExceeded(
                                "Agent run active wall-time budget exhausted",
                                provider_calls=provider_calls_used,
                            )
                        request_timeout = float(provider_budget_contract["request_limits"]["request_timeout_seconds"])
                        if remaining_for_call is not None:
                            request_timeout = min(request_timeout, remaining_for_call)
                        remaining_provider_calls = max(0, provider_budget - provider_calls_used)
                        output = produce(
                            db,
                            n.role,
                            prior,
                            max_provider_calls=min(
                                MAX_PROVIDER_CALLS_PER_EXTRACTION,
                                remaining_provider_calls,
                            ),
                            provider_timeout_seconds=request_timeout,
                            before_provider_call=record_provider_call_attempt,
                            after_provider_call=record_provider_call_result,
                            cancel_check=provider_cancellation_requested,
                        )
                    else:
                        output = produce(db, n.role, prior)
                    if _apply_cancellation_if_requested(db, r):
                        return
                    if remaining_run_seconds() is not None and remaining_run_seconds() <= 0:
                        exhaust_wall_time(n, "provider response or verifier completion")
                        return
                    if not isinstance(output, dict) or not output:
                        raise ValueError("Expected a populated artifact")
                    if is_plan_review and time.monotonic() - advance_started >= 10:
                        raise ValueError("10-second per-advance wall-time budget exceeded")
                    # Deterministic routing budget estimates, not provider billing.
                    deterministic_local = is_plan_review or is_outcome_replan or is_local_kpi_followup
                    cost = 0 if deterministic_local else (256 if n.reasoning_mode == "think" else 64)
                    r.total_tokens_used += cost
                    r.tokens_saved_by_routing += 0 if deterministic_local else 256 - cost
                    if deterministic_local:
                        fabric_metrics = {}
                    else:
                        sim = speculative_simulate(
                            SpeculativeWorkload(
                                draft_model="0.5B",
                                target_model="7B",
                                output_tokens=cost,
                                kv_prefix_share=0.5,
                                precision="q4_k_m",
                            )
                        )
                        fabric_metrics = {
                            "fabric_ms_saved": round(max(0.0, sim["baseline_total_ms"] - sim["speculative_total_ms"]), 2),
                            "fabric_baseline_ms": sim["baseline_total_ms"],
                            "fabric_speculative_ms": sim["speculative_total_ms"],
                            "fabric_speedup": sim["total_speedup"],
                        }
                    n.output_json = prior = output
                    if is_local_kpi_followup and n.role == "verify_local_kpi_followup_work_plan":
                        _record_local_kpi_followup_work_plan(db, r, output)
                    event(
                        db,
                        r,
                        n,
                        "passed",
                        "Artifact verified",
                        **fabric_metrics,
                    )
                    break
                except AgentRunCancelled:
                    return
                except ProviderCallCancelled:
                    # The cancellation callback has already durably marked the
                    # run aborted; the local child transport was terminated.
                    return
                except AgentRunWallTimeExceeded:
                    return
                except ProviderCallAuditError as exc:
                    if not external_provider_mode:
                        raise
                    r.status = "halted"
                    event(db, r, n, "escalated", str(exc))
                    _emit_flywheel_alert(db, r, n, str(exc))
                    return
                except ProviderCallBudgetExceeded as exc:
                    if not external_provider_mode:
                        raise
                    r.status = "halted"
                    event(
                        db,
                        r,
                        n,
                        "escalated",
                        str(exc),
                        provider_calls_used=provider_calls_used,
                        provider_calls_budget=provider_budget,
                    )
                    _emit_flywheel_alert(db, r, n, str(exc))
                    return
                except Exception as exc:
                    if run_deadline_at is not None and time.time() >= float(run_deadline_at):
                        exhaust_wall_time(n, "provider response or verifier completion")
                        return
                    if is_plan_review and not n.output_json:
                        n.output_json = prior
                    if n.retries >= n.max_retries:
                        r.status = "halted"
                        event(db, r, n, "escalated", str(exc))
                        _emit_flywheel_alert(db, r, n, str(exc))
                        if is_plan_review:
                            _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
                        return
                    n.retries += 1
                    event(db, r, n, "retrying", str(exc))
        if _apply_cancellation_if_requested(db, r):
            return
        r.status = "completed"
        if is_plan_review:
            _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
        if r.blueprint_id == "2027-watchlist-audit":
            signals = list(
                db.scalars(select(WatchlistSignal).order_by(WatchlistSignal.id))
            )
            total_fabric_ms_saved = round(
                sum(
                    float(e.get("fabric_ms_saved", 0.0))
                    for e in verified_agent_run_events(db, r)
                    if e.get("status") == "passed"
                ),
                2,
            )
            r.events = [
                *r.events,
                {
                    "event_type": "watchlist_audit",
                    "blueprint_id": r.blueprint_id,
                    "status": "completed",
                    "watchlist_signal_ids": [s.id for s in signals],
                    "watchlist_count": len(signals),
                    "signals": [
                        {
                            "id": s.id,
                            "theme_slug": s.theme_slug,
                            "kpi": s.kpi,
                            "status": s.status,
                        }
                        for s in signals
                    ],
                    "fabric_ms_saved": total_fabric_ms_saved,
                    "tokens_used": r.total_tokens_used,
                    "tokens_saved": r.tokens_saved_by_routing,
                },
            ]
        db.commit()
