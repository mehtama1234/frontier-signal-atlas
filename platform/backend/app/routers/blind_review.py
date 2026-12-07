"""Balanced, masked human review of a saved paired extraction comparison."""
import secrets
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field
from sqlalchemy import ForeignKey, JSON, event, inspect as sa_inspect, update
from sqlalchemy.orm import Mapped, mapped_column

from ..db.session import Base, session
from ..services.reviewer_auth import atlas_principal_tenant, authenticated_reviewer
from .decisions import DecisionRun, Label, Strict, open_published_v4, tenant_run

router = APIRouter(prefix="/decisions/extraction")


class BlindSession(Base):
    __tablename__ = "extraction_blind_sessions"
    id: Mapped[str] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("extraction_decision_runs.id"))
    tenant_id: Mapped[str] = mapped_column(index=True)
    # NULL marks a migrated session whose authenticated principal is unknown.
    authenticated_reviewer_id: Mapped[str | None] = mapped_column(nullable=True)
    reviewer: Mapped[str]
    items: Mapped[list] = mapped_column(JSON)
    answers: Mapped[list] = mapped_column(JSON)
    cursor: Mapped[int]


@event.listens_for(BlindSession, "before_update")
def _protect_blind_session_ownership(_mapper, _connection, target):
    state = sa_inspect(target)
    if any(state.attrs[name].history.has_changes() for name in (
        "id", "run_id", "tenant_id", "authenticated_reviewer_id", "reviewer",
    )):
        raise ValueError("Blind review session ownership and reviewer attribution are immutable")


class Start(Strict):
    reviewer: Label


class Judgment(Strict):
    item: str
    final_selection: Label
    resolution: Literal["accept", "correct", "escalated", "unresolved"]
    verify_seconds: float = Field(gt=0, le=86400)
    correct_seconds: float = Field(ge=0, le=86400)
    escalate_seconds: float = Field(ge=0, le=86400)
    interruptions: int = Field(default=0, ge=0)
    paused_seconds: float = Field(default=0, ge=0, allow_inf_nan=False)
    fallback_cost_usd: float | None = Field(default=None, ge=0)


def masked(s, db):
    view = dict(session_id=s.id, completed=s.cursor, total=len(s.items))
    if s.cursor == len(s.items):
        return view
    assigned = s.items[s.cursor]
    run = db.get(DecisionRun, s.run_id)
    row = run.evidence["rows"][assigned["index"]]
    return {**view, "item": assigned["token"], "question": row["question"],
            "lines": row["span_key"]["lines"], "selection": row[assigned["policy"]]["text"]}


@router.post("/runs/{run_id}/blind", status_code=201)
def start_endpoint(run_id: str, body: Start, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    tenant_run(db, run_id, tenant_id)
    return _start(run_id, reviewer, db, tenant_id=tenant_id, authenticated_reviewer_id=reviewer)


def start(run_id: str, body: Start, db):
    """Internal fixture/helper API; public HTTP calls use start_endpoint's identity."""
    run = db.get(DecisionRun, run_id)
    if run is None:
        raise HTTPException(404, "Unknown comparison")
    return _start(run_id, body.reviewer, db, tenant_id=run.tenant_id)


def _start(run_id: str, reviewer: str, db, *, tenant_id: str | None = None,
           authenticated_reviewer_id: str | None = None):
    run = db.get(DecisionRun, run_id)
    if run is None:
        raise HTTPException(404, "Unknown comparison")
    rows = run.evidence["rows"]
    if not rows or not all(r.get("span_key") for r in rows):
        raise HTTPException(422, "This review needs pinned source selections.")
    rng = secrets.SystemRandom()
    items = []
    for kind in sorted({r["kind"] for r in rows}):
        indexes = [i for i,r in enumerate(rows) if r["kind"] == kind]
        rng.shuffle(indexes)
        offset = rng.randrange(2)
        for j,i in enumerate(indexes):
            items.append(dict(index=i, policy=("baseline","candidate")[(j+offset)%2],
                              token=secrets.token_urlsafe(16)))
    rng.shuffle(items)
    s = BlindSession(id=str(uuid4()), run_id=run_id,
                     tenant_id=tenant_id or getattr(run, "tenant_id", "legacy"),
                     authenticated_reviewer_id=authenticated_reviewer_id, reviewer=reviewer,
                     items=items, answers=[], cursor=0)
    db.add(s)
    db.commit()
    return masked(s, db)


@router.post("/blind/cascade-v4", status_code=201)
def start_cascade_v4(
    body: Start,
    reviewer: str = Depends(authenticated_reviewer),
    db=Depends(session),
):
    run = open_published_v4(reviewer=reviewer, db=db)
    view = _start(run["id"], reviewer, db, tenant_id=atlas_principal_tenant(reviewer),
                  authenticated_reviewer_id=reviewer)
    return {**view, "run_id": run["id"]}


def lookup(db, sid, reviewer: str, *, require_authenticated_actor: bool = False):
    s = db.get(BlindSession, sid)
    if s is None or s.reviewer != reviewer:
        raise HTTPException(404, "Unknown review session")
    run = tenant_run(db, s.run_id, atlas_principal_tenant(reviewer))
    if s.tenant_id != run.tenant_id or (require_authenticated_actor and s.authenticated_reviewer_id != reviewer):
        raise HTTPException(404, "Unknown review session")
    return s


@router.get("/blind/{sid}")
def resume(sid: str, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    return masked(lookup(db, sid, reviewer, require_authenticated_actor=True), db)


@router.post("/blind/{sid}")
def record_endpoint(sid: str, body: Judgment, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    return record(sid, body, db, reviewer, require_authenticated_actor=True)


def record(sid: str, body: Judgment, db, reviewer: str | None = None, *,
           require_authenticated_actor: bool = False):
    if reviewer is None:
        stored = db.get(BlindSession, sid)
        if stored is None:
            raise HTTPException(404, "Unknown review session")
        reviewer = stored.reviewer
    s = lookup(db, sid, reviewer, require_authenticated_actor=require_authenticated_actor)
    entry = body.model_dump()
    for previous in s.answers:
        if previous["item"] == body.item:
            if all(previous.get(k, 0 if k in {"interruptions", "paused_seconds"} else None) == v
                   for k,v in entry.items()):
                return masked(s,db)
            raise HTTPException(409, "This item already has a different judgment.")
    view = masked(s,db)
    if view.get("item") != body.item:
        raise HTTPException(409, "Stale review item.")
    if body.resolution == "accept" and body.final_selection != view["selection"]:
        raise HTTPException(422, "Accept must retain the displayed selection.")
    if body.resolution != "unresolved" and body.final_selection not in {*view["lines"], "ABSENT"}:
        raise HTTPException(422, "Choose a supplied line or ABSENT.")
    if body.resolution == "correct" and body.correct_seconds <= 0:
        raise HTTPException(422, "Record time spent correcting the selection.")
    if body.resolution == "escalated" and body.escalate_seconds <= 0:
        raise HTTPException(422, "Record time spent on escalation.")
    entry["at"] = datetime.now(timezone.utc).isoformat()
    result = db.execute(update(BlindSession).where(BlindSession.id==sid,
                        BlindSession.cursor==s.cursor).values(cursor=s.cursor+1,answers=[*s.answers,entry]))
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(409, "Review advanced concurrently. Reload this item.")
    db.commit()
    return masked(lookup(db,sid,reviewer),db)


@router.get("/blind/{sid}/receipt")
def receipt(sid: str, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    return _receipt(db, sid, reviewer, require_authenticated_actor=True)


def _receipt(db, sid, reviewer: str | None = None, *, require_authenticated_actor: bool = False):
    s = lookup(db, sid, reviewer, require_authenticated_actor=require_authenticated_actor) if reviewer is not None else db.get(BlindSession, sid)
    if s is None:
        raise HTTPException(404, "Unknown review session")
    if s.cursor != len(s.items):
        raise HTTPException(409, "Complete the blinded session before revealing assignments.")
    rows = db.get(DecisionRun,s.run_id).evidence["rows"]
    items = []
    for assignment,answer in zip(s.items,s.answers,strict=True):
        row = rows[assignment["index"]]
        expected = row["span_key"]["sufficient_line"]
        # Submission tokens only fence in-flight writes; they are not part of the audit.
        judgment = {key: value for key, value in answer.items() if key != "item"}
        items.append({**judgment, "case": row["id"], "policy": assignment["policy"],
                      "accepted_answerable": bool(expected and answer["resolution"] != "unresolved"
                                                  and answer["final_selection"] == expected)})
    return dict(run_id=s.run_id, reviewer=s.reviewer, session_id=s.id, tenant_id=s.tenant_id,
                authenticated_reviewer_id=s.authenticated_reviewer_id, judgments=items)
