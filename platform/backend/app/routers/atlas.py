from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select

from ..db.models import (
    ClaimAudit,
    LabDefinition,
    PaperFinding,
    RepoSource,
    ThemeRecord,
    WatchlistSignal,
)
from ..db.session import session
from ..schemas.atlas import Update, WatchlistEvaluate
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
