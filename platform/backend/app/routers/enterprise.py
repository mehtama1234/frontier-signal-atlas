"""Enterprise Control Plane API router (/api/v1/enterprise)."""
from __future__ import annotations

import hashlib
import json
import secrets
from typing import Any, Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from ..db.enterprise_community_store import (
    PLAN_MONTHLY_QUOTAS,
    canonical_sha256,
    external_gates_status,
    get_connection,
    slugify,
    utc_now_iso,
)

router = APIRouter(prefix="/enterprise", tags=["enterprise"])


class CreateOrgRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    plan: Literal["community", "team", "enterprise"] = "team"
    contact_email: str = Field(..., min_length=5, max_length=200)

    @field_validator("name", "contact_email")
    @classmethod
    def _strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be empty")
        return cleaned

    @field_validator("contact_email")
    @classmethod
    def _basic_email(cls, value: str) -> str:
        if "@" not in value or "." not in value.split("@", 1)[-1]:
            raise ValueError("Must be a valid contact email address")
        return value


class IssueApiKeyRequest(BaseModel):
    label: str = Field(..., min_length=1, max_length=120)
    scopes: list[str] = Field(default_factory=lambda: ["atlas:read", "audit:export"])

    @field_validator("label")
    @classmethod
    def _strip_label(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("label must not be empty")
        return cleaned

    @field_validator("scopes")
    @classmethod
    def _clean_scopes(cls, value: list[str]) -> list[str]:
        cleaned = [s.strip() for s in value if isinstance(s, str) and s.strip()]
        if not cleaned:
            raise ValueError("At least one non-empty scope is required")
        return list(dict.fromkeys(cleaned))


def _row_to_org(row: Any) -> dict[str, Any]:
    return {
        "org_id": row["org_id"],
        "name": row["name"],
        "slug": row["slug"],
        "plan": row["plan"],
        "contact_email": row["contact_email"],
        "monthly_quota": int(row["monthly_quota"]),
        "requests_used": int(row["requests_used"]),
        "created_at": row["created_at"],
    }


def _row_to_key_public(row: Any) -> dict[str, Any]:
    return {
        "key_id": row["key_id"],
        "org_id": row["org_id"],
        "label": row["label"],
        "key_prefix": row["key_prefix"],
        "scopes": json.loads(row["scopes_json"]),
        "status": row["status"],
        "created_at": row["created_at"],
        "revoked_at": row["revoked_at"],
    }


def _require_org(conn: Any, org_id: str) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM enterprise_orgs WHERE org_id = ?", (org_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Organization '{org_id}' not found")
    return _row_to_org(row)


@router.post("/orgs", status_code=201)
def create_org(body: CreateOrgRequest) -> dict[str, Any]:
    org_id = f"org_{uuid4().hex[:12]}"
    base_slug = slugify(body.name)
    monthly_quota = PLAN_MONTHLY_QUOTAS[body.plan]
    created_at = utc_now_iso()

    with get_connection() as conn:
        slug = base_slug
        suffix = 1
        while conn.execute("SELECT 1 FROM enterprise_orgs WHERE slug = ?", (slug,)).fetchone():
            suffix += 1
            slug = f"{base_slug}-{suffix}"

        conn.execute(
            """
            INSERT INTO enterprise_orgs
                (org_id, name, slug, plan, contact_email, monthly_quota, requests_used, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (org_id, body.name, slug, body.plan, body.contact_email, monthly_quota, created_at),
        )
        row = conn.execute("SELECT * FROM enterprise_orgs WHERE org_id = ?", (org_id,)).fetchone()
        return _row_to_org(row)


@router.get("/orgs")
def list_orgs() -> dict[str, Any]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM enterprise_orgs ORDER BY created_at DESC, org_id ASC").fetchall()
        orgs = [_row_to_org(r) for r in rows]
    return {"orgs": orgs, "count": len(orgs)}


@router.post("/orgs/{org_id}/api-keys", status_code=201)
def issue_api_key(org_id: str, body: IssueApiKeyRequest) -> dict[str, Any]:
    key_id = f"key_{uuid4().hex[:12]}"
    plaintext_key = f"fsa_live_{secrets.token_urlsafe(24)}"
    key_prefix = plaintext_key[:12]
    key_hash = hashlib.sha256(plaintext_key.encode("utf-8")).hexdigest()
    created_at = utc_now_iso()

    with get_connection() as conn:
        _require_org(conn, org_id)
        conn.execute(
            """
            INSERT INTO enterprise_api_keys
                (key_id, org_id, label, key_prefix, key_hash, scopes_json, status, created_at, revoked_at)
            VALUES (?, ?, ?, ?, ?, ?, 'active', ?, NULL)
            """,
            (key_id, org_id, body.label, key_prefix, key_hash, json.dumps(body.scopes), created_at),
        )
        conn.execute(
            "UPDATE enterprise_orgs SET requests_used = requests_used + 1 WHERE org_id = ?",
            (org_id,),
        )
        row = conn.execute("SELECT * FROM enterprise_api_keys WHERE key_id = ?", (key_id,)).fetchone()
        record = _row_to_key_public(row)

    # Return plaintext token ONCE in creation response; DB only persists SHA-256 hash + 12-char prefix.
    return {
        **record,
        "api_key": plaintext_key,
        "one_time_notice": "Copy this API key now. Only its SHA-256 hash and 12-character prefix are stored.",
    }


@router.get("/orgs/{org_id}/api-keys")
def list_api_keys(org_id: str) -> dict[str, Any]:
    with get_connection() as conn:
        _require_org(conn, org_id)
        rows = conn.execute(
            """
            SELECT key_id, org_id, label, key_prefix, scopes_json, status, created_at, revoked_at
            FROM enterprise_api_keys
            WHERE org_id = ?
            ORDER BY created_at DESC, key_id ASC
            """,
            (org_id,),
        ).fetchall()
        keys = [_row_to_key_public(r) for r in rows]
    return {"org_id": org_id, "api_keys": keys, "count": len(keys)}


@router.delete("/orgs/{org_id}/api-keys/{key_id}")
def revoke_api_key(org_id: str, key_id: str) -> dict[str, Any]:
    revoked_at = utc_now_iso()
    with get_connection() as conn:
        _require_org(conn, org_id)
        existing = conn.execute(
            "SELECT * FROM enterprise_api_keys WHERE org_id = ? AND key_id = ?",
            (org_id, key_id),
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail=f"API key '{key_id}' not found for org '{org_id}'")
        if existing["status"] != "revoked":
            conn.execute(
                """
                UPDATE enterprise_api_keys
                SET status = 'revoked', revoked_at = ?
                WHERE org_id = ? AND key_id = ?
                """,
                (revoked_at, org_id, key_id),
            )
        row = conn.execute(
            "SELECT * FROM enterprise_api_keys WHERE org_id = ? AND key_id = ?",
            (org_id, key_id),
        ).fetchone()
        return _row_to_key_public(row)


@router.get("/orgs/{org_id}/usage")
def get_org_usage(org_id: str) -> dict[str, Any]:
    with get_connection() as conn:
        org = _require_org(conn, org_id)
        active_key_count = int(
            conn.execute(
                "SELECT COUNT(*) FROM enterprise_api_keys WHERE org_id = ? AND status = 'active'",
                (org_id,),
            ).fetchone()[0]
        )
        total_key_count = int(
            conn.execute(
                "SELECT COUNT(*) FROM enterprise_api_keys WHERE org_id = ?",
                (org_id,),
            ).fetchone()[0]
        )

    monthly_quota = org["monthly_quota"]
    requests_used = org["requests_used"]
    remaining_quota = max(0, monthly_quota - requests_used)

    return {
        "org_id": org["org_id"],
        "slug": org["slug"],
        "plan": org["plan"],
        "monthly_quota": monthly_quota,
        "requests_used": requests_used,
        "remaining_quota": remaining_quota,
        "active_key_count": active_key_count,
        "total_key_count": total_key_count,
        "external_gates": external_gates_status(),
    }


@router.get("/orgs/{org_id}/audit-bundle")
def get_org_audit_bundle(org_id: str) -> dict[str, Any]:
    with get_connection() as conn:
        org = _require_org(conn, org_id)
        key_rows = conn.execute(
            """
            SELECT key_id, label, key_prefix, key_hash, scopes_json, status, created_at, revoked_at
            FROM enterprise_api_keys
            WHERE org_id = ?
            ORDER BY created_at ASC, key_id ASC
            """,
            (org_id,),
        ).fetchall()
        key_inventory = [
            {
                "key_id": r["key_id"],
                "label": r["label"],
                "key_prefix": r["key_prefix"],
                "key_hash_sha256": r["key_hash"],
                "scopes": json.loads(r["scopes_json"]),
                "status": r["status"],
                "created_at": r["created_at"],
                "revoked_at": r["revoked_at"],
            }
            for r in key_rows
        ]
        vote_rows = conn.execute(
            """
            SELECT vote_id, item_id, decision, rationale, created_at
            FROM community_review_votes
            ORDER BY created_at ASC, vote_id ASC
            """
        ).fetchall()
        community_decisions = [
            {
                "vote_id": r["vote_id"],
                "item_id": r["item_id"],
                "decision": r["decision"],
                "rationale": r["rationale"],
                "created_at": r["created_at"],
            }
            for r in vote_rows
        ]

    payload = {
        "schema_version": "1.0.0",
        "organization": org,
        "api_keys": key_inventory,
        "community_review_decisions": community_decisions,
        "external_gates": external_gates_status(),
        "claims_allowed_policy": {
            "quorum_required": 2,
            "reject_must_equal": 0,
            "human_meaning_review_required": True,
        },
    }
    bundle_sha256 = canonical_sha256(payload)
    return {
        "payload": payload,
        "bundle_sha256": bundle_sha256,
        "canonical_encoding": "json-sort-keys-compact-utf8",
    }
