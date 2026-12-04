import json
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException

from app.services.identity import require_principal


def _public_pem(private_key):
    return private_key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def _token(private_key, *, kid=None):
    now = datetime.now(timezone.utc)
    claims = {
        "iss": "https://identity.atlas.test", "aud": "agentos-test",
        "sub": "user:rotation-test", "tenant_id": "tenant:rotation-test",
        "roles": ["operator"], "scopes": ["agent:run"],
        "iat": now, "exp": now + timedelta(minutes=5),
    }
    headers = {"kid": kid} if kid is not None else None
    return jwt.encode(claims, private_key, algorithm="RS256", headers=headers)


def test_signed_identity_accepts_overlapping_key_ids(monkeypatch):
    old_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    new_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setenv("PLATFORM_ENVIRONMENT", "test")
    monkeypatch.setenv("PLATFORM_AUTH_ISSUER", "https://identity.atlas.test")
    monkeypatch.setenv("PLATFORM_AUTH_AUDIENCE", "agentos-test")
    monkeypatch.setenv("PLATFORM_AUTH_PUBLIC_KEYS_JSON", json.dumps({
        "old-2026-12": _public_pem(old_private),
        "new-2026-12": _public_pem(new_private),
    }))
    monkeypatch.delenv("PLATFORM_AUTH_PUBLIC_KEY_PEM", raising=False)

    for key_id, signer in (("old-2026-12", old_private), ("new-2026-12", new_private)):
        principal = require_principal(
            f"Bearer {_token(signer, kid=key_id)}", "agent:run", allowed_roles=("operator",),
        )
        assert principal.subject == "user:rotation-test"
        assert principal.tenant_id == "tenant:rotation-test"


@pytest.mark.parametrize("kid", [None, "retired-2026-11"])
def test_signed_identity_rejects_missing_or_unknown_key_id(monkeypatch, kid):
    signer = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setenv("PLATFORM_ENVIRONMENT", "test")
    monkeypatch.setenv("PLATFORM_AUTH_ISSUER", "https://identity.atlas.test")
    monkeypatch.setenv("PLATFORM_AUTH_AUDIENCE", "agentos-test")
    monkeypatch.setenv("PLATFORM_AUTH_PUBLIC_KEYS_JSON", json.dumps({"active": _public_pem(signer)}))
    monkeypatch.delenv("PLATFORM_AUTH_PUBLIC_KEY_PEM", raising=False)

    with pytest.raises(HTTPException) as error:
        require_principal(f"Bearer {_token(signer, kid=kid)}", "agent:run", allowed_roles=("operator",))
    assert error.value.status_code == 401


def test_signed_identity_rejects_invalid_key_set_configuration(monkeypatch):
    monkeypatch.setenv("PLATFORM_ENVIRONMENT", "test")
    monkeypatch.setenv("PLATFORM_AUTH_ISSUER", "https://identity.atlas.test")
    monkeypatch.setenv("PLATFORM_AUTH_AUDIENCE", "agentos-test")
    monkeypatch.setenv("PLATFORM_AUTH_PUBLIC_KEYS_JSON", json.dumps({" ": "not-a-key"}))
    monkeypatch.delenv("PLATFORM_AUTH_PUBLIC_KEY_PEM", raising=False)

    with pytest.raises(HTTPException) as error:
        require_principal("Bearer invalid", "agent:run", allowed_roles=("operator",))
    assert error.value.status_code == 503
