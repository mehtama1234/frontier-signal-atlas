import ast
import json
import math
import os
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import jwt
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

from jsonschema import Draft202012Validator, FormatChecker

from sqlalchemy import and_, or_, select, update

from ..db.models import (
    DepartmentRun,
    LabDefinition,
    PlatformContractRecord,
    ThemeRecord,
    WatchlistSignal,
    WorkNodeRecord,
)
from ..db.session import ROOT, Session
from ..routers.decisions import DecisionRun
from ..routers.outcomes import OutcomeRecord
from ..schemas.fabric import SpeculativeWorkload
from ..services.atlas_service import record
from ..services.fabric_router import speculative_simulate
from ..services.lab_runner import execute
from ..services.model_router import (
    EXTRACTION_QUESTION,
    MAX_PROVIDER_CALLS_PER_EXTRACTION,
    MAX_PROVIDER_CALLS_PER_RUN,
    ModelRouter,
    ProviderCallBudgetExceeded,
)
from ..services.phase_reference import _survival_rate
from .target_attestation import verify_target_response_attestations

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
        ("verify_task_report_integrity", "no_think", "content_hashes"),
        ("verify_task_quality", "no_think", "resource_bounds"),
        ("record_plan_verification", "no_think", "json_schema"),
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


def _verify_roofline_report_attestation(
    extension: dict, *, mission_ref: str, plan_ref: str, run_ref: str,
    candidate_id: str, report_origin: str, report_sha256: str,
) -> bool:
    """Verify RooflineOS signed report provenance without promoting report quality."""
    token = extension.get("report_attestation")
    if token is None:
        return False
    if not isinstance(token, str) or not token or len(token) > 8192:
        raise ValueError("RooflineOS report attestation must be a bounded signed token")
    issuer = os.environ.get("ROOFLINEOS_REPORT_ISSUER")
    audience = os.environ.get("ROOFLINEOS_REPORT_AUDIENCE")
    key_set_raw = os.environ.get("ROOFLINEOS_REPORT_PUBLIC_KEYS_JSON")
    public_key = os.environ.get("ROOFLINEOS_REPORT_PUBLIC_KEY_PEM")
    key_set = None
    if key_set_raw:
        try:
            parsed = json.loads(key_set_raw)
        except (TypeError, ValueError) as exc:
            raise ValueError("RooflineOS report verification key set is invalid") from exc
        if (not isinstance(parsed, dict) or not parsed
                or any(not isinstance(kid, str) or not kid.strip() or len(kid) > 128 for kid in parsed)
                or any(not isinstance(pem, str) or not pem.strip() for pem in parsed.values())):
            raise ValueError("RooflineOS report verification key set is invalid")
        key_set = parsed
    if not issuer or not audience or (key_set is None and not public_key):
        raise ValueError("RooflineOS report attestation was supplied but verification is not configured")
    if key_set is not None:
        try:
            kid = jwt.get_unverified_header(token).get("kid")
        except jwt.PyJWTError as exc:
            raise ValueError("RooflineOS report attestation signature or claims are invalid") from exc
        if not isinstance(kid, str) or kid not in key_set:
            raise ValueError("RooflineOS report attestation key ID is missing or unknown")
        verify_key = key_set[kid]
    else:
        verify_key = public_key
    try:
        claims = jwt.decode(
            token, verify_key, algorithms=["RS256"], issuer=issuer, audience=audience,
            options={"require": ["iss", "aud", "sub", "iat", "report_sha256", "mission_ref", "plan_ref", "run_ref", "candidate_id", "report_origin"]},
        )
    except (jwt.PyJWTError, TypeError, ValueError) as exc:
        raise ValueError("RooflineOS report attestation signature or claims are invalid") from exc
    expected = {
        "sub": "service:rooflineos-task-evaluator", "report_sha256": report_sha256,
        "mission_ref": mission_ref, "plan_ref": plan_ref, "run_ref": run_ref,
        "candidate_id": candidate_id, "report_origin": report_origin,
    }
    if any(claims.get(name) != value for name, value in expected.items()):
        raise ValueError("RooflineOS report attestation does not match the pinned report and mission")
    return True


_TASK_EVALUATOR_LATENCY_SCOPE = (
    "Evaluator-host wall clock from immediately before each HTTP POST until the complete response body is parsed; "
    "includes network transit, server queue/compute time, response transit, and JSON parse; excludes suite scheduling "
    "and target-internal TTFT/TPOT."
)


def _linear_percentile(values: list[float], percentile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * percentile
    lower, upper = math.floor(position), math.ceil(position)
    return round(ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower), 3)


def _producer_revision() -> str:
    """Return a pinned build commit, or explicitly mark local/unknown provenance."""
    configured = os.environ.get("ATLASOS_BUILD_REVISION", "").strip().lower()
    if len(configured) in {40, 64} and all(char in "0123456789abcdef" for char in configured):
        return configured
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD^{commit}"],
            cwd=Path(__file__).resolve().parents[4],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip().lower()
        if len(revision) not in {40, 64} or any(char not in "0123456789abcdef" for char in revision):
            return "unknown"
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=Path(__file__).resolve().parents[4],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip()
        return f"worktree:{revision}" if dirty else revision
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def _record_plan_review_contracts(db, run, run_nodes):
    """Append shared contracts once imported MissionSpec and PlanBundle are valid."""
    if any(e.get("event_type") == "platform_contracts_recorded" for e in (run.events or [])):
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
    budget_event = next((e for e in (run.events or []) if e.get("event_type") == "budget_configured"), {})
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
        "workflow_id": "roofline-plan-review", "workflow_revision": "1.1.0",
        "scope": "contract_verification_only",
        "budgets": [
            {"resource": "input_size", "unit": "bytes", "value": configured.get("max_input_bytes", 1024 * 1024), "scope": "per_run", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "launch"},
            {"resource": "verifier_steps", "unit": "steps", "value": configured.get("max_verifier_steps", len(PLANS["roofline-plan-review"])), "scope": "per_advance", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "advance"},
            {"resource": "wall_time", "unit": "seconds", "value": configured.get("max_wall_time_seconds_per_advance", 10), "scope": "per_advance", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "advance"},
            {"resource": "provider_calls", "unit": "calls", "value": configured.get("provider_calls", 0), "scope": "per_run", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "launch"},
            {"resource": "external_writes", "unit": "writes", "value": configured.get("external_writes", 0), "scope": "per_run", "classification": "hard_ceiling", "provenance": "workflow_policy", "enforcement_point": "launch"},
        ],
        "stop_conditions": ["Any verifier fails or escalates.", "Any configured hard ceiling is exhausted.", "A human decision is required before any execution or Atlas promotion."],
        "provider_policy": "no_provider", "approval_required": True, "execution_authorized": False,
        "extensions": {"agentos": {
            "maximum_retries_per_node": configured.get("max_node_retries_per_node", 0),
            "retry_policy": "fail_fast_on_immutable_input_verifier_failure",
        }},
    }
    failures = [n for n in run_nodes if n.status == "escalated" and "budget" not in (n.gate_log or "").lower()]
    incomplete = any(n.status in {"escalated", "skipped"} for n in run_nodes)
    terminal_status = "aborted" if run.status == "cancelled" else ("failed" if failures else ("escalated" if incomplete else "passed"))
    summary = next((n.output_json for n in reversed(run_nodes) if n.role == "record_plan_verification" and n.status == "passed"), None)
    task_report_verification = next((
        n.output_json["task_evaluation_verifier"] for n in run_nodes
        if n.role == "verify_task_report_integrity" and n.status == "passed"
        and n.output_json.get("task_evaluation_verifier", {}).get("status") == "verified"
    ), None)
    verifier_records = []
    for node in run_nodes:
        status = "passed" if node.status == "passed" else "failed" if node.status == "escalated" else "skipped" if node.status == "skipped" else "needs_human" if node.status == "verifying" else "skipped"
        verifier_records.append({"name": node.role, "status": status, "result_ref": node.id})
    artifact_value = summary or {"run_id": run.id, "status": run.status, "verifiers": verifier_records, "task_report_verification": task_report_verification}
    artifacts = [{"artifact_id": f"agentos:verification-summary:{run.id}", "sha256": _canonical_digest(artifact_value), "media_type": "application/json"}]
    if task_report_verification is not None:
        report_artifact = task_report_verification["report_artifact"]
        artifacts.append(report_artifact)
    unavailable = lambda metric, unit: {"metric": metric, "unit": unit, "availability": "unavailable", "value": None, "unavailable_reason": "AgentOS did not execute or independently measure this task or target metric.", "evidence_class": "unavailable"}
    task_quality_observation = unavailable("task_quality", "score")
    client_latency_observation = unavailable("evaluator_client_round_trip_p95", "ms")
    if task_report_verification is not None:
        task_quality_observation = {
            "metric": "task_quality", "unit": "ratio", "availability": "available",
            "value": task_report_verification["score"], "evidence_class": "operator_supplied",
            "evidence_refs": [task_report_verification["report_artifact"]["artifact_id"]], "unavailable_reason": None,
        }
        latency = task_report_verification.get("client_latency_summary")
        if latency is not None:
            if latency.get("availability") == "available":
                client_latency_observation = {
                    "metric": "evaluator_client_round_trip_p95", "unit": "ms", "availability": "available",
                    "value": latency["p95_ms"], "evidence_class": "operator_supplied",
                    "evidence_refs": [task_report_verification["report_artifact"]["artifact_id"]], "unavailable_reason": None,
                }
            else:
                client_latency_observation["unavailable_reason"] = latency.get("unavailable_reason") or "No per-case client wall-clock durations were supplied."
    observations = [task_quality_observation, client_latency_observation, unavailable("ttft", "ms"), unavailable("tpot", "ms"), unavailable("goodput", "requests/s"), unavailable("target_hardware_telemetry", "record")]
    agentos_extension = {"execution_scope": "contract_verification_only", "execution_plan_ref": execution_id, "execution_plan_sha256": _canonical_digest(execution_plan), "provider_calls": 0, "external_writes": 0, "summary": "AgentOS did not execute the target or task suite, deploy, or measure target performance; imported evaluator-side request timing remains operator supplied."}
    if task_report_verification is not None:
        agentos_extension.update({
            "operator_task_evaluation_run_ref": task_report_verification["run_ref"],
            "operator_task_report_sha256": task_report_verification["report_sha256"],
            "declared_task_report_origin": task_report_verification["report_origin"],
            "task_report_origin_verified": task_report_verification.get("report_origin_verified") is True,
            "target_endpoint_attested": task_report_verification.get("target_endpoint_attestation", {}).get("verified") is True,
            "target_endpoint_attestation": task_report_verification.get("target_endpoint_attestation"),
            "model_manifest_attested": task_report_verification.get("target_endpoint_attestation", {}).get("model_manifest_attestation", {}).get("verified") is True,
            "model_manifest_attestation": task_report_verification.get("target_endpoint_attestation", {}).get("model_manifest_attestation"),
            "model_identity_verified": False,
            "hardware_attested": False,
            "target_identity_verified": False,
            "client_latency_summary": task_report_verification.get("client_latency_summary"),
        })
    experiment = {
        "contract_type": "ExperimentRun", "contract_version": "1.0.0", "id": run_id, "created_at": created_at,
        "producer": producer,
        "mission_ref": mission["id"], "plan_ref": plan["id"], "status": terminal_status,
        "environment": {"mode": "sandbox", "host": None},
        "budgets": {"wall_time_seconds": max(0.001, time.monotonic() - getattr(run, "_platform_started_monotonic", time.monotonic())), "tokens": 0, "tool_calls": 0, "cost_usd": 0},
        "verifiers": verifier_records, "artifacts": artifacts,
        "observations": observations,
        "attempt": 1,
        "extensions": {"agentos": agentos_extension},
    }
    failed = terminal_status == "failed"
    receipt = {
        "contract_type": "DecisionReceipt", "contract_version": "1.0.0", "id": decision_id, "created_at": created_at,
        "producer": producer, "mission_ref": mission["id"], "plan_ref": plan["id"], "run_refs": [run_id],
        "decision": "hold", "rationale": "The deterministic plan review was cooperatively cancelled; preserve completed verifier outputs and require review before any next step." if run.status == "cancelled" else ("Plan or task-quality verification failed; preserve the supplied evidence and require review." if failed else ("The operator-supplied task report passed consistency and quality-floor checks, but evaluator and target identity remain unverified; hold for human review and supported target telemetry." if task_report_verification is not None else "Plan contract review is incomplete or passed; hold pending human review, task evaluation, and supported target telemetry.")),
        "gate_status": "failed" if failed else ("human_review_required" if task_report_verification is not None else "incomplete"), "approvals": [], "claims_allowed": False,
        "extensions": {"agentos": {"execution_plan_ref": execution_id, "execution_plan_sha256": _canonical_digest(execution_plan), "execution_authorized": False, "atlas_promotion_authorized": False}},
    }
    _validate_platform_contract(execution_plan)
    _validate_platform_contract(experiment)
    _validate_platform_contract(receipt)
    for contract in (execution_plan, experiment, receipt):
        db.add(PlatformContractRecord(
            id=contract["id"], run_id=run.id, contract_type=contract["contract_type"],
            sha256=_canonical_digest(contract), contract_json=contract,
        ))
    run.events = [*(run.events or []), {
        "event_type": "platform_contracts_recorded",
        "contract_refs": [execution_id, run_id, decision_id],
        "contract_sha256": {execution_id: _canonical_digest(execution_plan), run_id: _canonical_digest(experiment), decision_id: _canonical_digest(receipt)},
    }]
    db.commit()


def nodes(db, id):
    return list(
        db.scalars(
            select(WorkNodeRecord)
            .where(WorkNodeRecord.run_id == id)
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


def produce(db, role, prior, *, max_provider_calls=None, before_provider_call=None, tenant_id=None):
    if role == "import_plan":
        payload = prior.get("_platform_input")
        required_keys = {"mission_spec", "evidence_bundles", "plan_bundle"}
        if not isinstance(payload, dict) or not required_keys.issubset(payload) or set(payload).difference(required_keys | {"task_evaluation_run"}):
            raise ValueError("Expected MissionSpec, EvidenceBundle list, PlanBundle, and optional task-evaluation ExperimentRun inputs")
        mission = payload["mission_spec"]
        evidence_bundles = payload["evidence_bundles"]
        plan = payload["plan_bundle"]
        if not isinstance(evidence_bundles, list) or not evidence_bundles:
            raise ValueError("At least one EvidenceBundle is required")
        task_evaluation_run = payload.get("task_evaluation_run")
        contracts = [mission, *evidence_bundles, plan] + ([task_evaluation_run] if task_evaluation_run is not None else [])
        for contract in contracts:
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
        return {
            "mission_spec": mission,
            "evidence_bundles": evidence_bundles,
            "plan_bundle": plan,
            "task_evaluation_run": task_evaluation_run,
            "mission_sha256": _canonical_digest(mission),
            "evidence_bundle_sha256": {key: _canonical_digest(bundles[key]) for key in sorted(bundles)},
            "plan_sha256": _canonical_digest(plan),
        }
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
    if role == "verify_task_report_integrity":
        report_run = prior.get("task_evaluation_run")
        if report_run is None:
            return {**prior, "task_evaluation_verifier": {"status": "not_provided", "claims_allowed": False}}
        mission, plan = prior["mission_spec"], prior["plan_bundle"]
        workload, profile = mission.get("workload", {}), mission.get("workload", {}).get("profile", {})
        extension = (report_run.get("extensions") or {}).get("rooflineos", {})
        report = extension.get("operator_report")
        if report_run.get("contract_type") != "ExperimentRun" or report_run.get("mission_ref") != mission.get("id") or report_run.get("plan_ref") != plan.get("id"):
            raise ValueError("Task-evaluation ExperimentRun must reference the supplied MissionSpec and PlanBundle")
        if report_run.get("producer", {}).get("system") != "rooflineos" or report_run.get("environment", {}).get("mode") != "external_observation":
            raise ValueError("Task-evaluation report must be a RooflineOS external-observation record")
        if not isinstance(report, dict):
            raise ValueError("Task-evaluation report must be an object")
        if "target_identity_verified" in report and report.get("target_identity_verified") is not False:
            raise ValueError("Task-evaluation report cannot self-assert verified target identity")
        run_target_id = ((report_run.get("environment") or {}).get("host") or {}).get("target_id")
        if not isinstance(run_target_id, str) or report.get("target_id") != run_target_id:
            raise ValueError("Task-evaluation report target label must match its ExperimentRun environment")
        for label in ("target_origin", "model_id"):
            run_label = extension.get(label)
            report_label = report.get(label)
            if run_label is not None and run_label != report_label:
                raise ValueError(f"Task-evaluation report {label} must match its ExperimentRun extension")
        if extension.get("target_identity_verified") is not False:
            raise ValueError("Task-evaluation target identity must remain explicitly unverified")
        report_origin = extension.get("report_origin", report.get("report_origin"))
        if report_origin is None:
            report_origin = "legacy_unclassified"
        if report_origin not in {"operator_import", "rooflineos_task_evaluator", "legacy_unclassified"}:
            raise ValueError("Task-evaluation report origin is missing or unsupported")
        if report.get("report_origin", report_origin) != report_origin:
            raise ValueError("Task-evaluation report origin disagrees with its RooflineOS extension")
        if (extension.get("report_origin_verified", False) is not False
                or report.get("report_origin_verified", False) is not False):
            raise ValueError("Declared report origin must remain unverified")
        operator_import_flag = extension.get("operator_supplied_report")
        if not isinstance(operator_import_flag, bool):
            raise ValueError("Task-evaluation operator-import flag must be boolean")
        if report_origin == "operator_import" and operator_import_flag is not True:
            raise ValueError("Operator-import origin must retain its operator-supplied classification")
        if report_origin == "rooflineos_task_evaluator" and operator_import_flag is not False:
            raise ValueError("RooflineOS evaluator origin cannot be marked as an operator import")
        if report.get("task_evaluation_ref") != workload.get("task_evaluation_ref"):
            raise ValueError("Operator report task-evaluation reference does not match the MissionSpec")
        if report.get("suite_sha256") != profile.get("task_evaluation_sha256") or extension.get("suite_sha256") != profile.get("task_evaluation_sha256") or extension.get("task_evaluation_ref") != workload.get("task_evaluation_ref"):
            raise ValueError("Operator report suite hash does not match the MissionSpec pin")
        expected_count = profile.get("task_evaluation_case_count")
        results = report.get("results")
        if not isinstance(expected_count, int) or isinstance(expected_count, bool) or not isinstance(results, list) or len(results) != expected_count or extension.get("case_count") != expected_count:
            raise ValueError("Operator report does not cover the MissionSpec-pinned case count")
        case_ids = [case.get("case_id") for case in results if isinstance(case, dict)]
        if len(case_ids) != len(results) or any(not isinstance(case_id, str) or not case_id for case_id in case_ids) or len(set(case_ids)) != expected_count:
            raise ValueError("Operator report case identifiers must be unique and complete")
        if any(not isinstance(case.get("passed"), bool) for case in results):
            raise ValueError("Operator report cases require boolean pass results")
        if any("error" in case and (not isinstance(case.get("error"), str) or not case["error"].strip() or len(case["error"]) > 500) for case in results):
            raise ValueError("Task-evaluation case errors must be non-empty bounded strings")
        durations = []
        for case in results:
            if "duration_ms" not in case:
                continue
            duration = case["duration_ms"]
            if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or not 0 <= duration <= 60_000:
                raise ValueError("Task-evaluation case durations must be finite milliseconds from 0 through 60000")
            durations.append(float(duration))
        runtime_timing_measured = extension.get("runtime_timing_measured", False)
        if not isinstance(runtime_timing_measured, bool):
            raise ValueError("Runtime timing provenance must be a boolean")
        if report_origin == "rooflineos_task_evaluator" and runtime_timing_measured is not True:
            raise ValueError("RooflineOS evaluator origin must declare its request timing as runtime generated")
        if report_origin == "operator_import" and runtime_timing_measured is not False:
            raise ValueError("Operator-import origin cannot declare runtime-generated request timing")
        if runtime_timing_measured and extension.get("telemetry_mode") != "allowlisted_openai_compatible_task_run":
            raise ValueError("Measured evaluator timing requires the bounded runtime execution telemetry mode")
        latency_summary = {
            "metric": "evaluator_client_round_trip_p95", "unit": "ms",
            "p50_ms": _linear_percentile(durations, 0.50),
            "p95_ms": _linear_percentile(durations, 0.95),
            "sample_count": len(durations), "case_count": expected_count,
            "evidence_class": ("measured" if runtime_timing_measured else "operator_supplied") if durations else "unavailable",
            "scope": _TASK_EVALUATOR_LATENCY_SCOPE,
        }
        if report.get("latency_summary") is None:
            if durations:
                raise ValueError("Per-case durations require a pinned latency summary")
            if extension.get("latency_summary") is not None:
                raise ValueError("ExperimentRun latency extension cannot exist without a report latency summary")
            latency_summary = None  # Older report versions may have no timing fields.
        else:
            if report.get("latency_summary") != latency_summary:
                raise ValueError("Task-evaluation latency summary does not match its pinned per-case durations")
            if extension.get("latency_summary") != latency_summary:
                raise ValueError("ExperimentRun latency extension does not match the pinned report latency summary")
        if report.get("candidate_id") != extension.get("candidate_id") or report.get("candidate_id") not in {candidate.get("candidate_id") for candidate in plan.get("candidates", [])}:
            raise ValueError("Operator report candidate does not match a PlanBundle candidate")
        if not isinstance(report.get("target_id"), str) or not report["target_id"].strip() or not isinstance(report.get("evaluator_revision"), str) or not report["evaluator_revision"].strip():
            raise ValueError("Operator report must retain its asserted target and evaluator identifiers")
        target_endpoint_attestation = verify_target_response_attestations(
            report, run_ref=report_run["id"], run_created_at=report_run.get("created_at", ""),
            tenant_id=tenant_id,
        )
        report_sha256 = _canonical_digest(report)
        report_origin_verified = _verify_roofline_report_attestation(
            extension, mission_ref=mission["id"], plan_ref=plan["id"], run_ref=report_run["id"],
            candidate_id=report["candidate_id"], report_origin=report_origin, report_sha256=report_sha256,
        )
        artifacts = report_run.get("artifacts", [])
        matching_artifacts = [artifact for artifact in artifacts if artifact.get("artifact_id") in {ref for observation in report_run.get("observations", []) for ref in observation.get("evidence_refs", [])}]
        if len(matching_artifacts) != 1 or matching_artifacts[0].get("sha256") != report_sha256:
            raise ValueError("Operator report digest does not match its ExperimentRun artifact pin")
        observations = [item for item in report_run.get("observations", []) if item.get("metric") == "task_quality"]
        score = sum(case["passed"] for case in results) / expected_count
        observed_score = observations[0].get("value") if len(observations) == 1 else None
        if len(observations) != 1 or observations[0].get("availability") != "available" or observations[0].get("evidence_class") != "operator_supplied" or isinstance(observed_score, bool) or not isinstance(observed_score, (int, float)) or not math.isclose(observed_score, score, rel_tol=0, abs_tol=1e-12):
            raise ValueError("Task-quality observation does not match the pinned per-case report")
        if observations[0].get("evidence_refs") != [matching_artifacts[0]["artifact_id"]]:
            raise ValueError("Task-quality observation must reference the pinned report artifact")
        if latency_summary is not None:
            latency_observations = [item for item in report_run.get("observations", []) if item.get("metric") == "evaluator_client_round_trip_p95"]
            if len(latency_observations) != 1:
                raise ValueError("Task-evaluation report must contain exactly one client round-trip latency observation")
            latency_observation = latency_observations[0]
            if latency_summary["sample_count"]:
                if (latency_observation.get("availability") != "available"
                        or latency_observation.get("unit") != "ms"
                        or latency_observation.get("evidence_class") != latency_summary["evidence_class"]
                        or isinstance(latency_observation.get("value"), bool)
                        or not isinstance(latency_observation.get("value"), (int, float))
                        or not math.isclose(latency_observation["value"], latency_summary["p95_ms"], rel_tol=0, abs_tol=1e-12)
                        or latency_observation.get("evidence_refs") != [matching_artifacts[0]["artifact_id"]]):
                    raise ValueError("Client round-trip latency observation does not match the pinned latency summary")
            elif (latency_observation.get("availability") != "unavailable"
                    or latency_observation.get("evidence_class") != "unavailable"
                    or latency_observation.get("value") is not None):
                raise ValueError("Client round-trip latency must remain unavailable without per-case timing samples")
        constraints = [item for item in mission.get("constraints", []) if item.get("name", "").strip().lower() == "task_quality"]
        if len(constraints) != 1 or constraints[0].get("operator") != "gte" or constraints[0].get("unit", "").lower() != "ratio":
            raise ValueError("MissionSpec must declare one task_quality gte ratio constraint")
        floor = constraints[0].get("value")
        if not isinstance(floor, (int, float)) or isinstance(floor, bool) or not 0 <= floor <= 1:
            raise ValueError("MissionSpec task_quality floor must be a ratio from 0 through 1")
        if isinstance(extension.get("quality_floor"), bool) or not isinstance(extension.get("quality_floor"), (int, float)) or not math.isclose(extension["quality_floor"], floor, rel_tol=0, abs_tol=1e-12):
            raise ValueError("Operator report quality floor does not match the MissionSpec")
        evaluation_complete = not any("error" in case for case in results)
        quality_passed = score >= floor and evaluation_complete
        if report_run.get("status") != ("passed" if quality_passed else "failed"):
            raise ValueError("Operator task-evaluation ExperimentRun status does not match its pinned score and floor")
        quality_verifiers = [item for item in report_run.get("verifiers", []) if item.get("name") == "task_quality_floor"]
        if len(quality_verifiers) != 1 or quality_verifiers[0].get("status") != ("passed" if quality_passed else "failed"):
            raise ValueError("Task-quality verifier status does not match the pinned result and runtime completeness")
        artifact = {"artifact_id": matching_artifacts[0]["artifact_id"], "sha256": report_sha256, "media_type": matching_artifacts[0].get("media_type")}
        latency_result = None if latency_summary is None else {
            **latency_summary,
            "availability": "available" if latency_summary["sample_count"] else "unavailable",
            "source_evidence_class": latency_summary["evidence_class"],
            "evidence_class": "operator_supplied" if latency_summary["sample_count"] else "unavailable",
            "unavailable_reason": None if latency_summary["sample_count"] else "No per-case client wall-clock durations were supplied.",
        }
        return {**prior, "task_evaluation_verifier": {
            "status": "verified", "run_ref": report_run["id"], "candidate_id": report["candidate_id"],
            "report_sha256": report_sha256, "score": score, "quality_floor": float(floor),
            "quality_passed": quality_passed, "evaluation_complete": evaluation_complete, "evidence_class": "operator_supplied",
            "report_origin": report_origin, "report_origin_verified": report_origin_verified,
            "target_endpoint_attestation": target_endpoint_attestation,
            "model_manifest_attestation": target_endpoint_attestation.get("model_manifest_attestation"),
            "target_identity_verified": False, "model_identity_verified": False, "hardware_attested": False,
            "report_artifact": artifact, "client_latency_summary": latency_result,
        }}
    if role == "verify_task_quality":
        verification = prior.get("task_evaluation_verifier", {})
        if verification.get("status") == "not_provided":
            return {**prior, "task_quality_gate": {"status": "not_provided"}}
        if verification.get("status") != "verified":
            raise ValueError("Task-evaluation report did not pass integrity verification")
        if not verification.get("quality_passed"):
            raise ValueError("Task evaluation failed its quality floor or did not complete every runtime case")
        return {**prior, "task_quality_gate": {"status": "passed", "score": verification["score"], "floor": verification["quality_floor"]}}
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
                "task_evaluation": prior.get("task_evaluation_verifier", {"status": "not_provided"}),
                "task_quality": prior.get("task_quality_gate", {"status": "not_provided"}),
            },
            "task_evaluation_verifier": prior.get("task_evaluation_verifier", {"status": "not_provided"}),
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
                res = router.route_extraction(
                    question=EXTRACTION_QUESTION,
                    packet_lines=prior["packet_lines"],
                    mode=prior.get("router_mode", "local_replay"),
                    max_provider_calls=(
                        MAX_PROVIDER_CALLS_PER_EXTRACTION
                        if max_provider_calls is None else max_provider_calls
                    ),
                    before_provider_call=before_provider_call,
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
                "import unittest\n"
                + prior["source"]
                + "\nclass ContractTest(unittest.TestCase):\n"
                + "    def test_contract(self):\n"
                + "        for x,y in "
                + repr(prior["examples"])
                + ":\n            self.assertEqual(clamp(x), y)\n"
            )
            proc = subprocess.run(
                [sys.executable, "-I", str(test)],
                cwd=tmp,
                capture_output=True,
                timeout=120,
            )
            if proc.returncode:
                raise ValueError(proc.stdout.decode(errors="replace")[-1200:])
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
    observation = {
        "sample_id": sample_id,
        "source": "agent_os_verifier_gate",
        "observer": f"agent_dag:{n.role}",
        "environment": "shadow",
        "audited": 1,
        "unsupported": 1,
        "condition_observed": True,
        "note": f"Halted verifier gate on {n.role} ({n.gate_type}): {reason[:200]}",
    }
    decision_run = db.scalar(
        select(DecisionRun)
        .where(DecisionRun.owner_tenant_id == r.owner_tenant_id)
        .order_by(DecisionRun.created_at.desc())
    )
    decision_run_id = None
    if decision_run is not None:
        decision_run_id = decision_run.id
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
    r.events = [
        *r.events,
        {
            "event_type": "flywheel_alert",
            "node_id": n.id,
            "role": n.role,
            "gate_type": n.gate_type,
            "status": "halted",
            "reason": reason,
            "decision_run_id": decision_run_id,
            "shadow_observation": observation,
            "tokens_used": r.total_tokens_used,
            "tokens_saved": r.tokens_saved_by_routing,
        },
    ]
    db.commit()


def advance(
    id, inject=None, source_text=None, router_mode="local_replay", input_contract=None,
    max_verifier_steps=None, recovery_origin=None,
):
    """Run a plan review from its hash-checked durable input under a short worker lease."""
    lease_token = None
    if router_mode == "local_replay" and source_text is None:
        with Session() as db:
            run = db.get(DepartmentRun, id)
            if run is None or run.status != "running":
                return
            if run.blueprint_id == "roofline-plan-review" and run.recovery_input_json is not None:
                snapshot = run.recovery_input_json
                canonical = json.dumps(snapshot, sort_keys=True, separators=(",", ":")).encode("utf-8")
                digest = hashlib.sha256(canonical).hexdigest()
                if digest != run.recovery_input_sha256:
                    run.status = "halted"
                    run.events = [*(run.events or []), {
                        "event_type": "recovery_input_integrity_failure",
                        "expected_sha256": run.recovery_input_sha256,
                        "observed_sha256": digest,
                        "execution_authorized": False,
                    }]
                    _record_plan_review_contracts(db, run, nodes(db, id))
                    return
                if input_contract is not None:
                    requested = json.dumps(input_contract, sort_keys=True, separators=(",", ":")).encode("utf-8")
                    if hashlib.sha256(requested).hexdigest() != digest:
                        run.status = "halted"
                        run.events = [*(run.events or []), {
                            "event_type": "recovery_input_integrity_failure",
                            "reason": "scheduled input does not match the durable snapshot",
                            "execution_authorized": False,
                        }]
                        _record_plan_review_contracts(db, run, nodes(db, id))
                        return
                input_contract = snapshot
                lease_token = uuid4().hex
                now = time.time()
                claimed = db.execute(
                    update(DepartmentRun)
                    .where(
                        DepartmentRun.id == id,
                        DepartmentRun.status == "running",
                        or_(DepartmentRun.worker_lease_expires_at_epoch.is_(None),
                            DepartmentRun.worker_lease_expires_at_epoch <= now),
                    )
                    .values(worker_lease_token=lease_token, worker_lease_expires_at_epoch=now + 30)
                    .execution_options(synchronize_session=False)
                )
                db.commit()
                if claimed.rowcount != 1:
                    return
                if recovery_origin is not None:
                    run.events = [*(run.events or []), {
                        "event_type": "automatic_recovery_started",
                        "actor": "system:plan-review-recovery",
                        "origin": recovery_origin,
                        "input_sha256": digest,
                        "execution_scope": "local_deterministic_read_only_plan_review",
                        "provider_calls": 0,
                        "external_writes": 0,
                    }]
                    db.commit()
    try:
        _advance_body(
            id, inject=inject, source_text=source_text, router_mode=router_mode,
            input_contract=input_contract, max_verifier_steps=max_verifier_steps,
        )
    finally:
        if lease_token is not None:
            with Session() as db:
                run = db.get(DepartmentRun, id)
                values = {"worker_lease_token": None, "worker_lease_expires_at_epoch": None}
                if run is not None and run.status == "completed":
                    values.update(recovery_input_json=None, recovery_input_sha256=None)
                db.execute(
                    update(DepartmentRun)
                    .where(DepartmentRun.id == id, DepartmentRun.worker_lease_token == lease_token)
                    .values(**values)
                )
                db.commit()


def _advance_body(
    id, inject=None, source_text=None, router_mode="local_replay", input_contract=None,
    max_verifier_steps=None,
):
    with Session() as db:
        r = db.get(DepartmentRun, id)
        is_plan_review = r.blueprint_id == "roofline-plan-review"
        if is_plan_review and max_verifier_steps is None:
            budget_event = next((e for e in (r.events or []) if e.get("event_type") == "budget_configured"), {})
            max_verifier_steps = budget_event.get("budget", {}).get("max_verifier_steps", len(PLANS[r.blueprint_id]))
        task_report_supplied = bool((input_contract or {}).get("task_evaluation_run"))
        optional_task_verifiers = {"verify_task_report_integrity", "verify_task_quality"}
        prior = {"_platform_input": input_contract} if input_contract is not None else (
            {"_live_source_text": source_text, "_router_mode": router_mode}
            if source_text is not None else {}
        )
        advance_started = time.monotonic()
        external_provider_mode = router_mode in {"llamacpp_http", "openai_compat"}
        budget_event = next(
            (event for event in (r.events or []) if event.get("event_type") == "budget_configured"),
            {},
        )
        provider_budget = (
            budget_event.get("budget", {}).get(
                "max_provider_calls_per_run", MAX_PROVIDER_CALLS_PER_RUN
            )
            if external_provider_mode else None
        )
        provider_calls_used = sum(
            1 for event in (r.events or [])
            if event.get("event_type") == "provider_call_attempt"
        )

        def record_provider_call_attempt():
            nonlocal provider_calls_used
            if provider_budget is None or provider_calls_used >= provider_budget:
                raise ProviderCallBudgetExceeded(
                    "per-run provider-call budget exhausted",
                    provider_calls=0,
                )
            provider_calls_used += 1
            r.events = [
                *(r.events or []),
                {
                    "event_type": "provider_call_attempt",
                    "attempt": provider_calls_used,
                    "budget": provider_budget,
                    "budget_mode": "bounded_explicit_source_only",
                },
            ]
            db.commit()

        if is_plan_review:
            r._platform_started_monotonic = advance_started
        completed_verifier_steps = 0
        def honor_plan_review_cancellation() -> bool:
            if not is_plan_review:
                return False
            db.refresh(r, attribute_names=[
                "cancellation_requested", "cancellation_requested_by_subject",
                "cancellation_requested_at_epoch", "status", "events",
            ])
            if not r.cancellation_requested or r.status != "running":
                return False
            r.status = "cancelled"
            if not any(e.get("event_type") == "cancellation_requested" for e in (r.events or [])):
                r.events = [*(r.events or []), {
                    "event_type": "cancellation_requested",
                    "requested_by_subject": r.cancellation_requested_by_subject,
                    "requested_for_tenant": r.owner_tenant_id,
                    "requested_at_epoch": r.cancellation_requested_at_epoch,
                    "execution_scope": "local_deterministic_read_only_plan_review",
                    "provider_calls": 0,
                    "external_writes": 0,
                }]
            for pending in nodes(db, id):
                if pending.status in {"pending", "running", "verifying", "retrying"}:
                    event(db, r, pending, "skipped", "Cooperative cancellation stopped the remaining local verification work")
            r.events = [*(r.events or []), {
                "event_type": "cancellation_observed",
                "execution_scope": "local_deterministic_read_only_plan_review",
                "provider_calls": 0,
                "external_writes": 0,
            }]
            _record_plan_review_contracts(db, r, nodes(db, id))
            db.commit()
            return True

        for n in nodes(db, id):
            if honor_plan_review_cancellation():
                return
            if n.status == "passed":
                prior = n.output_json
                if is_plan_review and (task_report_supplied or n.role not in optional_task_verifiers):
                    completed_verifier_steps += 1
                continue
            optional_without_report = is_plan_review and not task_report_supplied and n.role in optional_task_verifiers
            if is_plan_review and completed_verifier_steps >= max_verifier_steps and not optional_without_report:
                r.status = "halted"
                event(db, r, n, "skipped", "Verifier-step budget exhausted before this node")
                _record_plan_review_contracts(db, r, nodes(db, id))
                return
            if is_plan_review and time.monotonic() - advance_started >= 10:
                r.status = "halted"
                event(db, r, n, "escalated", "10-second per-advance wall-time budget exceeded")
                _emit_flywheel_alert(db, r, n, "10-second per-advance wall-time budget exceeded")
                if is_plan_review:
                    _record_plan_review_contracts(db, r, nodes(db, id))
                return
            if n.gate_type == "human":
                r.status = "halted"
                n.output_json = prior
                event(db, r, n, "verifying", "Awaiting meaning review")
                return
            while True:
                event(db, r, n, "running", "Started " + n.role)
                try:
                    event(db, r, n, "verifying", "Checking " + n.gate_type)
                    if inject == n.role and n.retries == 0:
                        raise ValueError("Injected gate failure")
                    if external_provider_mode and n.role == "extract" and prior.get("live_source"):
                        remaining_provider_calls = max(0, provider_budget - provider_calls_used)
                        output = produce(
                            db,
                            n.role,
                            prior,
                            max_provider_calls=min(
                                MAX_PROVIDER_CALLS_PER_EXTRACTION,
                                remaining_provider_calls,
                            ),
                            before_provider_call=record_provider_call_attempt,
                            tenant_id=r.owner_tenant_id,
                        )
                    else:
                        output = produce(db, n.role, prior, tenant_id=r.owner_tenant_id)
                    if not isinstance(output, dict) or not output:
                        raise ValueError("Expected a populated artifact")
                    if is_plan_review and time.monotonic() - advance_started >= 10:
                        raise ValueError("10-second per-advance wall-time budget exceeded")
                    # Deterministic routing budget estimates, not provider billing.
                    cost = 0 if is_plan_review else (256 if n.reasoning_mode == "think" else 64)
                    r.total_tokens_used += cost
                    r.tokens_saved_by_routing += 0 if is_plan_review else 256 - cost
                    if is_plan_review:
                        fabric_metrics = {"fabric_ms_saved": 0.0, "fabric_baseline_ms": 0.0, "fabric_speculative_ms": 0.0, "fabric_speedup": 1.0}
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
                    event(
                        db,
                        r,
                        n,
                        "passed",
                        "Artifact verified",
                        **fabric_metrics,
                    )
                    if is_plan_review and (task_report_supplied or n.role not in optional_task_verifiers):
                        completed_verifier_steps += 1
                    break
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
                    if is_plan_review and not n.output_json:
                        n.output_json = prior
                    if n.retries >= n.max_retries:
                        r.status = "halted"
                        event(db, r, n, "escalated", str(exc))
                        _emit_flywheel_alert(db, r, n, str(exc))
                        if is_plan_review:
                            _record_plan_review_contracts(db, r, nodes(db, id))
                        return
                    n.retries += 1
                    event(db, r, n, "retrying", str(exc))
        if is_plan_review:
            finalized = db.execute(
                update(DepartmentRun)
                .where(
                    DepartmentRun.id == id,
                    DepartmentRun.status == "running",
                    DepartmentRun.cancellation_requested.is_(False),
                )
                .values(status="completed")
                .execution_options(synchronize_session=False)
            )
            if finalized.rowcount != 1:
                db.rollback()
                db.refresh(r, attribute_names=["cancellation_requested", "status"])
                if r.cancellation_requested and r.status == "running":
                    honor_plan_review_cancellation()
                return
            r.status = "completed"
        else:
            r.status = "completed"
        if is_plan_review:
            _record_plan_review_contracts(db, r, nodes(db, id))
        if r.blueprint_id == "2027-watchlist-audit":
            signals = list(
                db.scalars(select(WatchlistSignal).order_by(WatchlistSignal.id))
            )
            total_fabric_ms_saved = round(
                sum(
                    float(e.get("fabric_ms_saved", 0.0))
                    for e in (r.events or [])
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
