import hashlib
import json
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field, model_validator
from sqlalchemy import JSON, ForeignKey, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from ..db.models import WatchlistObservationRecord
from ..db.session import Base, session
from .decisions import DecisionRun, Label, Strict

router = APIRouter(prefix="/decisions/extraction/runs")


class OutcomeRecord(Base):
    __tablename__ = "extraction_outcome_observations"
    run_id: Mapped[str] = mapped_column(
        ForeignKey("extraction_decision_runs.id"), primary_key=True
    )
    sample_id: Mapped[str] = mapped_column(primary_key=True)
    recorded_at: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSON)
    reopen: Mapped[bool]


@event.listens_for(OutcomeRecord, "before_update")
def _reject_outcome_update(_mapper, _connection, _target):
    raise ValueError("DecisionOutcome records are append-only")


@event.listens_for(OutcomeRecord, "before_delete")
def _reject_outcome_delete(_mapper, _connection, _target):
    raise ValueError("DecisionOutcome records are append-only")


class OutcomeOrigin(Strict):
    kind: Literal["decision_case", "watchlist_observation"]
    id: Label


class Outcome(Strict):
    sample_id: UUID
    source: Label
    observer: Label
    environment: Literal["shadow", "production"]
    audited: int = Field(ge=1, le=1_000_000)
    unsupported: int = Field(ge=0)
    correction_minutes: float | None = Field(default=None, ge=0)
    condition_observed: bool = False
    origin_observation: OutcomeOrigin | None = None
    additional_evidence_required: Label | None = None
    note: Label

    @model_validator(mode="after")
    def validate_counts(self):
        if self.unsupported > self.audited:
            raise ValueError("Unsupported briefs cannot exceed audited briefs.")
        return self


def snapshot(row):
    return {**row.payload, "recorded_at": row.recorded_at, "reopen": row.reopen}


def _resolve_origin(db, run: DecisionRun, origin: OutcomeOrigin | None) -> dict | None:
    if origin is None:
        return None
    if origin.kind == "decision_case":
        case = next(
            (item for item in run.evidence.get("rows", []) if item.get("id") == origin.id),
            None,
        )
        if case is None:
            raise HTTPException(422, "origin_observation does not identify a case in this DecisionRun")
        material = {"kind": origin.kind, "id": origin.id, "case": case}
    else:
        observation = db.get(WatchlistObservationRecord, origin.id)
        if observation is None:
            raise HTTPException(422, "origin_observation does not identify a stored watchlist observation")
        material = {
            "kind": origin.kind,
            "id": observation.id,
            "signal_id": observation.signal_id,
            "proposed_status": observation.proposed_status,
            "observed_value": observation.observed_value,
            "unit": observation.unit,
            "source_url": observation.source_url,
            "evidence_sha256": hashlib.sha256(observation.evidence.encode("utf-8")).hexdigest(),
            "created_at": observation.created_at.isoformat() if observation.created_at else None,
        }
    digest = hashlib.sha256(
        json.dumps(material, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return {"kind": origin.kind, "id": origin.id, "sha256": digest}


@router.get("/{run_id}/outcomes")
def outcomes(run_id: str, db=Depends(session)):
    if not db.get(DecisionRun, run_id):
        raise HTTPException(404, "Unknown comparison")
    rows = db.scalars(
        select(OutcomeRecord)
        .where(OutcomeRecord.run_id == run_id)
        .order_by(OutcomeRecord.recorded_at.desc())
    ).all()
    return {
        "needs_review": any(row.reopen for row in rows),
        "observations": [snapshot(row) for row in rows],
    }


@router.post("/{run_id}/outcomes")
def observe(run_id: str, body: Outcome, db=Depends(session)):
    run = db.get(DecisionRun, run_id)
    if not run:
        raise HTTPException(404, "Unknown comparison")
    if not run.review:
        raise HTTPException(409, "A signed decision is required.")
    if body.environment == "production" and (
        run.review["action"] != "pilot" or run.evidence["origin"] != "team"
    ):
        raise HTTPException(422, "Production outcomes require a signed team pilot.")
    cap = run.review.get("max_unsupported_pct")
    reopens = body.condition_observed or (
        cap is not None and 100 * body.unsupported > cap * body.audited
    )
    origin = _resolve_origin(db, run, body.origin_observation)
    if reopens and origin is None:
        raise HTTPException(422, "A reopened outcome must identify its originating observation")
    if reopens and body.additional_evidence_required is None:
        raise HTTPException(422, "A reopened outcome must state the additional evidence needed to resolve it")
    payload = body.model_dump(mode="json")
    payload["origin_observation"] = origin
    row = OutcomeRecord(
        run_id=run_id,
        sample_id=str(body.sample_id),
        recorded_at=datetime.now(timezone.utc).isoformat(),
        payload=payload,
        reopen=reopens,
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        row = db.get(OutcomeRecord, (run_id, str(body.sample_id)))
        if row is None or row.payload != payload:
            raise HTTPException(
                409, "This observation identifier already refers to another sample."
            )
    return snapshot(row)
