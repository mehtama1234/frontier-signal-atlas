"""Verify per-case challenge-bound claims from explicitly trusted target endpoints."""
from __future__ import annotations

import json
import hashlib
import os
import re
from datetime import datetime, timezone
from typing import Any

import jwt

TARGET_ATTESTATION_AUDIENCE = "signal-desk-target-response-v1"
TARGET_ATTESTATION_TYPE = "signal-desk.target-response"
TARGET_ATTESTATION_VERSION = 1
TARGET_ATTESTATION_CLAIM_KEYS = frozenset({
    "attestation_type", "attestation_version", "iss", "sub", "aud", "iat", "exp",
    "challenge", "case_id", "request_sha256", "completion_sha256", "run_ref",
    "target_origin", "model_id",
})
MAX_TOKEN_LENGTH = 8192
MAX_CLOCK_SKEW_SECONDS = 60
MAX_ATTESTATION_LIFETIME_SECONDS = 300
MAX_RUN_AGE_SECONDS = 60
MAX_TARGET_KEY_VALIDITY_SECONDS = 365 * 24 * 60 * 60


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
                or isinstance(entry.get("not_before"), bool) or not isinstance(entry.get("not_before"), int)
                or isinstance(entry.get("not_after"), bool) or not isinstance(entry.get("not_after"), int)
                or entry["not_after"] <= entry["not_before"]
                or entry["not_after"] - entry["not_before"] > MAX_TARGET_KEY_VALIDITY_SECONDS):
            raise TargetAttestationError("Target attestation trust configuration entry is invalid")
    return trust


def verify_target_response_attestations(report: dict, *, run_ref: str, run_created_at: str) -> dict[str, Any]:
    """Verify all signed per-case responses, or return an explicit unattested result.

    This verifies possession of an operator-trusted endpoint key for the declared
    target/model labels. It does not establish model weights, hardware identity,
    evaluator identity, or task-quality evidence class.
    """
    results = report.get("results")
    if not isinstance(results, list) or not results:
        raise TargetAttestationError("Target attestation requires a non-empty result list")
    tokens = [item.get("target_attestation") for item in results if isinstance(item, dict)]
    if len(tokens) != len(results):
        raise TargetAttestationError("Target attestation result entries must be objects")
    if not any(token is not None for token in tokens):
        return {"verified": False, "reason": "Target runtime supplied no signed per-case attestations."}
    if any(not isinstance(token, str) or not token for token in tokens):
        raise TargetAttestationError("Target attestations must be present for every result when any are supplied")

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
    for result, token in zip(results, tokens, strict=True):
        if len(token) > MAX_TOKEN_LENGTH:
            raise TargetAttestationError("Target attestation token exceeds the 8 KB limit")
        if (not isinstance(result.get("request_sha256"), str)
                or re.fullmatch(r"[a-f0-9]{64}", result["request_sha256"]) is None
                or not isinstance(result.get("output_sha256"), str)
                or re.fullmatch(r"[a-f0-9]{64}", result["output_sha256"]) is None):
            raise TargetAttestationError("Attested result requires request and output SHA-256 values")
        try:
            header = jwt.get_unverified_header(token)
        except jwt.PyJWTError as exc:
            raise TargetAttestationError("Target attestation token header is invalid") from exc
        kid = header.get("kid")
        if header.get("alg") != "RS256" or not isinstance(kid, str) or kid not in trust:
            raise TargetAttestationError("Target attestation algorithm or key ID is unsupported")
        entry = trust[kid]
        if (entry["target_id"] != target_id or target_origin not in entry["allowed_origins"]
                or model_id not in entry["allowed_model_ids"]):
            raise TargetAttestationError("Target report does not match the configured target key policy")
        try:
            claims = jwt.decode(
                token, entry["public_key_pem"], algorithms=["RS256"],
                issuer=entry["target_id"], audience=TARGET_ATTESTATION_AUDIENCE,
                options={"require": [
                    "iss", "aud", "sub", "iat", "exp", "challenge", "case_id",
                    "request_sha256", "completion_sha256", "run_ref", "target_origin", "model_id",
                    "attestation_type", "attestation_version",
                ], "verify_exp": False, "verify_iat": False},
            )
        except (jwt.PyJWTError, TypeError, ValueError) as exc:
            raise TargetAttestationError("Target attestation signature or claims are invalid") from exc
        if set(claims) != TARGET_ATTESTATION_CLAIM_KEYS:
            raise TargetAttestationError("Target attestation claims do not match the v1 contract")
        issued_at, expires_at = claims.get("iat"), claims.get("exp")
        if (issued_at < entry["not_before"] or expires_at > entry["not_after"]):
            raise TargetAttestationError("Target attestation is outside the configured target-key validity interval")
        if (isinstance(issued_at, bool) or not isinstance(issued_at, (int, float))
                or isinstance(expires_at, bool) or not isinstance(expires_at, (int, float))
                or issued_at > run_epoch + MAX_CLOCK_SKEW_SECONDS
                or issued_at < run_epoch - MAX_RUN_AGE_SECONDS
                or expires_at <= issued_at or expires_at - issued_at > MAX_ATTESTATION_LIFETIME_SECONDS):
            raise TargetAttestationError("Target attestation time window is invalid for this ExperimentRun")
        expected = {
            "attestation_type": TARGET_ATTESTATION_TYPE,
            "attestation_version": TARGET_ATTESTATION_VERSION,
            "iss": target_id, "sub": target_id, "challenge": challenge,
            "run_ref": run_ref,
            "case_id": result.get("case_id"), "request_sha256": result["request_sha256"],
            "completion_sha256": result["output_sha256"], "target_origin": target_origin,
            "model_id": model_id,
        }
        if any(claims.get(name) != value for name, value in expected.items()):
            raise TargetAttestationError("Target attestation does not match its report case, challenge, or target")
        verified_kids.add(kid)
    return {
        "verified": True,
        "target_id": target_id,
        "target_origin": target_origin,
        "model_id": model_id,
        "case_count": len(results),
        "key_ids": sorted(verified_kids),
        "challenge_sha256": hashlib.sha256(challenge.encode("utf-8")).hexdigest(),
        "meaning": "trusted target endpoint key answered this run challenge for each pinned request and completion hash; model weights and hardware remain unverified",
    }
