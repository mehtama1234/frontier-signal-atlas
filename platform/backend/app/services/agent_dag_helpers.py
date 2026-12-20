import ast
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from jsonschema import Draft202012Validator, FormatChecker

from ..services.outcome_provenance import agent_verifier_origin_snapshot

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


def agentos_producer(revision: str) -> dict:
    return {
        "system": "agentos",
        "version": "1.0.0",
        "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
        "revision": revision,
    }


def build_plan_review_contracts(
    *,
    run_id: str,
    created: datetime,
    run_status: str,
    run_events: list[dict],
    run_nodes: list,
    imported: dict,
    started_monotonic: float,
    producer_revision: str,
) -> tuple[dict, dict, dict]:
    mission, plan = imported["mission_spec"], imported["plan_bundle"]
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    created_at = created.isoformat()
    execution_id = f"agentos:execution-plan:{run_id}"
    experiment_run_id = f"agentos:experiment:{run_id}"
    decision_id = f"agentos:decision:{run_id}"
    budget_event = next((e for e in run_events if e.get("event_type") == "budget_configured"), {})
    configured = budget_event.get("budget", {})
    producer = agentos_producer(producer_revision)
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
    artifact_value = summary or {"run_id": run_id, "status": run_status, "verifiers": verifier_records}
    artifacts = [{"artifact_id": f"agentos:verification-summary:{run_id}", "sha256": _canonical_digest(artifact_value), "media_type": "application/json"}]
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
        "contract_type": "ExperimentRun", "contract_version": "1.0.0", "id": experiment_run_id, "created_at": created_at,
        "producer": producer,
        "mission_ref": mission["id"], "plan_ref": plan["id"], "status": terminal_status,
        "environment": {"mode": "sandbox", "host": None},
        "budgets": {"wall_time_seconds": max(0.001, time.monotonic() - started_monotonic), "tokens": 0, "tool_calls": 0, "cost_usd": 0},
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
        "producer": producer, "mission_ref": mission["id"], "plan_ref": plan["id"], "run_refs": [experiment_run_id],
        "decision": "hold", "rationale": "Plan contract verifiers failed; human review is required." if failed else "Plan contract review is incomplete or passed; hold pending human review and supported target SLO, identity, and hardware evidence.",
        "gate_status": "failed" if failed else "incomplete", "approvals": [], "claims_allowed": False,
        "extensions": {"agentos": {"execution_plan_ref": execution_id, "execution_plan_sha256": _canonical_digest(execution_plan), "execution_authorized": False, "atlas_promotion_authorized": False, **({"source_task_evaluation": source_summary} if source_summary else {})}},
    }
    _validate_platform_contract(execution_plan)
    _validate_platform_contract(experiment)
    _validate_platform_contract(receipt)
    return execution_plan, experiment, receipt


def build_local_kpi_followup_work_plan(
    *,
    run_id: str,
    created_at_iso: str,
    context: dict,
    producer_revision: str,
) -> tuple[dict, str]:
    work_plan = {
        "contract_type": "AgentLocalKpiFollowupWorkPlan", "contract_version": "1.9.0",
        "id": f"agentos:local-kpi-followup-work-plan:{run_id}",
        "created_at": created_at_iso,
        "producer": agentos_producer(producer_revision),
        "tenant_id": context["tenant_id"], "run_id": run_id,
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
    return work_plan, _canonical_digest(work_plan)


def verify_local_kpi_followup_work_plan_payload(
    work_plan: object,
    expected_sha256: str | None,
    context: dict,
    run_id: str | None,
) -> dict:
    if not isinstance(work_plan, dict):
        raise ValueError("No AgentOS local KPI follow-up work plan is available for verification")
    _validate_platform_contract(work_plan)
    if (
        expected_sha256 != _canonical_digest(work_plan)
        or any(work_plan.get(key) != context.get(key) for key in (
            "proposal_ref", "proposal_sha256", "proposal_review_ref", "proposal_review_sha256",
            "outcome_ref", "outcome_sha256", "rule_ref", "rule_sha256", "benchmark_ref", "benchmark_sha256",
            "reopening_ref", "reopening_sha256", "replan_decision_ref", "replan_decision_sha256",
        ))
        or work_plan.get("tenant_id") != context["tenant_id"]
        or work_plan.get("run_id") != run_id
    ):
        raise ValueError("Work plan does not preserve the current tenant-bound KPI follow-up proposal")
    return {
        "status": "passed", "proposal_sha256": context["proposal_sha256"],
        "outcome_sha256": context["outcome_sha256"],
        "work_plan_sha256": expected_sha256,
        "method": "recheck_tenant_and_all_source_digests_before_human_gate",
        "measurement_authorized": False, "execution_authorized": False, "claims_allowed": False,
    }


def build_replan_proposal(
    *,
    run_id: str,
    created_at_iso: str,
    context: dict,
    producer_revision: str,
) -> tuple[dict, str]:
    proposal = {
        "contract_type": "AgentReplanProposal",
        "contract_version": "1.0.0",
        "id": f"agentos:replan-proposal:{run_id}",
        "created_at": created_at_iso,
        "producer": agentos_producer(producer_revision),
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
    return proposal, _canonical_digest(proposal)


def verify_replan_proposal_payload(proposal: object, expected_sha256: str | None, context: dict) -> dict:
    if not isinstance(proposal, dict):
        raise ValueError("No replan proposal is available for verification")
    _validate_platform_contract(proposal)
    if (
        proposal.get("source_decision_run_id") != context["decision_run_id"]
        or proposal.get("source_decision_sha256") != context["decision_snapshot_sha256"]
        or proposal.get("opening_sample_id") != context["opening_sample_id"]
        or proposal.get("origin_observation") != context["origin_observation"]
        or proposal.get("additional_evidence_required") != context["additional_evidence_required"]
        or expected_sha256 != _canonical_digest(proposal)
    ):
        raise ValueError("Replan proposal does not preserve the current pinned reopening")
    return {
        "status": "passed",
        "method": "tenant_and_hash_recheck_before_human_gate",
        "proposal_sha256": expected_sha256,
        "claims_allowed": False,
        "execution_authorized": False,
    }


def validate_import_plan_inputs(payload: object) -> tuple[dict, list[dict], dict, dict]:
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
    return mission, evidence_bundles, plan, imported


def verify_plan_provenance_payload(prior: dict) -> dict:
    plan = prior.get("plan_bundle", {})
    extension = (plan.get("extensions") or {}).get("rooflineos", {})
    if plan.get("mission_ref") != prior.get("mission_spec", {}).get("id"):
        raise ValueError("PlanBundle mission_ref does not match the supplied MissionSpec")
    if plan.get("mission_sha256") != prior.get("mission_sha256"):
        raise ValueError("PlanBundle MissionSpec digest does not match the supplied MissionSpec")
    if extension.get("evidence_bundle_sha256") != prior.get("evidence_bundle_sha256"):
        raise ValueError("PlanBundle evidence digests do not match the supplied EvidenceBundles")
    return {"status": "passed", "method": "independent_canonical_sha256_recomputation"}


def verify_plan_bounds_payload(prior: dict) -> dict:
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
    return {"status": "passed", "candidate_count": len(candidates), "simulated_feasible_count": len(feasible)}


def verify_plan_policy_payload(prior: dict) -> dict:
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
    return {"status": "passed", "execution_authorized": False, "claims_allowed": False}


def project_plan_verification_summary(prior: dict) -> dict:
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


def build_live_source_ingest_payload(raw_source_text: object, router_mode: str) -> dict:
    source_text = str(raw_source_text)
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
        "router_mode": router_mode,
    }


def verify_source_file_sha256(root: Path, relative_source: str, expected_sha256: str) -> bool:
    resolved_root = root.resolve()
    path = (resolved_root / relative_source).resolve()
    if not path.is_file() or not path.is_relative_to(resolved_root):
        return False
    data = path.read_bytes()
    return expected_sha256 in {
        hashlib.sha256(b).hexdigest()
        for b in (data, data.replace(b"\r\n", b"\n"))
    }


def build_live_why_ladder(cited_span: str) -> dict:
    if not cited_span:
        raise ValueError("Missing extracted span for why_ladder")
    return {
        "what_changed": cited_span,
        "why_it_helps": "Routes extraction through a deterministic verifier gate before invoking larger models.",
        "why_that_matters": "Reduces wasted compute while preserving citation grounding.",
        "fundamental_limit": "information",
        "simple_picture": "A junior clerk checks the index first and only calls a specialist when the citation lacks keyword support.",
        "disproof_test": "If escalated 7B citations fail to improve grounded span overlap over unverified 1.5B outputs.",
    }


def validate_watchlist_thresholds(prior: dict) -> None:
    if not all(
        prior.get(k)
        for k in (
            "bear_disproof_2027",
            "bull_confirmation_2027",
            "baseline_dec_2026",
        )
    ):
        raise ValueError("Incomplete disproof thresholds")


def run_isolated_clamp_pytest(source: str, examples: list) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        test = Path(tmp) / "test_contract.py"
        test.write_text(
            source
            + "\ndef test_contract():\n    for x,y in "
            + repr(examples)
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


def check_arithmetic_ast_subset(source: str) -> None:
    tree = ast.parse(source)
    if any(
        isinstance(n, (ast.Import, ast.ImportFrom, ast.Attribute))
        for n in ast.walk(tree)
    ):
        raise ValueError("Source exceeds permitted arithmetic subset")


def build_flywheel_alert_payload(
    *,
    run_id: str,
    node_id: str,
    role: str,
    gate_type: str,
    retries: int,
    reason: str,
    decision_run_id: str | None,
    tokens_used: int,
    tokens_saved: int,
) -> tuple[str, dict, dict]:
    sample_id = str(uuid5(NAMESPACE_URL, f"flywheel:{run_id}:{node_id}:{retries}"))
    origin_observation = {
        "kind": "agent_verifier_event",
        "id": f"agent-run:{run_id}:node:{node_id}:attempt:{retries}",
        "agent_run_id": run_id,
        "node_id": node_id,
        "attempt": retries,
    }
    alert = {
        "event_type": "flywheel_alert",
        "node_id": node_id,
        "role": role,
        "gate_type": gate_type,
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
        "observer": f"agent_dag:{role}",
        "environment": "shadow",
        "audited": 1,
        "unsupported": 1,
        "condition_observed": True,
        "note": f"Halted verifier gate on {role} ({gate_type}): {reason[:200]}",
        "origin_observation": origin_observation,
        "additional_evidence_required": additional_evidence_required,
    }
    alert["additional_evidence_required"] = additional_evidence_required
    alert["shadow_observation"] = observation
    alert["tokens_used"] = tokens_used
    alert["tokens_saved"] = tokens_saved
    return sample_id, alert, observation


def validate_provider_budget_contract(
    contract_row,
    *,
    run_id: str,
    blueprint_id: str,
    router_mode: str,
    budget_event: dict,
) -> tuple[dict, str, int]:
    if contract_row is None or contract_row.run_id != run_id or contract_row.contract_type != "AgentProviderBudget":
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
        provider_budget_contract.get("run_ref") != run_id
        or provider_budget_contract.get("workflow_ref") != blueprint_id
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
    return provider_budget_contract, provider_budget_sha256, int(provider_budget_contract["provider_calls"]["value"])


def build_watchlist_audit_event(
    *,
    blueprint_id: str,
    verified_events: list[dict],
    signals: list,
    total_tokens_used: int,
    tokens_saved_by_routing: int,
) -> dict:
    total_fabric_ms_saved = round(
        sum(
            float(e.get("fabric_ms_saved", 0.0))
            for e in verified_events
            if e.get("status") == "passed"
        ),
        2,
    )
    return {
        "event_type": "watchlist_audit",
        "blueprint_id": blueprint_id,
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
        "tokens_used": total_tokens_used,
        "tokens_saved": tokens_saved_by_routing,
    }
