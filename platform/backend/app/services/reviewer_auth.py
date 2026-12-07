"""Authentication for human review and approval actions."""

import hmac
import json
import re
from collections.abc import Callable

from fastapi import Depends, Header, HTTPException, Request

from ..config import settings

_REVIEWER_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@-]{0,127}$")
_MIN_TOKEN_LENGTH = 32
_ACCESS_TOKEN = re.compile(r"^[\x21-\x7e]{32,512}$")
_ATLAS_CAPABILITIES = frozenset(
    {
        "api.mutate",
        "evidence.read",
        "candidate.read",
        "evidence.submit",
        "evidence.review",
        "candidate.author",
        "candidate.publish",
        "candidate.status.review",
        "agent.read",
        "agent.run",
        "agent.approve",
        "agent.cancel",
        "operations.read",
        "operations.manage",
    }
)


def _access_policy() -> tuple[int, dict[str, dict]] | None:
    """Parse the explicit principal/capability policy, failing closed."""
    raw_policy = settings.atlas_access_policy_json
    if not raw_policy:
        return None
    try:
        policy = json.loads(raw_policy)
        if not isinstance(policy, dict) or set(policy) != {"version", "principals"}:
            raise ValueError("invalid Atlas access policy shape")
        principals = policy["principals"]
        if (
            type(policy["version"]) is not int
            or policy["version"] not in {1, 2}
            or not isinstance(principals, dict)
            or not principals
            or len(principals) > 256
        ):
            raise ValueError("invalid Atlas access policy version or principal count")
        tokens = set()
        for principal_id, entry in principals.items():
            if (
                not isinstance(principal_id, str)
                or not _REVIEWER_ID.fullmatch(principal_id)
                or not isinstance(entry, dict)
                or set(entry) != ({"token", "capabilities"} if policy["version"] == 1 else {"token", "capabilities", "tenant_id"})
                or not isinstance(entry["token"], str)
                or not _ACCESS_TOKEN.fullmatch(entry["token"])
                or not isinstance(entry["capabilities"], list)
                or not entry["capabilities"]
                or any(capability not in _ATLAS_CAPABILITIES for capability in entry["capabilities"])
                or len(set(entry["capabilities"])) != len(entry["capabilities"])
                or (policy["version"] == 2 and (not isinstance(entry["tenant_id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", entry["tenant_id"])))
                or entry["token"] in tokens
            ):
                raise ValueError("invalid Atlas principal entry")
            tokens.add(entry["token"])
        return policy["version"], principals
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(503, "Atlas authorization policy is invalid") from exc


def _authenticate_policy_token(supplied: str, principals: dict[str, dict]) -> str | None:
    actor = None
    for principal_id, entry in principals.items():
        if hmac.compare_digest(supplied, entry["token"]):
            actor = principal_id
    return actor


def atlas_principal_capabilities(principal_id: str) -> frozenset[str] | None:
    """Return configured capabilities, or None when the v1 policy is not enabled."""
    principals = _access_policy()
    if principals is None:
        return None
    entry = principals[1].get(principal_id)
    return frozenset(entry["capabilities"]) if entry else frozenset()


def atlas_principal_tenant(principal_id: str) -> str:
    """Return the configured tenant; v1 credentials belong to legacy."""
    if settings.allow_unauthenticated_reviewer_actions:
        return "legacy"
    policy = _access_policy()
    if policy is None:
        return "legacy"
    version, principals = policy
    entry = principals.get(principal_id)
    if entry is None:
        raise HTTPException(403, "The authenticated principal has no Atlas tenant")
    return entry.get("tenant_id", "legacy") if version == 2 else "legacy"


def authenticated_reviewer(authorization: str | None = Header(default=None)) -> str:
    """Resolve a deployment-provisioned reviewer ID from an opaque bearer token.

    The explicit unauthenticated option is intended for local demos and tests;
    it is disabled by default. A token never appears in an audit record.
    """
    if settings.allow_unauthenticated_reviewer_actions:
        return "local-development-reviewer"

    principals = _access_policy()
    if principals is not None:
        scheme, separator, supplied = (authorization or "").partition(" ")
        if not separator or scheme.lower() != "bearer" or not supplied.strip():
            raise HTTPException(401, "A reviewer bearer token is required", headers={"WWW-Authenticate": "Bearer"})
        supplied = supplied.strip()
        actor = _authenticate_policy_token(supplied, principals[1])
        if actor is None:
            raise HTTPException(401, "Reviewer bearer token is invalid", headers={"WWW-Authenticate": "Bearer"})
        return actor

    raw_mapping = settings.reviewer_tokens_json
    if not raw_mapping:
        raise HTTPException(503, "Reviewer authentication is not configured")
    try:
        mapping = json.loads(raw_mapping)
        if (
            not isinstance(mapping, dict)
            or not mapping
            or len(mapping) > 256
            or any(
                not isinstance(reviewer, str)
                or not _REVIEWER_ID.fullmatch(reviewer)
                or not isinstance(token, str)
                or len(token) < _MIN_TOKEN_LENGTH
                for reviewer, token in mapping.items()
            )
            or len(set(mapping.values())) != len(mapping)
        ):
            raise ValueError("invalid reviewer token map")
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(503, "Reviewer authentication configuration is invalid") from exc

    scheme, separator, supplied = (authorization or "").partition(" ")
    if not separator or scheme.lower() != "bearer" or not supplied.strip():
        raise HTTPException(401, "A reviewer bearer token is required", headers={"WWW-Authenticate": "Bearer"})
    supplied = supplied.strip()
    matched_reviewer = None
    for reviewer, expected in mapping.items():
        if hmac.compare_digest(supplied, expected):
            matched_reviewer = reviewer
    if matched_reviewer is None:
        raise HTTPException(401, "Reviewer bearer token is invalid", headers={"WWW-Authenticate": "Bearer"})
    return matched_reviewer


def require_atlas_capability(capability: str) -> Callable:
    """Return an API dependency that enforces one configured Atlas capability."""
    if capability not in _ATLAS_CAPABILITIES:
        raise ValueError(f"Unknown Atlas capability: {capability}")

    def dependency(
        request: Request,
        actor: str = Depends(authenticated_reviewer),
    ) -> str:
        request.state.authorization_actor = actor
        if settings.allow_unauthenticated_reviewer_actions:
            request.state.authorization = {"decision": "allow", "capability": capability}
            return actor
        try:
            principals = _access_policy()
        except HTTPException:
            request.state.authorization = {"decision": "deny", "capability": capability}
            raise
        if principals is None:
            if capability.startswith("agent."):
                request.state.tenant_id = "legacy"
                request.state.authorization = {"decision": "allow", "capability": capability}
                return actor
            request.state.authorization = {"decision": "deny", "capability": capability}
            raise HTTPException(503, "Atlas capability authorization is not configured")
        version, principal_entries = principals
        entry = principal_entries.get(actor)
        compatible_v1_agent_access = (
            version == 1
            and capability in {"agent.read", "agent.run", "agent.approve"}
            and entry is not None
            and "api.mutate" in entry["capabilities"]
        )
        if entry is None or (capability not in entry["capabilities"] and not compatible_v1_agent_access):
            request.state.authorization = {"decision": "deny", "capability": capability}
            raise HTTPException(403, f"The authenticated principal lacks the required Atlas capability: {capability}")
        request.state.authorization = {"decision": "allow", "capability": capability}
        request.state.tenant_id = entry.get("tenant_id", "legacy") if version == 2 else "legacy"
        return actor

    return dependency
