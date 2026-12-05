"""Authentication for human review and approval actions."""

import hmac
import json
import re

from fastapi import Header, HTTPException

from ..config import settings

_REVIEWER_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@-]{0,127}$")
_MIN_TOKEN_LENGTH = 32


def authenticated_reviewer(authorization: str | None = Header(default=None)) -> str:
    """Resolve a deployment-provisioned reviewer ID from an opaque bearer token.

    The explicit unauthenticated option is intended for local demos and tests;
    it is disabled by default. A token never appears in an audit record.
    """
    if settings.allow_unauthenticated_reviewer_actions:
        return "local-development-reviewer"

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
