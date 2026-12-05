"""Shared-secret signatures for Fabric-to-Agent budget envelopes."""

import hashlib
import hmac

from fastapi import HTTPException

from ..config import settings


def _signing_secret() -> bytes:
    secret = settings.fabric_agent_budget_hmac_secret
    if secret is None or len(secret.encode("utf-8")) < 32:
        raise HTTPException(
            503,
            "Fabric-to-Agent budget signing requires FABRIC_AGENT_BUDGET_HMAC_SECRET with at least 32 bytes",
        )
    return secret.encode("utf-8")


def ensure_budget_signing_configured() -> None:
    _signing_secret()


def sign_budget_digest(digest: str) -> str:
    signature = hmac.new(_signing_secret(), digest.encode("ascii"), hashlib.sha256).hexdigest()
    return "hmac-sha256=" + signature


def verify_budget_digest(digest: str, signature: object) -> bool:
    expected = sign_budget_digest(digest)
    return isinstance(signature, str) and hmac.compare_digest(signature, expected)
