"""Fail-closed identity and scope checks for AgentOS run operations."""
from __future__ import annotations

import os
from dataclasses import dataclass

import jwt
from fastapi import HTTPException


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: str
    issuer: str
    audience: str
    roles: tuple[str, ...]
    scopes: tuple[str, ...]


def require_principal(
    authorization: str | None,
    required_scope: str,
    *,
    allowed_roles: tuple[str, ...],
) -> Principal:
    profile = os.environ.get("PLATFORM_ENVIRONMENT", "production").casefold()
    if profile not in {"local", "test"}:
        raise HTTPException(503, "AgentOS run operations are disabled outside explicit local or test profiles")
    if profile == "local" and os.environ.get("PLATFORM_AUTH_LOCAL_FIXTURE") == "true":
        return Principal(
            subject="local-reviewer-fixture" if required_scope == "agent:approve" else "local-fixture",
            tenant_id="local-fixture",
            issuer="local-only", audience="agentos-local",
            roles=allowed_roles, scopes=(required_scope,),
        )

    issuer = os.environ.get("PLATFORM_AUTH_ISSUER")
    audience = os.environ.get("PLATFORM_AUTH_AUDIENCE")
    public_key = os.environ.get("PLATFORM_AUTH_PUBLIC_KEY_PEM")
    if not issuer or not audience or not public_key:
        raise HTTPException(503, "Signed identity verification is not configured; AgentOS run operations are disabled")
    scheme, separator, token = (authorization or "").partition(" ")
    if not separator or scheme.casefold() != "bearer" or not token.strip():
        raise HTTPException(401, "A valid signed bearer token is required")
    try:
        claims = jwt.decode(
            token.strip(), public_key, algorithms=["RS256"], issuer=issuer, audience=audience,
            options={"require": ["iss", "aud", "sub", "exp", "tenant_id", "scopes", "roles"]},
        )
    except (jwt.PyJWTError, TypeError, ValueError) as exc:
        raise HTTPException(401, "Bearer token signature or required claims are invalid") from exc

    subject, tenant_id = claims.get("sub"), claims.get("tenant_id")
    scopes, roles = claims.get("scopes"), claims.get("roles")
    if (
        not isinstance(subject, str) or not subject.strip() or len(subject) > 200
        or not isinstance(tenant_id, str) or not tenant_id.strip() or len(tenant_id) > 200
        or not isinstance(scopes, list) or any(not isinstance(value, str) for value in scopes)
        or not isinstance(roles, list) or any(not isinstance(value, str) for value in roles)
    ):
        raise HTTPException(401, "Bearer token identity or authorization claims are invalid")
    if required_scope not in scopes:
        raise HTTPException(403, f"Required scope is missing: {required_scope}")
    if not set(allowed_roles).intersection(roles):
        raise HTTPException(403, "Required role is missing")
    return Principal(
        subject=subject, tenant_id=tenant_id, issuer=issuer, audience=audience,
        roles=tuple(sorted(set(roles))), scopes=tuple(sorted(set(scopes))),
    )
