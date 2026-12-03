from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select

from ..db.models import (
    ClaimAudit,
    LabDefinition,
    MeaningReviewRecord,
    PaperFinding,
    RepoSource,
    ThemeRecord,
    WatchlistSignal,
)
from ..db.session import session
from ..schemas.atlas import MeaningReviewInput, Update, WatchlistEvaluate
from ..services.atlas_service import record

router = APIRouter(prefix="/atlas")


@router.get("/overview")
def overview(db=Depends(session)):
    models = dict(
        repos=RepoSource,
        themes=ThemeRecord,
        papers=PaperFinding,
        claims=ClaimAudit,
        labs=LabDefinition,
        watchlist=WatchlistSignal,
    )
    counts = {
        k + "_count": db.scalar(select(func.count()).select_from(m))
        for k, m in models.items()
    }
    dist = db.execute(
        select(ThemeRecord.fundamental_limit, func.count())
        .where(ThemeRecord.fundamental_limit.is_not(None))
        .group_by(ThemeRecord.fundamental_limit)
    )
    return {**counts, "limit_distribution": dict(dist.all())}


@router.get("/themes")
def themes(
    limit: str | None = None,
    repo_id: str | None = None,
    q: str | None = None,
    db=Depends(session),
):
    query = select(ThemeRecord).order_by(ThemeRecord.id)
    if limit:
        query = query.where(ThemeRecord.fundamental_limit == limit)
    if repo_id:
        query = query.where(ThemeRecord.repo_id == repo_id)
    if q:
        query = query.where(ThemeRecord.title.icontains(q, autoescape=True))
    return [record(x, ("mml_json", "deep_survey_md")) for x in db.scalars(query)]


@router.get("/themes/{id}")
def theme(id: str, db=Depends(session)):
    t = db.get(ThemeRecord, id)
    if not t:
        raise HTTPException(404, "Unknown theme")
    labs = db.scalars(
        select(LabDefinition).where(
            LabDefinition.repo_id == t.repo_id,
            LabDefinition.topic.in_([t.title, t.slug]),
        )
    )
    return {**record(t), "labs": [record(x, ("file_path",)) for x in labs]}


@router.get("/papers")
def papers(
    limit: str | None = None,
    lens: str | None = None,
    repo_id: str | None = None,
    db=Depends(session),
):
    query = select(PaperFinding).order_by(PaperFinding.id)
    for col, value in [
        (PaperFinding.fundamental_limit, limit),
        (PaperFinding.lens, lens),
        (PaperFinding.repo_id, repo_id),
    ]:
        if value:
            query = query.where(col == value)
    return [record(x) for x in db.scalars(query)]


@router.get("/claims")
def claims(db=Depends(session)):
    return [record(x) for x in db.scalars(select(ClaimAudit).order_by(ClaimAudit.id))]


@router.get("/watchlist")
def watchlist(db=Depends(session)):
    return [
        record(x)
        for x in db.scalars(select(WatchlistSignal).order_by(WatchlistSignal.id))
    ]


@router.patch("/watchlist/{id}")
def update(id: str, body: Update, db=Depends(session)):
    signal = db.get(WatchlistSignal, id)
    if not signal:
        raise HTTPException(404, "Unknown signal")
    signal.status = body.status
    db.commit()
    return record(signal)


@router.post("/watchlist/evaluate")
def evaluate_watchlist(body: WatchlistEvaluate, db=Depends(session)):
    signal = db.get(WatchlistSignal, body.signal_id)
    if not signal:
        raise HTTPException(404, "Unknown signal")
    previous_status = signal.status
    signal.status = body.status
    db.commit()
    db.refresh(signal)
    return {
        **record(signal),
        "evaluation": {
            "signal_id": signal.id,
            "previous_status": previous_status,
            "status": signal.status,
            "observed_metric": body.observed_metric,
            "evidence": body.evidence,
            "evaluator": body.evaluator,
            "source_url": body.source_url,
            "notes": body.notes,
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
        },
    }


_DECISION_META = {
    "accept": ("accepted_after_meaning_review", "strong", 45),
    "revise": ("needs_revision", "partial", 14),
    "reject": ("rejected", "misconception", 3),
}


def _serialize_review(row: MeaningReviewRecord) -> dict:
    data = record(row, omit=("review_ledger_entry_json",))
    data["created_at"] = row.created_at.isoformat() if row.created_at else None
    data["review_ledger_entry"] = row.review_ledger_entry_json
    return data


@router.get("/reviews")
def list_reviews(theme_id: str | None = None, db=Depends(session)):
    query = select(MeaningReviewRecord).order_by(MeaningReviewRecord.created_at.desc())
    if theme_id:
        query = query.where(MeaningReviewRecord.theme_id == theme_id)
    return [_serialize_review(x) for x in db.scalars(query)]


@router.post("/reviews")
def create_review(body: MeaningReviewInput, db=Depends(session)):
    theme = db.get(ThemeRecord, body.theme_id)
    if not theme:
        raise HTTPException(404, "Unknown theme")

    review_status, self_grade, revisit_days = _DECISION_META[body.decision]
    claims_allowed = body.decision == "accept"
    now = datetime.now(timezone.utc)
    revisit = now + timedelta(days=revisit_days)

    review_ledger_entry = {
        "packet_id": f"trend:{theme.slug}" if theme.slug else theme.id,
        "decision": body.decision,
        "self_grade": self_grade,
        "reviewer_note": body.rationale.strip()
        or f"Reviewed by {body.reviewer.strip() or 'reviewer'}",
        "timestamp_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "next_revisit_utc": revisit.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    updated_mml = dict(theme.mml_json or {})
    updated_mml["review_status"] = review_status
    updated_mml["claims_allowed"] = claims_allowed
    theme.mml_json = updated_mml

    review = MeaningReviewRecord(
        id=f"rev-{uuid4().hex[:12]}",
        theme_id=theme.id,
        decision=body.decision,
        reviewer=body.reviewer,
        rationale=body.rationale,
        disproof_verified=body.disproof_verified,
        review_status=review_status,
        claims_allowed=claims_allowed,
        review_ledger_entry_json=review_ledger_entry,
        created_at=now,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return _serialize_review(review)

