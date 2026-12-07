"""Verify and normalize a RooflineOS task-evaluation ExperimentRun import."""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from typing import Any

import jwt

from .target_attestation import TargetAttestationError, verify_target_response_attestations


class RooflineTaskEvaluationError(ValueError):
    """The supplied RooflineOS evaluation is incomplete or unverifiable."""


def _digest(value: dict[str, Any]) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def verify_rooflineos_task_evaluation(
    run: dict[str, Any], *, mission: dict[str, Any], plan: dict[str, Any], tenant_id: str,
) -> dict[str, Any]:
    """Verify the producer signature, report digest, and any supplied target signatures.

    The RooflineOS signature binds an immutable report to its mission, plan, run,
    candidate, and declared report origin. It does not turn operator-supplied
    scores into independently reviewed claims or prove hardware identity.
    """
    if (run.get("contract_type") != "ExperimentRun"
            or run.get("producer", {}).get("system") != "rooflineos"
            or run.get("mission_ref") != mission.get("id")
            or run.get("plan_ref") != plan.get("id")):
        raise RooflineTaskEvaluationError("Task evaluation must be a RooflineOS ExperimentRun for this MissionSpec and PlanBundle")
    extension = run.get("extensions", {}).get("rooflineos")
    if not isinstance(extension, dict):
        raise RooflineTaskEvaluationError("RooflineOS task-evaluation extension is missing")
    report = extension.get("operator_report")
    if not isinstance(report, dict) or not isinstance(report.get("results"), list) or not report["results"]:
        raise RooflineTaskEvaluationError("RooflineOS task report is missing its per-case results")
    workload = mission.get("workload", {})
    profile = workload.get("profile", {}) if isinstance(workload, dict) else {}
    if (extension.get("task_evaluation_ref") != workload.get("task_evaluation_ref")
            or extension.get("suite_sha256") != profile.get("task_evaluation_sha256")
            or extension.get("case_count") != len(report["results"])):
        raise RooflineTaskEvaluationError("RooflineOS task report does not match the mission's pinned task suite")
    artifacts = run.get("artifacts")
    if not isinstance(artifacts, list) or len(artifacts) != 1 or artifacts[0].get("sha256") != _digest(report):
        raise RooflineTaskEvaluationError("RooflineOS report artifact digest does not match the supplied report")
    artifact_sha256 = _digest(report)
    attestation = extension.get("report_attestation")
    raw_keys = os.environ.get("ROOFLINEOS_REPORT_PUBLIC_KEYS_JSON")
    if not isinstance(attestation, str) or not raw_keys:
        raise RooflineTaskEvaluationError("A configured RooflineOS report signature is required for task-evaluation import")
    try:
        keys = json.loads(raw_keys)
        header = jwt.get_unverified_header(attestation)
        key_id = header.get("kid")
        if not isinstance(keys, dict) or not isinstance(key_id, str) or key_id not in keys:
            raise ValueError("unknown RooflineOS report signing key")
        issuer = os.environ.get("ROOFLINEOS_REPORT_ISSUER")
        audience = os.environ.get("ROOFLINEOS_REPORT_AUDIENCE")
        if not issuer or not audience:
            raise ValueError("RooflineOS report issuer and audience are not configured")
        claims = jwt.decode(
            attestation, keys[key_id], algorithms=["RS256"], issuer=issuer, audience=audience,
            options={"require": ["iss", "aud", "sub", "iat", "report_sha256", "mission_ref", "plan_ref", "run_ref", "candidate_id", "report_origin"]},
            leeway=60,
        )
        created_at = datetime.fromisoformat(str(run.get("created_at", "")).replace("Z", "+00:00"))
        if created_at.tzinfo is None:
            raise ValueError("naive ExperimentRun timestamp")
        issued_at = claims.get("iat")
        if isinstance(issued_at, bool) or not isinstance(issued_at, (int, float)):
            raise ValueError("invalid report signature timestamp")
        if abs(issued_at - created_at.astimezone(timezone.utc).timestamp()) > 300:
            raise ValueError("report signature is not bound to the ExperimentRun creation time")
        expected = {
            "sub": "service:rooflineos-task-evaluator",
            "report_sha256": artifact_sha256,
            "mission_ref": mission["id"],
            "plan_ref": plan["id"],
            "run_ref": run["id"],
            "candidate_id": extension.get("candidate_id"),
            "report_origin": extension.get("report_origin"),
        }
        if set(claims) != {"iss", "aud", "sub", "iat", "report_sha256", "mission_ref", "plan_ref", "run_ref", "candidate_id", "report_origin"}:
            raise ValueError("unexpected RooflineOS report signature claims")
        if any(claims.get(name) != value for name, value in expected.items()):
            raise ValueError("RooflineOS report signature does not match the source run")
    except (jwt.PyJWTError, TypeError, ValueError, KeyError) as exc:
        raise RooflineTaskEvaluationError("RooflineOS task-evaluation report signature is invalid") from exc

    try:
        target_attestation = verify_target_response_attestations(
            report, run_ref=run["id"], run_created_at=run["created_at"], tenant_id=tenant_id,
        )
    except TargetAttestationError as exc:
        raise RooflineTaskEvaluationError("RooflineOS target-response signatures failed Atlas verification") from exc
    quality = next((item for item in run.get("observations", []) if item.get("metric") == "task_quality"), None)
    if (not isinstance(quality, dict) or quality.get("availability") != "available"
            or isinstance(quality.get("value"), bool) or not isinstance(quality.get("value"), (int, float))
            or not 0 <= quality["value"] <= 1):
        raise RooflineTaskEvaluationError("Task evaluation has no bounded task-quality observation")
    return {
        "experiment_run_ref": run["id"],
        "experiment_run_sha256": _digest(run),
        "report_sha256": artifact_sha256,
        "report_signature_verified": True,
        "report_signing_key_id": key_id,
        "report_origin": claims["report_origin"],
        "task_evaluation_ref": extension.get("task_evaluation_ref"),
        "suite_sha256": extension.get("suite_sha256"),
        "evaluator_revision": extension.get("evaluator_revision"),
        "task_quality": quality,
        "latency_summary": extension.get("latency_summary"),
        "target_attestation": target_attestation,
        "claims_allowed": False,
        "execution_authorized": False,
    }
