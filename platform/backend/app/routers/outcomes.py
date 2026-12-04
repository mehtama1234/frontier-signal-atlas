from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import Field, model_validator
from sqlalchemy import JSON, ForeignKey, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from ..db.session import Base, session
from .decisions import DecisionRun, Label, Strict, owned_run, decision_principal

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


class Outcome(Strict):
    sample_id: UUID
    source: Label
    observer: Label
    environment: Literal["shadow", "production"]
    audited: int = Field(ge=1, le=1_000_000)
    unsupported: int = Field(ge=0)
    correction_minutes: float | None = Field(default=None, ge=0)
    condition_observed: bool = False
    note: Label

    @model_validator(mode="after")
    def validate_counts(self):
        if self.unsupported > self.audited:
            raise ValueError("Unsupported briefs cannot exceed audited briefs.")
        return self


def snapshot(row):
    return {**row.payload, "recorded_at": row.recorded_at, "reopen": row.reopen}


@router.get("/{run_id}/outcomes")
def outcomes(run_id: str, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:read", ("operator", "reviewer"))
    owned_run(db, run_id, principal)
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
def observe(run_id: str, body: Outcome, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:observe", ("operator",))
    run = owned_run(db, run_id, principal)
    if not run.review:
        raise HTTPException(409, "A signed decision is required.")
    if body.environment == "production" and (
        run.review["action"] != "pilot" or run.evidence["origin"] != "team"
    ):
        raise HTTPException(422, "Production outcomes require a signed team pilot.")
    cap = run.review.get("max_unsupported_pct")
    payload = body.model_dump(mode="json")
    row = OutcomeRecord(
        run_id=run_id,
        sample_id=str(body.sample_id),
        recorded_at=datetime.now(timezone.utc).isoformat(),
        payload=payload,
        reopen=body.condition_observed
        or (cap is not None and 100 * body.unsupported > cap * body.audited),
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
