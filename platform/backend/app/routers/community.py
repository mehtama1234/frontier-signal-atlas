"""Community Review Portal API router (/api/v1/community)."""
from __future__ import annotations

import sqlite3
from typing import Any, Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from ..db.enterprise_community_store import (
    QUORUM_REQUIRED,
    get_connection,
    load_seeded_review_items,
    utc_now_iso,
)

router = APIRouter(prefix="/community", tags=["community"])


class SubmitDisproofRequest(BaseModel):
    topic_slug: str = Field(..., min_length=2, max_length=120)
    title: str = Field(..., min_length=3, max_length=200)
    claim_challenged: str = Field(..., min_length=5, max_length=1000)
    disproof_observation: str = Field(..., min_length=5, max_length=2000)
    source_url: str = Field(..., min_length=4, max_length=500)
    source_sha256: str = Field(..., min_length=8, max_length=128)
    submitted_by: str = Field(..., min_length=2, max_length=120)

    @field_validator(
        "topic_slug",
        "title",
        "claim_challenged",
        "disproof_observation",
        "source_url",
        "source_sha256",
        "submitted_by",
    )
    @classmethod
    def _strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be empty")
        return cleaned


class ReviewVoteRequest(BaseModel):
    reviewer_id: str = Field(..., min_length=2, max_length=120)
    decision: Literal["accept", "revise", "reject"]
    rationale: str = Field(..., min_length=3, max_length=1500)

    @field_validator("reviewer_id", "rationale")
    @classmethod
    def _strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be empty")
        return cleaned


def _row_to_disproof(row: Any) -> dict[str, Any]:
    return {
        "disproof_id": row["disproof_id"],
        "topic_slug": row["topic_slug"],
        "title": row["title"],
        "claim_challenged": row["claim_challenged"],
        "disproof_observation": row["disproof_observation"],
        "source_url": row["source_url"],
        "source_sha256": row["source_sha256"],
        "submitted_by": row["submitted_by"],
        "status": row["status"],
        "created_at": row["created_at"],
    }


def _collect_queue_items(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    seeded = load_seeded_review_items(limit=12)
    disproof_rows = conn.execute(
        "SELECT * FROM community_disproofs ORDER BY created_at DESC, disproof_id ASC"
    ).fetchall()
    disproof_items = [
        {
            "item_id": r["disproof_id"],
            "item_type": "community_disproof",
            "topic_slug": r["topic_slug"],
            "title": r["title"],
            "fundamental_limit": "community_evidence_pin",
            "disproof_test": r["disproof_observation"],
            "claim_challenged": r["claim_challenged"],
            "source_repo": "community",
            "source_path": r["source_url"],
            "source_sha256": r["source_sha256"],
            "submitted_by": r["submitted_by"],
        }
        for r in disproof_rows
    ]
    all_items = disproof_items + seeded

    vote_rows = conn.execute(
        """
        SELECT item_id, decision, rationale, created_at
        FROM community_review_votes
        ORDER BY created_at DESC
        """
    ).fetchall()

    tallies: dict[str, dict[str, int]] = {}
    rationales: dict[str, list[dict[str, str]]] = {}
    for v in vote_rows:
        iid = v["item_id"]
        if iid not in tallies:
            tallies[iid] = {"accept": 0, "revise": 0, "reject": 0}
            rationales[iid] = []
        tallies[iid][v["decision"]] += 1
        rationales[iid].append(
            {
                "decision": v["decision"],
                "rationale": v["rationale"],
                "created_at": v["created_at"],
            }
        )

    enriched: list[dict[str, Any]] = []
    for item in all_items:
        iid = item["item_id"]
        votes = tallies.get(iid, {"accept": 0, "revise": 0, "reject": 0})
        claims_allowed = bool(votes["accept"] >= QUORUM_REQUIRED and votes["reject"] == 0)
        if claims_allowed:
            review_status = "accepted"
        elif votes["reject"] > 0:
            review_status = "rejected"
        else:
            review_status = "draft_awaiting_meaning_review"
        enriched.append(
            {
                **item,
                "votes": votes,
                "total_votes": votes["accept"] + votes["revise"] + votes["reject"],
                "quorum_required": QUORUM_REQUIRED,
                "claims_allowed": claims_allowed,
                "review_status": review_status,
                "recent_rationales": rationales.get(iid, [])[:5],
            }
        )
    return enriched


@router.post("/disproofs", status_code=201)
def submit_disproof(body: SubmitDisproofRequest) -> dict[str, Any]:
    disproof_id = f"disp_{uuid4().hex[:12]}"
    created_at = utc_now_iso()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO community_disproofs
                (disproof_id, topic_slug, title, claim_challenged, disproof_observation,
                 source_url, source_sha256, submitted_by, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'queued_for_review', ?)
            """,
            (
                disproof_id,
                body.topic_slug,
                body.title,
                body.claim_challenged,
                body.disproof_observation,
                body.source_url,
                body.source_sha256,
                body.submitted_by,
                created_at,
            ),
        )
        row = conn.execute(
            "SELECT * FROM community_disproofs WHERE disproof_id = ?", (disproof_id,)
        ).fetchone()
        return _row_to_disproof(row)


@router.get("/disproofs")
def list_disproofs(topic_slug: str | None = Query(default=None)) -> dict[str, Any]:
    with get_connection() as conn:
        if topic_slug and topic_slug.strip():
            rows = conn.execute(
                """
                SELECT * FROM community_disproofs
                WHERE topic_slug = ?
                ORDER BY created_at DESC, disproof_id ASC
                """,
                (topic_slug.strip(),),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM community_disproofs ORDER BY created_at DESC, disproof_id ASC"
            ).fetchall()
        items = [_row_to_disproof(r) for r in rows]
    return {"disproofs": items, "count": len(items), "topic_slug": topic_slug}


@router.get("/review-queue")
def get_review_queue() -> dict[str, Any]:
    with get_connection() as conn:
        items = _collect_queue_items(conn)
    return {
        "items": items,
        "count": len(items),
        "quorum_required": QUORUM_REQUIRED,
    }


@router.post("/review-queue/{item_id}/vote")
def vote_review_item(item_id: str, body: ReviewVoteRequest) -> dict[str, Any]:
    vote_id = f"vote_{uuid4().hex[:12]}"
    created_at = utc_now_iso()

    with get_connection() as conn:
        queue_items = _collect_queue_items(conn)
        if not any(i["item_id"] == item_id for i in queue_items):
            raise HTTPException(status_code=404, detail=f"Review queue item '{item_id}' not found")

        try:
            conn.execute(
                """
                INSERT INTO community_review_votes
                    (vote_id, item_id, reviewer_id, decision, rationale, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (vote_id, item_id, body.reviewer_id, body.decision, body.rationale, created_at),
            )
        except sqlite3.IntegrityError as exc:
            raise HTTPException(
                status_code=409,
                detail=f"Duplicate vote: reviewer '{body.reviewer_id}' has already voted on '{item_id}'",
            ) from exc

        updated_items = _collect_queue_items(conn)
        updated = next(i for i in updated_items if i["item_id"] == item_id)
        return updated
