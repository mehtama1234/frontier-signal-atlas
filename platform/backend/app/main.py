import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from .db.models import RepoSource
from .db.migrations import upgrade_database
from .db.seed_from_repos import seed_all
from .db.session import ROOT, Session, engine
from .routers import agents, atlas, blind_review, decisions, fabric, health, labs, outcomes, reviewer
from .services.agent_jobs import quarantine_untracked_running_runs, recovery_worker


@asynccontextmanager
async def lifespan(app):
    upgrade_database(engine)
    with Session() as db:
        if db.scalar(select(RepoSource.id).limit(1)) is None:
            seed_all(db, ROOT)
    quarantine_untracked_running_runs(Session)
    worker = asyncio.create_task(recovery_worker(Session))
    try:
        yield
    finally:
        worker.cancel()
        try:
            await worker
        except asyncio.CancelledError:
            pass


app = FastAPI(title="Signal-Desk Studio", lifespan=lifespan)
for module in (health, atlas, labs, agents, fabric, decisions, outcomes, blind_review, reviewer):
    app.include_router(module.router, prefix="/api/v1")
