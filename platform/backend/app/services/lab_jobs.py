"""Durable, bounded lab queue with database-backed leases and recovery."""
from __future__ import annotations

import asyncio
import logging
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import and_, func, or_, select

from ..db.models import (
    LabDefinition,
    LabExecutionEvent,
    LabExecutionJobRecord,
    LabExecutionQueueStateRecord,
    LabExecutionRecord,
)
from ..db.session import ROOT
from .lab_runner import execute
from ..config import settings

logger = logging.getLogger("signal_desk.lab_jobs")
MAX_QUEUE_PER_TENANT = 8
MAX_QUEUE_GLOBAL = 64
MAX_ATTEMPTS = 3
UNKNOWN_OUTCOME_CLASSES = frozenset({
    "worker_response_lost", "worker_error_response", "invalid_success_response",
    "backend_lost_during_execution", "backend_execution_error",
})
RECOVERY_FAILURE_CLASSES = UNKNOWN_OUTCOME_CLASSES | frozenset({
    "connection_failed", "worker_busy", "sandbox_timed_out", "lab_verification_failed",
})
LEASE_SECONDS = 20
LEASE_HEARTBEAT_SECONDS = 5
POLL_SECONDS = 0.5
_sqlite_claim_lock = threading.Lock()
_sqlite_admission_lock = threading.Lock()


def append_event(db, job: LabExecutionJobRecord, status: str, reason: str | None = None) -> None:
    db.add(LabExecutionEvent(
        id=str(uuid4()), execution_id=job.id, lab_id=job.lab_id,
        tenant_id=job.tenant_id, created_by=job.created_by,
        created_at=datetime.now(timezone.utc).isoformat(),
        status=status, reason=reason,
    ))


def enqueue_lab_job(
    db, *, lab: LabDefinition, tenant_id: str, actor: str,
    replay_of_execution_id: str | None = None,
) -> LabExecutionJobRecord:
    """Atomically enforce bounded admission and persist one tenant-owned queue entry."""
    lock = _sqlite_admission_lock if db.get_bind().dialect.name == "sqlite" else _NoopLock()
    with lock:
        replay_reason = None
        if replay_of_execution_id is not None:
            source = db.scalar(select(LabExecutionJobRecord).where(
                LabExecutionJobRecord.id == replay_of_execution_id,
                LabExecutionJobRecord.tenant_id == tenant_id,
            ).with_for_update())
            if source is None:
                raise HTTPException(404, "Unknown tenant-owned lab execution")
            if source.recovery_state != "terminal_outcome_unknown" or source.status not in {"failed", "timed_out"}:
                raise HTTPException(409, "Only terminal unknown outcomes can be replayed")
            already_replayed = db.scalar(select(LabExecutionJobRecord.id).where(
                LabExecutionJobRecord.replay_of_execution_id == source.id,
                LabExecutionJobRecord.tenant_id == tenant_id,
            ).limit(1))
            if already_replayed:
                raise HTTPException(409, "This execution already has an operator replay")
            if source.lab_id != lab.id:
                raise HTTPException(409, "Replay lab does not match its source execution")
            replay_reason = (
                f"Operator {actor} approved replay of execution {source.id}; the prior sandbox may have completed, "
                "so this may duplicate work."
            )
        state = db.scalar(
            select(LabExecutionQueueStateRecord)
            .where(LabExecutionQueueStateRecord.id == 1)
            .with_for_update()
        )
        if state is None:
            raise RuntimeError("Lab queue admission state is missing")
        state.updated_at = time.time()
        db.flush()
        active = and_(LabExecutionJobRecord.status.in_(["queued", "running"]))
        tenant_count = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
            LabExecutionJobRecord.tenant_id == tenant_id, active,
        )) or 0
        total_count = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(active)) or 0
        if tenant_count >= MAX_QUEUE_PER_TENANT or total_count >= MAX_QUEUE_GLOBAL:
            db.rollback()
            raise HTTPException(429, "Lab execution queue is at capacity", headers={"Retry-After": "1"})
        now = time.time()
        job = LabExecutionJobRecord(
            id=str(uuid4()), lab_id=lab.id, tenant_id=tenant_id, created_by=actor,
            created_at=datetime.now(timezone.utc).isoformat(),
            status="queued", attempts=0, available_at=now,
            lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
            last_failure_class=None,
            recovery_state="operator_replay_queued" if replay_of_execution_id else "none",
            replay_of_execution_id=replay_of_execution_id,
        )
        db.add(job)
        append_event(db, job, "queued", replay_reason)
        db.commit()
        return job


class _NoopLock:
    def acquire(self, blocking=True):
        return True

    def release(self):
        return None

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


def _claim_one(session_factory):
    now = time.time()
    with session_factory() as db:
        queue_state = db.scalar(
            select(LabExecutionQueueStateRecord)
            .where(LabExecutionQueueStateRecord.id == 1)
            .with_for_update()
        )
        if queue_state is None:
            raise RuntimeError("Lab queue state is missing")
        if queue_state.drain_mode == "draining":
            return None
        active_leases = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
            LabExecutionJobRecord.status == "running",
            LabExecutionJobRecord.lease_expires_at > now,
        )) or 0
        if active_leases >= settings.lab_execution_concurrency_limit:
            return None
        eligible = or_(
            and_(LabExecutionJobRecord.status == "queued", LabExecutionJobRecord.available_at <= now),
            and_(LabExecutionJobRecord.status == "running", LabExecutionJobRecord.lease_expires_at <= now),
        )
        eligible_tenants = db.scalars(
            select(LabExecutionJobRecord.tenant_id)
            .where(eligible)
            .distinct()
            .order_by(LabExecutionJobRecord.tenant_id)
        ).all()
        if not eligible_tenants:
            return None
        cursor = queue_state.last_served_tenant_id
        tenant_id = next((tenant for tenant in eligible_tenants if cursor is None or tenant > cursor), eligible_tenants[0])
        query = (
            select(LabExecutionJobRecord)
            .where(eligible, LabExecutionJobRecord.tenant_id == tenant_id)
            .order_by(LabExecutionJobRecord.created_at, LabExecutionJobRecord.id)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        job = db.scalar(query)
        if job is None:
            return None
        if job.status == "running" and job.attempts >= MAX_ATTEMPTS:
            job.status = "failed"
            job.lease_expires_at = None
            job.lease_token = None
            job.updated_at = now
            job.last_failure_class = "backend_lost_during_execution"
            job.recovery_state = "terminal_outcome_unknown"
            job.last_error = (
                f"No result was recorded after {MAX_ATTEMPTS} attempts. The sandbox may have completed "
                "before its worker lease expired; automatic replay stopped at the attempt limit."
            )
            queue_state.updated_at = now
            append_event(db, job, "failed", job.last_error)
            db.commit()
            return {"exhausted": True}
        reclaimed = job.status == "running"
        token = str(uuid4())
        job.status = "running"
        job.attempts += 1
        job.lease_token = token
        job.lease_expires_at = now + LEASE_SECONDS
        job.updated_at = now
        if reclaimed:
            job.last_failure_class = "backend_lost_during_execution"
            job.recovery_state = "retrying_outcome_unknown"
            job.last_error = (
                "The prior attempt lost its lease without recording a result. The sandbox may have completed; "
                "this deterministic, read-only lab is being replayed at least once."
            )
        queue_state.last_served_tenant_id = job.tenant_id
        queue_state.updated_at = now
        append_event(
            db, job, "running",
            "Recovered an expired worker lease; the previous execution outcome is unknown and this lab is being replayed at least once."
            if reclaimed else None,
        )
        payload = {"id": job.id, "lab_id": job.lab_id, "tenant_id": job.tenant_id,
                   "created_by": job.created_by, "attempts": job.attempts, "lease_token": token}
        db.commit()
        return payload


def set_lab_queue_mode_in_session(db, *, mode: str, actor: str) -> dict:
    """Durably pause or resume claims under the same coordinator used by workers."""
    if mode not in {"serving", "draining"}:
        raise ValueError("Unsupported lab queue mode")
    state = db.scalar(
        select(LabExecutionQueueStateRecord)
        .where(LabExecutionQueueStateRecord.id == 1)
        .with_for_update()
    )
    if state is None:
        raise RuntimeError("Lab queue state is missing")
    now = time.time()
    state.drain_mode = mode
    state.drain_requested_at = now if mode == "draining" else None
    state.drain_requested_by = actor if mode == "draining" else None
    state.updated_at = now
    running = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
        LabExecutionJobRecord.status == "running",
        LabExecutionJobRecord.lease_expires_at > now,
    )) or 0
    db.commit()
    return {
        "mode": mode,
        "requested_at": datetime.fromtimestamp(now, timezone.utc).isoformat() if mode == "draining" else None,
        "requested_by": actor if mode == "draining" else None,
        "active_leases": running,
        "drained": mode == "draining" and running == 0,
    }


def set_lab_queue_mode(session_factory, *, mode: str, actor: str) -> dict:
    with session_factory() as db:
        return set_lab_queue_mode_in_session(db, mode=mode, actor=actor)


def recover_shutdown_drain(session_factory) -> None:
    """Reopen claims after startup only when the preceding drain was process shutdown."""
    with session_factory() as db:
        state = db.scalar(
            select(LabExecutionQueueStateRecord)
            .where(LabExecutionQueueStateRecord.id == 1)
            .with_for_update()
        )
        if state and state.drain_mode == "draining" and state.drain_requested_by == "__system_shutdown__":
            state.drain_mode = "serving"
            state.drain_requested_at = None
            state.drain_requested_by = None
            state.updated_at = time.time()
            db.commit()


def _renew_claim(session_factory, claim: dict) -> bool:
    """Extend only a still-valid lease owned by this fencing token."""
    now = time.time()
    with session_factory() as db:
        db.scalar(
            select(LabExecutionQueueStateRecord)
            .where(LabExecutionQueueStateRecord.id == 1)
            .with_for_update()
        )
        job = db.scalar(
            select(LabExecutionJobRecord)
            .where(LabExecutionJobRecord.id == claim["id"])
            .with_for_update()
        )
        if (
            job is None or job.status != "running" or job.lease_token != claim["lease_token"]
            or job.lease_expires_at is None or job.lease_expires_at <= now
        ):
            return False
        job.lease_expires_at = now + LEASE_SECONDS
        job.updated_at = now
        db.commit()
        return True


def _lease_heartbeat(session_factory, claim: dict, stop: threading.Event) -> None:
    while not stop.wait(LEASE_HEARTBEAT_SECONDS):
        try:
            if not _renew_claim(session_factory, claim):
                return
        except Exception:
            logger.exception("Lab execution lease renewal failed", extra={"execution_id": claim["id"]})


def _finish(
    session_factory, claim: dict, *, status: str, result=None, reason=None,
    retry_after: float | None = None, failure_class: str | None = None,
    recovery_state: str | None = None,
) -> bool:
    now = time.time()
    with session_factory() as db:
        db.scalar(
            select(LabExecutionQueueStateRecord)
            .where(LabExecutionQueueStateRecord.id == 1)
            .with_for_update()
        )
        job = db.get(LabExecutionJobRecord, claim["id"])
        if job is None or job.status != "running" or job.lease_token != claim["lease_token"]:
            return False
        if retry_after is not None and job.attempts < MAX_ATTEMPTS:
            job.status = "queued"
            job.available_at = now + max(0.5, min(30.0, retry_after))
            job.lease_expires_at = None
            job.lease_token = None
            job.updated_at = now
            job.last_error = reason
            job.last_failure_class = failure_class
            job.recovery_state = recovery_state or "retry_scheduled"
            append_event(db, job, "queued", reason)
            db.commit()
            return True
        job.status = status
        job.updated_at = now
        job.lease_expires_at = None
        job.lease_token = None
        job.last_error = reason
        if failure_class is not None:
            job.last_failure_class = failure_class
        if status == "completed":
            job.recovery_state = "resolved_after_retry" if job.recovery_state != "none" else "none"
        else:
            job.recovery_state = recovery_state or "terminal_failure"
        if status == "completed" and result is not None:
            db.add(LabExecutionRecord(
                id=job.id, lab_id=job.lab_id, tenant_id=job.tenant_id,
                created_by=job.created_by, created_at=job.created_at,
                metrics_json=result["metrics"], takeaway=result.get("takeaway"),
            ))
        append_event(db, job, status, reason)
        db.commit()
        return True


def process_one_lab_job(session_factory) -> bool:
    """Claim and execute one queued job; expired leases are safely reclaimed."""
    claim_lock = _sqlite_claim_lock if session_factory.kw.get("bind").dialect.name == "sqlite" else _NoopLock()
    if not claim_lock.acquire(blocking=False):
        return False
    try:
        claim = _claim_one(session_factory)
    finally:
        claim_lock.release()
    if claim is None:
        return False
    if claim.get("exhausted"):
        return True
    heartbeat_stop = threading.Event()
    heartbeat = threading.Thread(
        target=_lease_heartbeat, args=(session_factory, claim, heartbeat_stop),
        name=f"lab-lease-{claim['id'][:8]}", daemon=True,
    )
    heartbeat.start()
    try:
        with session_factory() as db:
            lab = db.get(LabDefinition, claim["lab_id"])
            source = Path(lab.file_path).resolve() if lab else None
        if source is None or source != ROOT / claim["lab_id"].split(":", 1)[0] / "labs" / (claim["lab_id"].split(":", 1)[-1] + ".py") or not source.is_file():
            raise HTTPException(404, "Lab source is unavailable")
        result = execute(source)
        if not isinstance(result, dict) or not isinstance(result.get("metrics"), dict):
            raise HTTPException(503, "Lab worker returned an invalid result")
        _finish(session_factory, claim, status="completed", result=result)
    except HTTPException as exc:
        if exc.status_code == 429:
            if claim["attempts"] < MAX_ATTEMPTS:
                try:
                    delay = float((exc.headers or {}).get("Retry-After", "1"))
                except (TypeError, ValueError):
                    delay = 1.0
                _finish(
                    session_factory, claim, status="rejected", reason="Sandbox worker was busy; this attempt is queued for a later retry.",
                    retry_after=delay, failure_class="worker_busy", recovery_state="retry_scheduled",
                )
            else:
                _finish(
                    session_factory, claim, status="rejected",
                    reason=f"Automatic retry stopped after {MAX_ATTEMPTS} attempts because the sandbox worker stayed busy.",
                    failure_class="worker_busy", recovery_state="terminal_worker_busy",
                )
        elif exc.status_code == 503:
            failure_class = (exc.headers or {}).get("X-Lab-Recovery-Class", "worker_error_response")
            if failure_class not in RECOVERY_FAILURE_CLASSES:
                failure_class = "worker_error_response"
            outcome_unknown = failure_class in UNKNOWN_OUTCOME_CLASSES
            if claim["attempts"] < MAX_ATTEMPTS:
                reason = (
                    "Worker response was lost; the previous sandbox may have completed. A bounded at-least-once retry is scheduled."
                    if outcome_unknown
                    else "Worker connection failed before execution was confirmed; a bounded retry is scheduled."
                )
                _finish(
                    session_factory, claim, status="failed", reason=reason,
                    retry_after=2 ** (claim["attempts"] - 1), failure_class=failure_class,
                    recovery_state="retry_scheduled_outcome_unknown" if outcome_unknown else "retry_scheduled",
                )
            else:
                reason = (
                    f"Automatic retry stopped after {MAX_ATTEMPTS} attempts. The previous sandbox outcome is unknown; "
                    "inspect its history before submitting a new job."
                    if outcome_unknown
                    else f"Automatic retry stopped after {MAX_ATTEMPTS} attempts because the worker could not be reached."
                )
                _finish(
                    session_factory, claim, status="failed", reason=reason,
                    failure_class=failure_class,
                    recovery_state="terminal_outcome_unknown" if outcome_unknown else "terminal_worker_unavailable",
                )
        elif exc.status_code == 504:
            _finish(
                session_factory, claim, status="timed_out", reason="Sandbox execution exceeded its bounded time budget.",
                failure_class="sandbox_timed_out", recovery_state="terminal_timed_out",
            )
        else:
            _finish(
                session_factory, claim, status="failed", reason="Lab execution failed verification or source checks.",
                failure_class="lab_verification_failed", recovery_state="terminal_failure",
            )
    except Exception:
        logger.exception("Lab execution job failed", extra={"execution_id": claim["id"]})
        _finish(
            session_factory, claim, status="failed",
            reason="Backend execution ended unexpectedly; the sandbox outcome may be unknown. Inspect attempt history before retrying.",
            failure_class="backend_execution_error", recovery_state="terminal_outcome_unknown",
        )
    finally:
        heartbeat_stop.set()
        heartbeat.join(timeout=max(1.0, LEASE_HEARTBEAT_SECONDS + 1.0))
    return True


async def _lab_recovery_loop(session_factory, stop_requested: asyncio.Event) -> None:
    """One bounded queue consumer; database leases coordinate across processes."""
    while not stop_requested.is_set():
        try:
            processed = await asyncio.to_thread(process_one_lab_job, session_factory)
            if processed:
                continue
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Lab execution queue iteration failed")
        await asyncio.sleep(POLL_SECONDS)


async def lab_recovery_worker(session_factory, stop_requested: asyncio.Event | None = None) -> None:
    """Run the configured number of queue consumers and recover expired leases."""
    stop_requested = stop_requested or asyncio.Event()
    consumers = [
        asyncio.create_task(_lab_recovery_loop(session_factory, stop_requested), name=f"lab-queue-{index + 1}")
        for index in range(settings.lab_execution_concurrency_limit)
    ]
    await asyncio.gather(*consumers)
