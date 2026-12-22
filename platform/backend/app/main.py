import asyncio
import json
import logging
import os
import re
import time
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select

from .core.observability import record_request
from .db.models import RepoSource
from .db.migrations import upgrade_database
from .db.seed_from_repos import seed_all
from .db.session import ROOT, Session, engine
from .routers import agents, atlas, blind_review, community, decisions, dossiers_community, enterprise, fabric, hardware_evidence, health, labs, local_kpis, operations, outcomes, platform_feedback, prototypes, reviewer
from .services.agent_jobs import (
    ensure_agent_job_coordinator_slots,
    quarantine_untracked_running_runs,
    recovery_worker,
)
from .services.lab_jobs import lab_recovery_worker, recover_shutdown_drain, set_lab_queue_mode
from .services.reviewer_auth import atlas_principal_capabilities, authenticated_reviewer


@asynccontextmanager
async def lifespan(app):
    upgrade_database(engine)
    ensure_agent_job_coordinator_slots(engine)
    with Session() as db:
        if db.scalar(select(RepoSource.id).limit(1)) is None:
            seed_all(db, ROOT)
    quarantine_untracked_running_runs(Session)
    recover_shutdown_drain(Session)
    lab_stop = asyncio.Event()
    worker = asyncio.create_task(recovery_worker(Session))
    lab_worker = asyncio.create_task(lab_recovery_worker(Session, lab_stop))
    try:
        yield
    finally:
        worker.cancel()
        try:
            set_lab_queue_mode(Session, mode="draining", actor="__system_shutdown__")
        except Exception:
            logging.getLogger("signal_desk.lab_jobs").exception("Could not persist lab queue shutdown drain")
        lab_stop.set()
        try:
            await worker
        except asyncio.CancelledError:
            pass
        await lab_worker


app = FastAPI(title="Signal-Desk Studio", lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=1024)
api_logger = logging.getLogger("signal_desk.api")
api_logger.setLevel(logging.INFO)


def _is_scoped_atlas_write(path: str, method: str) -> bool:
    if method == "PATCH" and re.fullmatch(r"/api/v1/atlas/watchlist/[^/]+", path):
        return True
    if method == "POST" and path in {
        "/api/v1/atlas/hardware-evidence",
        "/api/v1/atlas/watchlist/observations/proposals",
        "/api/v1/operations/local-kpis/rules",
    }:
        return True
    return bool(
        method == "POST"
        and (
            re.fullmatch(r"/api/v1/atlas/hardware-evidence/[^/]+/(?:reviews|watchlist-candidates)", path)
            or re.fullmatch(r"/api/v1/atlas/publication/[^/]+/[^/]+/events", path)
            or path == "/api/v1/departments/runs"
            or path in {"/api/v1/operations/labs/drain", "/api/v1/operations/labs/resume"}
            or path == "/api/v1/operations/labs/audit-packets"
            or re.fullmatch(r"/api/v1/operations/labs/audit-packets/[^/]+/review", path)
            or re.fullmatch(r"/api/v1/operations/labs/audit-packets/[^/]+/dispositions/[^/]+/link", path)
            or re.fullmatch(r"/api/v1/departments/local-kpi-followups/[^/]+/(?:runs|measurements)", path)
            or re.fullmatch(r"/api/v1/departments/runs/[^/]+/(?:replay|gates/[^/]+/approve)", path)
            or re.fullmatch(r"/api/v1/operations/local-kpis/(?:rules/[^/]+/(?:reviews|evaluate)|outcomes/[^/]+/reviews|follow-ups/[^/]+/(?:reviews|measurements))", path)
            or re.fullmatch(r"/api/v1/operations/local-kpis/outcomes/[^/]+/lab-provenance-links", path)
        )
    )


SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}
_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")


@app.middleware("http")
async def authenticate_api_mutations(request: Request, call_next):
    """Require a provisioned reviewer credential for API writes by default.

    GitHub workflow delivery authenticates with its own HMAC signature, while
    AgentOS cancellation validates its separate operator credential.
    """
    is_api = request.url.path.startswith("/api/v1/")
    incoming_request_id = request.headers.get("x-request-id", "").strip()
    request_id = incoming_request_id if _REQUEST_ID_RE.fullmatch(incoming_request_id) else str(uuid4())
    request.state.request_id = request_id
    actor = "anonymous"
    started = time.perf_counter()
    response = None
    if is_api and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        path = request.url.path
        is_github_webhook = path == "/api/v1/atlas/webhooks/github/workflow-run"
        is_operator_cancel = bool(re.fullmatch(r"/api/v1/departments/runs/[^/]+/cancel", path))
        is_agent_feedback_write = bool(
            re.fullmatch(r"/api/v1/platform/feedback/runs/[^/]+/proposals", path)
            or re.fullmatch(r"/api/v1/platform/feedback/proposals/[^/]+/reviews", path)
        )
        if is_github_webhook:
            actor = "github_workflow"
        elif is_operator_cancel:
            actor = "agentos_operator"
        elif is_agent_feedback_write:
            # Feedback writes authenticate signed service or curator identities
            # and enforce tenant ownership in their route handlers.
            actor = "feedback_identity"
        else:
            try:
                actor = authenticated_reviewer(request.headers.get("authorization"))
                request.state.reviewer_id = actor
            except HTTPException as exc:
                actor = "unauthenticated"
                response = JSONResponse(
                    status_code=exc.status_code,
                    content={"detail": exc.detail},
                    headers=exc.headers,
                )
            if response is None:
                is_capability_scoped = _is_scoped_atlas_write(path, request.method)
                if not is_capability_scoped:
                    try:
                        capabilities = atlas_principal_capabilities(actor)
                    except HTTPException as exc:
                        request.state.authorization_actor = actor
                        request.state.authorization = {"decision": "deny", "capability": "api.mutate"}
                        response = JSONResponse(
                            status_code=exc.status_code,
                            content={"detail": exc.detail},
                            headers=exc.headers,
                        )
                    else:
                        if capabilities is not None:
                            request.state.authorization_actor = actor
                            allowed = "api.mutate" in capabilities
                            request.state.authorization = {
                                "decision": "allow" if allowed else "deny",
                                "capability": "api.mutate",
                            }
                            if not allowed:
                                response = JSONResponse(
                                    status_code=403,
                                    content={"detail": "The authenticated principal lacks the required Atlas capability"},
                                )
    if response is None:
        try:
            response = await call_next(request)
        except Exception:
            if is_api:
                duration_ms = round((time.perf_counter() - started) * 1000, 3)
                route = request.scope.get("route")
                route_path = getattr(route, "path", request.url.path)
                record_request(request.method, route_path, 500, duration_ms)
            raise
    for header_name, header_value in SECURITY_HEADERS.items():
        response.headers[header_name] = header_value
    if is_api:
        duration_ms = round((time.perf_counter() - started) * 1000, 3)
        route = request.scope.get("route")
        route_path = getattr(route, "path", request.url.path)
        record_request(request.method, route_path, response.status_code, duration_ms)
        response.headers["X-Request-ID"] = request_id
        response.headers["Cache-Control"] = "no-store"
        authorization = getattr(request.state, "authorization", None)
        if request.method in {"POST", "PUT", "PATCH", "DELETE"} or response.status_code >= 500 or authorization:
            entry = {
                "event": "api_request",
                "request_id": request_id,
                "method": request.method,
                "route": route_path,
                "status": response.status_code,
                "duration_ms": duration_ms,
                "actor": getattr(request.state, "authorization_actor", actor),
            }
            if authorization:
                entry["authorization"] = authorization
            api_logger.info(json.dumps(entry, separators=(",", ":"), sort_keys=True))
    return response


@app.get("/api/v1/ready")
def ready():
    try:
        with Session() as db:
            db.execute(select(1))
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "database": "error"},
        )
    return {"status": "ready", "database": "ok"}


_cors_origins = [
    origin.strip()
    for origin in os.environ.get(
        "SIGNAL_DESK_CORS_ORIGINS",
        "http://localhost:4173,http://127.0.0.1:4173,http://localhost:5173,https://sd-index.onrender.com,https://mehtama1234.github.io",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Tenant-ID"],
)

for module in (health, atlas, labs, agents, operations, local_kpis, fabric, decisions, outcomes, blind_review, reviewer, hardware_evidence, platform_feedback, prototypes, enterprise, community, dossiers_community):
    app.include_router(module.router, prefix="/api/v1")
