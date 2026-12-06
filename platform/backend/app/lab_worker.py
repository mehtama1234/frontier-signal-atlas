"""Private, credential-minimal API for sandboxed repository lab execution."""
from __future__ import annotations

import hmac
from threading import BoundedSemaphore, Lock
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .config import settings
from .services.lab_runner import execute

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
_execution_limit = settings.lab_execution_concurrency_limit
_execution_slots = BoundedSemaphore(_execution_limit)
_active_lock = Lock()
_active_executions = 0


class LabRequest(BaseModel):
    source_path: str = Field(min_length=1, max_length=2048)
    max_wall_time_s: float = Field(default=5.0, gt=0, le=5.0)


@app.get("/internal/health")
def health():
    with _active_lock:
        active = _active_executions
    return {
        "status": "ok",
        "admission": "busy" if active >= _execution_limit else "available",
        "active_executions": active,
        "concurrency_limit": _execution_limit,
        "capacity_scope": "single_worker_process",
    }


@app.post("/internal/run")
def run_lab(request: LabRequest, authorization: str | None = Header(default=None)):
    token = settings.lab_worker_token
    if not token:
        raise HTTPException(503, "Lab worker is not configured")
    if authorization is None or not hmac.compare_digest(authorization, f"Bearer {token}"):
        raise HTTPException(401, "Invalid worker credential")
    root = settings.repos_root.resolve()
    try:
        source = Path(request.source_path).resolve(strict=True)
    except (OSError, RuntimeError):
        raise HTTPException(404, "Lab source is unavailable")
    if (
        root not in source.parents
        or source.parent.name != "labs"
        or source.suffix != ".py"
        or not source.is_file()
    ):
        raise HTTPException(404, "Lab source is outside the worker allowlist")
    if not _execution_slots.acquire(blocking=False):
        raise HTTPException(429, "Lab worker is at its local execution limit", headers={"Retry-After": "1"})
    global _active_executions
    with _active_lock:
        _active_executions += 1
    try:
        return execute(source, max_wall_time_s=request.max_wall_time_s)
    finally:
        with _active_lock:
            _active_executions -= 1
        _execution_slots.release()
