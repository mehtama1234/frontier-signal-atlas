"""Verify per-case challenge-bound claims from explicitly trusted target endpoints."""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from typing import Any

import jwt

TARGET_ATTESTATION_TYPE = "signal-desk.target-response"
TARGET_ATTESTATION_AUDIENCES = {1: "signal-desk-target-response-v1", 2: "signal-desk-target-response-v2", 3: "signal-desk-target-response-v3"}
TARGET_ATTESTATION_CLAIM_KEYS = {
    1: frozenset({
        "attestation_type", "attestation_version", "iss", "sub", "aud", "iat", "exp",
        "challenge", "case_id", "request_sha256", "completion_sha256", "run_ref",
        "target_origin", "model_id",
    }),
    2: frozenset({
        "attestation_type", "attestation_version", "iss", "sub", "aud", "iat", "exp",
        "challenge", "case_id", "request_sha256", "completion_sha256", "run_ref",
        "target_origin", "model_id", "model_artifact_sha256", "runtime_build_sha256",
        "model_manifest_sha256",
    }),
    3: frozenset({
        "attestation_type", "attestation_version", "iss", "sub", "aud", "iat", "exp",
        "challenge", "case_id", "request_sha256", "completion_sha256", "run_ref",
        "target_origin", "router_id", "route_plan_sha256", "selected_candidate_id",
        "model_id", "model_artifact_sha256", "runtime_build_sha256", "model_manifest_sha256",
    }),
}
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
MAX_TOKEN_LENGTH = 8192
MAX_CLOCK_SKEW_SECONDS = 60
MAX_ATTESTATION_LIFETIME_SECONDS = 300
MAX_RUN_AGE_SECONDS = 60
MAX_TARGET_KEY_VALIDITY_SECONDS = 365 * 24 * 60 * 60
MODEL_MANIFEST_BINDING_KEYS = frozenset({"model_id", "model_artifact_sha256", "runtime_build_sha256", "model_manifest_sha256"})
ROUTE_MANIFEST_BINDING_KEYS = MODEL_MANIFEST_BINDING_KEYS | frozenset({"selected_candidate_id", "route_plan_sha256"})


class TargetAttestationError(ValueError):
    """A present target attestation is invalid or cannot be trusted."""


def _load_trust() -> dict[str, dict[str, Any]]:
    raw = os.environ.get("ATLAS_TARGET_ATTESTATION_TRUST_JSON")
    if not raw:
        raise TargetAttestationError("Target attestations were supplied but target trust is not configured")
    try:
        trust = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise TargetAttestationError("Target attestation trust configuration is invalid") from exc
    if not isinstance(trust, dict) or not trust:
        raise TargetAttestationError("Target attestation trust configuration must be a non-empty key map")
    for kid, entry in trust.items():
        if (not isinstance(kid, str) or not kid.strip() or len(kid) > 128 or not isinstance(entry, dict)
                or not isinstance(entry.get("public_key_pem"), str) or not entry["public_key_pem"].strip()
                or not isinstance(entry.get("target_id"), str) or not entry["target_id"].strip()
                or not isinstance(entry.get("allowed_origins"), list) or not entry["allowed_origins"]
                or any(not isinstance(origin, str) or not origin.strip() for origin in entry["allowed_origins"])
                or not isinstance(entry.get("allowed_model_ids"), list) or not entry["allowed_model_ids"]
                or any(not isinstance(model, str) or not model.strip() for model in entry["allowed_model_ids"])
                or not isinstance(entry.get("allowed_tenant_ids"), list) or not entry["allowed_tenant_ids"]
                or any(not isinstance(tenant, str) or not tenant.strip() for tenant in entry["allowed_tenant_ids"])
                or isinstance(entry.get("not_before"), bool) or not isinstance(entry.get("not_before"), int)
                or isinstance(entry.get("not_after"), bool) or not isinstance(entry.get("not_after"), int)
                or entry["not_after"] <= entry["not_before"]
                or entry["not_after"] - entry["not_before"] > MAX_TARGET_KEY_VALIDITY_SECONDS):
            raise TargetAttestationError("Target attestation trust configuration entry is invalid")
        allowlist = entry.get("model_manifest_allowlist", [])
        if (not isinstance(allowlist, list)
                or any(not isinstance(binding, dict) or set(binding) not in (MODEL_MANIFEST_BINDING_KEYS, ROUTE_MANIFEST_BINDING_KEYS)
                       or not isinstance(binding.get("model_id"), str) or not binding["model_id"].strip()
                       or any(not isinstance(binding.get(name), str) or SHA256_RE.fullmatch(binding[name]) is None
                              for name in ("model_artifact_sha256", "runtime_build_sha256", "model_manifest_sha256", *( ["route_plan_sha256"] if "route_plan_sha256" in binding else [])))
                       or ("selected_candidate_id" in binding and (not isinstance(binding["selected_candidate_id"], str) or not binding["selected_candidate_id"].strip()))
                       for binding in allowlist)):
            raise TargetAttestationError("Target model-manifest allowlist is invalid")
    return trust


def _claim_version(token: str) -> int:
    try:
        jwt.get_unverified_header(token)
    except jwt.PyJWTError as exc:
        raise TargetAttestationError("Target attestation token header is invalid") from exc
    try:
        unverified = jwt.decode(
            token, algorithms=["RS256"],
            options={"verify_signature": False, "verify_exp": False, "verify_iat": False},
        )
    except jwt.PyJWTError as exc:
        raise TargetAttestationError("Target attestation token claims are invalid") from exc
    version = unverified.get("attestation_version")
    if isinstance(version, bool) or version not in TARGET_ATTESTATION_AUDIENCES:
        raise TargetAttestationError("Target attestation version is unsupported")
    return version


def _manifest_result(*, verified: bool, reason: str | None = None, **claims: Any) -> dict[str, Any]:
    result: dict[str, Any] = {
        "verified": verified,
        "meaning": "the trusted endpoint key signed the configured model/runtime manifest digests and any route-selection claims; this is not independent proof of active device weights or hardware",
    }
    if reason:
        result["reason"] = reason
    result.update(claims)
    return result


def verify_target_response_attestations(
    report: dict, *, run_ref: str, run_created_at: str, tenant_id: str | None,
) -> dict[str, Any]:
    """Verify all signed per-case responses or return an explicit unattested result.

    V1 verifies endpoint-key possession for target/model labels. V2 can additionally
    verify one model/runtime manifest. V3 can verify multiple route candidates under
    one route-plan hash. Signatures and allowlists do not prove hardware identity or
    independently inspect active tensors.
    """
    results = report.get("results")
    if not isinstance(results, list) or not results:
        raise TargetAttestationError("Target attestation requires a non-empty result list")
    tokens = [item.get("target_attestation") for item in results if isinstance(item, dict)]
    if len(tokens) != len(results):
        raise TargetAttestationError("Target attestation result entries must be objects")
    if not any(token is not None for token in tokens):
        return {
            "verified": False,
            "reason": "Target runtime supplied no signed per-case attestations.",
            "model_manifest_attestation": _manifest_result(verified=False, reason="No signed target manifest claim was supplied."),
        }
    if not isinstance(tenant_id, str) or not tenant_id.strip():
        raise TargetAttestationError("A trusted Atlas tenant context is required for target-attestation verification")
    if any(not isinstance(token, str) or not token for token in tokens):
        raise TargetAttestationError("Target attestations must be present for every result when any are supplied")
    versions = {_claim_version(token) for token in tokens}
    if len(versions) != 1:
        raise TargetAttestationError("Target response attestations must use one protocol version per run")
    version = versions.pop()

    challenge = report.get("target_challenge")
    target_id, target_origin, model_id = report.get("target_id"), report.get("target_origin"), report.get("model_id")
    if not isinstance(challenge, str) or not 32 <= len(challenge) <= 200:
        raise TargetAttestationError("Target attestation challenge is missing or malformed")
    if not all(isinstance(value, str) and value.strip() for value in (target_id, target_origin, model_id)):
        raise TargetAttestationError("Attested target ID, origin, and model ID are required")
    try:
        run_time = datetime.fromisoformat(run_created_at.replace("Z", "+00:00"))
        if run_time.tzinfo is None:
            raise ValueError
        run_epoch = run_time.astimezone(timezone.utc).timestamp()
    except (AttributeError, TypeError, ValueError) as exc:
        raise TargetAttestationError("ExperimentRun creation time is invalid for target attestation") from exc

    trust = _load_trust()
    verified_kids: set[str] = set()
    manifest_bindings: set[tuple[str, ...]] = set()
    route_plan_hashes: set[str] = set()
    candidate_bindings: dict[str, tuple[str, ...]] = {}
    for result, token in zip(results, tokens, strict=True):
        if len(token) > MAX_TOKEN_LENGTH:
            raise TargetAttestationError("Target attestation token exceeds the 8 KB limit")
        if (not isinstance(result.get("request_sha256"), str)
                or SHA256_RE.fullmatch(result["request_sha256"]) is None
                or not isinstance(result.get("output_sha256"), str)
                or SHA256_RE.fullmatch(result["output_sha256"]) is None):
            raise TargetAttestationError("Attested result requires request and output SHA-256 values")
        try:
            header = jwt.get_unverified_header(token)
        except jwt.PyJWTError as exc:
            raise TargetAttestationError("Target attestation token header is invalid") from exc
        kid = header.get("kid")
        if header.get("alg") != "RS256" or not isinstance(kid, str) or kid not in trust:
            raise TargetAttestationError("Target attestation algorithm or key ID is unsupported")
        entry = trust[kid]
        if (tenant_id not in entry["allowed_tenant_ids"]
                or entry["target_id"] != target_id or target_origin not in entry["allowed_origins"]
                or model_id not in entry["allowed_model_ids"]):
            raise TargetAttestationError("Target report does not match the configured tenant and target key policy")
        try:
            claims = jwt.decode(
                token, entry["public_key_pem"], algorithms=["RS256"],
                issuer=entry["target_id"], audience=TARGET_ATTESTATION_AUDIENCES[version],
                options={"require": [
                    "iss", "aud", "sub", "iat", "exp", "challenge", "case_id",
                    "request_sha256", "completion_sha256", "run_ref", "target_origin",
                    "attestation_type", "attestation_version",
                    *(["model_artifact_sha256", "runtime_build_sha256", "model_manifest_sha256"] if version == 2 else []),
                    *(["router_id", "route_plan_sha256", "selected_candidate_id", "model_id", "model_artifact_sha256", "runtime_build_sha256", "model_manifest_sha256"] if version == 3 else ["model_id"]),
                ], "verify_exp": False, "verify_iat": False},
            )
        except (jwt.PyJWTError, TypeError, ValueError) as exc:
            raise TargetAttestationError("Target attestation signature or claims are invalid") from exc
        if set(claims) != TARGET_ATTESTATION_CLAIM_KEYS[version]:
            raise TargetAttestationError(f"Target attestation claims do not match the v{version} contract")
        issued_at, expires_at = claims.get("iat"), claims.get("exp")
        if (isinstance(issued_at, bool) or not isinstance(issued_at, (int, float))
                or isinstance(expires_at, bool) or not isinstance(expires_at, (int, float))):
            raise TargetAttestationError("Target attestation times must be numeric")
        if issued_at < entry["not_before"] or expires_at > entry["not_after"]:
            raise TargetAttestationError("Target attestation is outside the configured target-key validity interval")
        if (issued_at > run_epoch + MAX_CLOCK_SKEW_SECONDS
                or issued_at < run_epoch - MAX_RUN_AGE_SECONDS
                or expires_at <= issued_at or expires_at - issued_at > MAX_ATTESTATION_LIFETIME_SECONDS):
            raise TargetAttestationError("Target attestation time window is invalid for this ExperimentRun")
        expected = {
            "attestation_type": TARGET_ATTESTATION_TYPE,
            "attestation_version": version,
            "iss": target_id, "sub": target_id, "challenge": challenge,
            "run_ref": run_ref,
            "case_id": result.get("case_id"), "request_sha256": result["request_sha256"],
            "completion_sha256": result["output_sha256"], "target_origin": target_origin,
        }
        if version == 3:
            expected["router_id"] = model_id
        else:
            expected["model_id"] = model_id
        if any(claims.get(name) != value for name, value in expected.items()):
            raise TargetAttestationError("Target attestation does not match its report case, challenge, or target")
        if version in (2, 3):
            manifest = {name: claims[name] for name in (ROUTE_MANIFEST_BINDING_KEYS if version == 3 else MODEL_MANIFEST_BINDING_KEYS)}
            if any(not isinstance(value, str) or SHA256_RE.fullmatch(value) is None
                   for name, value in manifest.items() if name not in ("model_id", "selected_candidate_id")):
                raise TargetAttestationError("Target model/runtime manifest claims must be SHA-256 digests")
            if manifest not in entry.get("model_manifest_allowlist", []):
                raise TargetAttestationError("Target model/runtime manifest is not in the configured key allowlist")
            if version == 3:
                if manifest["model_id"] not in entry["allowed_model_ids"]:
                    raise TargetAttestationError("Selected model ID is not allowed by the target key policy")
                route_plan_hashes.add(manifest["route_plan_sha256"])
                binding = tuple(manifest[name] for name in ("model_id", "model_artifact_sha256", "runtime_build_sha256", "model_manifest_sha256"))
                candidate_id = manifest["selected_candidate_id"]
                if candidate_id in candidate_bindings and candidate_bindings[candidate_id] != binding:
                    raise TargetAttestationError("A selected candidate changed its model/runtime manifest during the evaluation run")
                candidate_bindings[candidate_id] = binding
                manifest_bindings.add((candidate_id, *binding))
            else:
                manifest_bindings.add((manifest["model_id"], manifest["model_artifact_sha256"],
                                       manifest["runtime_build_sha256"], manifest["model_manifest_sha256"]))
        verified_kids.add(kid)
    if version == 2 and len(manifest_bindings) != 1:
        raise TargetAttestationError("Target model/runtime manifest changed during the evaluation run")
    if version == 3 and len(route_plan_hashes) != 1:
        raise TargetAttestationError("Target route plan changed during the evaluation run")

    result = {
        "verified": True,
        "protocol_version": version,
        "trust_tenant_id": tenant_id,
        "trust_scope": "operator-managed target key policy for the authenticated Atlas DepartmentRun tenant",
        "target_id": target_id,
        "target_origin": target_origin,
        "model_id": model_id,
        "case_count": len(results),
        "key_ids": sorted(verified_kids),
        "challenge_sha256": hashlib.sha256(challenge.encode("utf-8")).hexdigest(),
        "meaning": "trusted target endpoint key answered this run challenge for each pinned request and completion hash; hardware identity and independent task-quality evidence remain unverified",
        "model_manifest_attestation": _manifest_result(verified=False, reason="Protocol v1 carries no model/runtime manifest claim."),
    }
    if version == 2:
        model_id_claim, artifact_sha, runtime_sha, manifest_sha = next(iter(manifest_bindings))
        result["model_manifest_attestation"] = _manifest_result(
            verified=True,
            model_id=model_id_claim,
            model_artifact_sha256=artifact_sha,
            runtime_build_sha256=runtime_sha,
            model_manifest_sha256=manifest_sha,
            key_ids=sorted(verified_kids),
            verification_basis="target endpoint signature plus exact operator-managed model/runtime manifest allowlist",
        )
    elif version == 3:
        candidate_manifests = [
            {"selected_candidate_id": item[0], "model_id": item[1], "model_artifact_sha256": item[2], "runtime_build_sha256": item[3], "model_manifest_sha256": item[4]}
            for item in sorted(manifest_bindings)
        ]
        route_plan_sha = next(iter(route_plan_hashes))
        result["route_plan_sha256"] = route_plan_sha
        result["candidate_manifests"] = candidate_manifests
        result["model_manifest_attestation"] = _manifest_result(
            verified=True, route_plan_sha256=route_plan_sha, candidate_manifests=candidate_manifests,
            key_ids=sorted(verified_kids),
            verification_basis="target endpoint signatures plus exact operator-managed candidate/route-plan manifest allowlists",
        )
    return result
