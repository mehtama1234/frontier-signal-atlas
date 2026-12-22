"""Dedicated SQLite persistence layer for Enterprise Control Plane & Community Review Portal.

Uses WAL journaling and busy_timeout=5000, auto-creating tables on initialization so
both fresh deployments and isolated pytest runs work out of the box.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_DB_PATH = REPO_ROOT / "data" / "enterprise_community.db"

PLAN_MONTHLY_QUOTAS: dict[str, int] = {
    "community": 10_000,
    "team": 250_000,
    "enterprise": 5_000_000,
}

QUORUM_REQUIRED = 2


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get_db_path() -> Path:
    override = os.environ.get("ENTERPRISE_COMMUNITY_DB_PATH", "").strip()
    if override:
        return Path(override)
    return DEFAULT_DB_PATH


def slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return base or "org"


def external_gates_status() -> list[dict[str, Any]]:
    """Return honest external readiness gate statuses (never faked)."""
    return [
        {
            "gate_id": "gate_1_gpu_hardware_evidence",
            "name": "Gate 1: External GPU Hardware Evidence",
            "status": "pending_external",
            "verified": False,
            "detail": (
                "Awaiting signed H100/B200 hardware telemetry bundle upload and "
                "independent SHA-256 verification."
            ),
        },
        {
            "gate_id": "gate_2_oidc_sso_identity",
            "name": "Gate 2: Enterprise OIDC / SSO Identity",
            "status": "pending_external",
            "verified": False,
            "detail": (
                "Awaiting production OIDC_ISSUER and OIDC_JWKS_URL provisioning "
                "from customer identity provider."
            ),
        },
        {
            "gate_id": "gate_3_human_meaning_review",
            "name": "Gate 3: Human Blind Meaning Review Quorum",
            "status": "pending_external",
            "verified": False,
            "detail": (
                "Awaiting independent human blind review quorum "
                "(accept >= 2 distinct reviewers and reject == 0 per packet)."
            ),
        },
    ]


def _init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS enterprise_orgs (
            org_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            slug TEXT NOT NULL UNIQUE,
            plan TEXT NOT NULL CHECK (plan IN ('community', 'team', 'enterprise')),
            contact_email TEXT NOT NULL,
            monthly_quota INTEGER NOT NULL,
            requests_used INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS enterprise_api_keys (
            key_id TEXT PRIMARY KEY,
            org_id TEXT NOT NULL REFERENCES enterprise_orgs(org_id),
            label TEXT NOT NULL,
            key_prefix TEXT NOT NULL,
            key_hash TEXT NOT NULL,
            scopes_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'revoked')),
            created_at TEXT NOT NULL,
            revoked_at TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_enterprise_api_keys_org
            ON enterprise_api_keys(org_id);

        CREATE TABLE IF NOT EXISTS community_disproofs (
            disproof_id TEXT PRIMARY KEY,
            topic_slug TEXT NOT NULL,
            title TEXT NOT NULL,
            claim_challenged TEXT NOT NULL,
            disproof_observation TEXT NOT NULL,
            source_url TEXT NOT NULL,
            source_sha256 TEXT NOT NULL,
            submitted_by TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued_for_review',
            created_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_community_disproofs_topic
            ON community_disproofs(topic_slug);

        CREATE TABLE IF NOT EXISTS community_review_votes (
            vote_id TEXT PRIMARY KEY,
            item_id TEXT NOT NULL,
            reviewer_id TEXT NOT NULL,
            decision TEXT NOT NULL CHECK (decision IN ('accept', 'revise', 'reject')),
            rationale TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(item_id, reviewer_id)
        );

        CREATE INDEX IF NOT EXISTS idx_community_review_votes_item
            ON community_review_votes(item_id);
        """
    )


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=5.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA busy_timeout=5000;")
        conn.execute("PRAGMA foreign_keys=ON;")
        _init_schema(conn)
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def load_seeded_review_items(limit: int = 12) -> list[dict[str, Any]]:
    """Load deterministic pending review items from analysis/trends/*.json."""
    trends_dir = REPO_ROOT / "analysis" / "trends"
    if not trends_dir.exists():
        return []
    items: list[dict[str, Any]] = []
    for path in sorted(trends_dir.glob("*.json"))[:limit]:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        slug = str(raw.get("slug") or path.stem)
        why = raw.get("why_ladder") if isinstance(raw.get("why_ladder"), dict) else {}
        items.append(
            {
                "item_id": f"trend:{slug}",
                "item_type": "trend_packet",
                "topic_slug": slug,
                "title": str(raw.get("title") or slug),
                "fundamental_limit": str(why.get("fundamental_limit") or "unspecified"),
                "disproof_test": str(why.get("disproof_test") or ""),
                "source_repo": str(raw.get("source_repo") or ""),
                "source_path": str(raw.get("source_path") or f"analysis/trends/{path.name}"),
                "source_sha256": str(raw.get("source_sha256") or ""),
                "submitted_by": "atlas_seed",
            }
        )
    return items


def canonical_sha256(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
