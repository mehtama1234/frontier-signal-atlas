import asyncio
import re
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select

from .db.models import RepoSource
from .db.migrations import upgrade_database
from .db.seed_from_repos import seed_all
from .db.session import ROOT, Session, engine
from .routers import agents, atlas, blind_review, decisions, fabric, health, labs, outcomes, reviewer
from .services.agent_jobs import quarantine_untracked_running_runs, recovery_worker
from .services.reviewer_auth import authenticated_reviewer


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


@app.middleware("http")
async def authenticate_api_mutations(request: Request, call_next):
    """Require a provisioned reviewer credential for API writes by default.

    GitHub workflow delivery authenticates with its own HMAC signature, while
    AgentOS cancellation validates its separate operator credential.
    """
    if request.url.path.startswith("/api/v1/") and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        path = request.url.path
        is_github_webhook = path == "/api/v1/atlas/webhooks/github/workflow-run"
        is_operator_cancel = bool(re.fullmatch(r"/api/v1/departments/runs/[^/]+/cancel", path))
        if not (is_github_webhook or is_operator_cancel):
            try:
                request.state.reviewer_id = authenticated_reviewer(request.headers.get("authorization"))
            except HTTPException as exc:
                return JSONResponse(
                    status_code=exc.status_code,
                    content={"detail": exc.detail},
                    headers=exc.headers,
                )
    return await call_next(request)


for module in (health, atlas, labs, agents, fabric, decisions, outcomes, blind_review, reviewer):
    app.include_router(module.router, prefix="/api/v1")
