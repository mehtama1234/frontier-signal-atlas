import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from .db.models import RepoSource
from .db.seed_from_repos import seed_all
from .db.schema_migrations import (
    migrate_department_run_identity,
    migrate_department_run_cancellation,
    migrate_department_run_recovery,
    migrate_blind_session_identity,
    migrate_extraction_run_identity,
    migrate_meaning_review_identity,
    migrate_watchlist_observation_identity,
)
from .db.session import ROOT, Base, Session, engine
from .routers import agents, atlas, blind_review, decisions, fabric, health, labs, outcomes, platform_feedback
from .services.plan_review_recovery import recovery_loop


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    migrate_department_run_identity(engine)
    migrate_department_run_recovery(engine)
    migrate_department_run_cancellation(engine)
    migrate_extraction_run_identity(engine)
    migrate_blind_session_identity(engine)
    migrate_watchlist_observation_identity(engine)
    migrate_meaning_review_identity(engine)
    with Session() as db:
        if db.scalar(select(RepoSource.id).limit(1)) is None:
            seed_all(db, ROOT)
    recovery_task = asyncio.create_task(recovery_loop(session_factory=Session))
    try:
        yield
    finally:
        recovery_task.cancel()
        try:
            await recovery_task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="Signal-Desk Studio", lifespan=lifespan)
for module in (health, atlas, labs, agents, fabric, decisions, outcomes, blind_review, platform_feedback):
    app.include_router(module.router, prefix="/api/v1")
