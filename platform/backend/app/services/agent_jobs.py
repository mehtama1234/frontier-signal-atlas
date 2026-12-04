"""Durable, leased execution requests for AgentOS DAG runs."""

import asyncio
import hashlib
import json
import logging
import threading
import time

from sqlalchemy import and_, or_, select, update
from sqlalchemy.dialects.postgresql import insert as postgres_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from ..db.models import (
    AgentJobCoordinatorRecord,
    AgentRunJobRecord,
    DepartmentRun,
    ProviderCallAttemptRecord,
    WorkNodeRecord,
)
from ..config import settings
from ..services.agent_dag import advance, nodes

logger = logging.getLogger(__name__)
JOB_LEASE_SECONDS = 90
QUEUED_RECOVERY_AGE_SECONDS = 2
WORKER_POLL_SECONDS = 2
_JOB_EXECUTION_SLOTS = threading.BoundedSemaphore(settings.agentos_global_concurrency_limit)


def ensure_agent_job_coordinator_slots(engine) -> None:
    """Provision enough shared lock rows for the configured database limit."""
    limit = settings.agentos_global_concurrency_limit
    dialect = engine.dialect.name
    if dialect == "postgresql":
        insert = postgres_insert(AgentJobCoordinatorRecord)
    elif dialect == "sqlite":
        insert = sqlite_insert(AgentJobCoordinatorRecord)
    else:
        raise RuntimeError(f"Unsupported AgentOS coordinator database: {dialect}")
    with engine.begin() as connection:
        for lock_id in range(1, limit + 1):
            connection.execute(
                insert.values(lock_id=lock_id).on_conflict_do_nothing(
                    index_elements=[AgentJobCoordinatorRecord.lock_id]
                )
            )


def _canonical_digest(value: object) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def enqueue_agent_job(db, run_id: str, execution_context: dict) -> AgentRunJobRecord:
    now = time.time()
    job = AgentRunJobRecord(
        run_id=run_id,
        status="queued",
        execution_context_json=execution_context,
        context_sha256=_canonical_digest(execution_context),
        attempts=0,
        lease_expires_at=None,
        updated_at=now,
    )
    db.add(job)
    return job


def _append_run_event(run: DepartmentRun, entry: dict) -> None:
    run.events = [*(run.events or []), entry]


def _finish_failed_job(session_factory, run_id: str, message: str) -> None:
    with session_factory() as db:
        job = db.get(AgentRunJobRecord, run_id)
        run = db.get(DepartmentRun, run_id)
        if job is None or run is None:
            return
        job.status = "failed"
        job.lease_expires_at = None
        job.updated_at = time.time()
        job.last_error = message[:1000]
        run.status = "halted"
        _append_run_event(run, {
            "event_type": "agent_job_failed",
            "reason": message[:1000],
            "job_attempt": job.attempts,
            "execution_context_sha256": job.context_sha256,
        })
        db.commit()


def _finish_failed_replay_comparison(session_factory, run_id: str, message: str) -> None:
    with session_factory() as db:
        job = db.get(AgentRunJobRecord, run_id)
        run = db.get(DepartmentRun, run_id)
        if job is None or run is None:
            return
        job.status = "failed"
        job.lease_expires_at = None
        job.updated_at = time.time()
        job.last_error = message[:1000]
        _append_run_event(run, {
            "event_type": "replay_comparison_failed",
            "reason": message[:1000],
            "job_attempt": job.attempts,
        })
        db.commit()


def _halt_uncertain_provider_execution(session_factory, run_id: str) -> bool:
    """Never repeat an external call whose output was not checkpointed to a node."""
    with session_factory() as db:
        attempts = list(db.scalars(
            select(ProviderCallAttemptRecord).where(ProviderCallAttemptRecord.run_id == run_id)
        ))
        if not attempts:
            return False
        extract = db.get(WorkNodeRecord, f"{run_id}:extract")
        if extract is None or extract.status == "passed":
            return False
        run = db.get(DepartmentRun, run_id)
        job = db.get(AgentRunJobRecord, run_id)
        if run is None or job is None:
            return True
        extract.status = "escalated"
        extract.gate_log = (extract.gate_log or "") + (
            "Stopped after restart: a provider call was reserved, but its output was not checkpointed. "
            "The call may have completed; automatic retry is unsafe.\n"
        )
        run.status = "halted"
        job.status = "completed"
        job.lease_expires_at = None
        job.updated_at = time.time()
        _append_run_event(run, {
            "event_type": "provider_call_recovery_escalated",
            "node_id": extract.id,
            "provider_attempt_ids": [attempt.id for attempt in attempts],
            "reason": "provider outcome or artifact checkpoint is uncertain after worker restart; no retry issued",
        })
        db.commit()
        return True


def _execute_agent_job_with_lease(run_id: str, session_factory) -> bool:
    now = time.time()
    lease_until = now + JOB_LEASE_SECONDS
    with session_factory() as db:
        eligible = or_(
            AgentRunJobRecord.status == "queued",
            and_(
                AgentRunJobRecord.status == "running",
                AgentRunJobRecord.lease_expires_at.is_not(None),
                AgentRunJobRecord.lease_expires_at <= now,
            ),
        )
        result = db.execute(
            update(AgentRunJobRecord)
            .where(AgentRunJobRecord.run_id == run_id, eligible)
            .values(
                status="running",
                attempts=AgentRunJobRecord.attempts + 1,
                lease_expires_at=lease_until,
                updated_at=now,
                last_error=None,
            )
        )
        if not result.rowcount:
            db.rollback()
            return False
        job = db.get(AgentRunJobRecord, run_id)
        run = db.get(DepartmentRun, run_id)
        if job is None or run is None:
            db.rollback()
            return False
        context = job.execution_context_json
        context_sha256 = job.context_sha256
        job_attempt = job.attempts
        blueprint_id = run.blueprint_id
        _append_run_event(run, {
            "event_type": "agent_job_claimed",
            "job_attempt": job_attempt,
            "lease_expires_at": lease_until,
            "execution_context_sha256": context_sha256,
        })
        db.commit()

    try:
        if not isinstance(context, dict) or _canonical_digest(context) != context_sha256:
            raise ValueError("persisted execution context digest mismatch")
        if blueprint_id == "research-paper-to-mml" and _halt_uncertain_provider_execution(session_factory, run_id):
            return True
        replay_comparison = context.get("replay_comparison")
        advance_context = {key: value for key, value in context.items() if key != "replay_comparison"}
        advance(run_id, **advance_context)
    except Exception as exc:
        logger.exception("AgentOS job %s failed", run_id)
        _finish_failed_job(session_factory, run_id, f"{type(exc).__name__}: {exc}")
        return True

    if replay_comparison:
        try:
            compare_replay_runs(
                replay_comparison["source_run_id"],
                run_id,
                replay_comparison["input_sha256"],
                session_factory,
            )
        except Exception as exc:
            logger.exception("Replay comparison for AgentOS job %s failed", run_id)
            _finish_failed_replay_comparison(session_factory, run_id, f"{type(exc).__name__}: {exc}")
            return True

    with session_factory() as db:
        job = db.get(AgentRunJobRecord, run_id)
        run = db.get(DepartmentRun, run_id)
        if job is None or run is None:
            return True
        if run.status not in {"completed", "halted"}:
            job.status = "failed"
            job.last_error = f"DAG advance returned with unexpected run status {run.status}"
            run.status = "halted"
            _append_run_event(run, {
                "event_type": "agent_job_failed",
                "reason": job.last_error,
                "job_attempt": job.attempts,
            })
        else:
            job.status = "completed"
            _append_run_event(run, {
                "event_type": "agent_job_completed",
                "job_attempt": job.attempts,
                "run_status": run.status,
            })
        job.lease_expires_at = None
        job.updated_at = time.time()
        db.commit()
    return True


def execute_agent_job(run_id: str, session_factory) -> bool:
    """Run one job within the configured process and shared-DB execution limits."""
    if not _JOB_EXECUTION_SLOTS.acquire(blocking=False):
        return False
    coordinator = None
    try:
        coordinator = session_factory()
        if coordinator.get_bind().dialect.name == "postgresql":
            # Hold this row lock in a separate transaction for the entire job.
            # PostgreSQL releases it immediately if the worker process dies.
            lock_row = coordinator.scalar(
                select(AgentJobCoordinatorRecord.lock_id)
                .where(AgentJobCoordinatorRecord.lock_id <= settings.agentos_global_concurrency_limit)
                .order_by(AgentJobCoordinatorRecord.lock_id)
                .limit(1)
                .with_for_update(skip_locked=True)
            )
            if lock_row is None:
                coordinator.rollback()
                return False
        else:
            # SQLite is the single-process development/test path. It cannot
            # provide the cross-process gate used by production PostgreSQL.
            coordinator.close()
            coordinator = None
        return _execute_agent_job_with_lease(run_id, session_factory)
    finally:
        if coordinator is not None:
            coordinator.rollback()
            coordinator.close()
        _JOB_EXECUTION_SLOTS.release()


def requeue_approved_run(db, run_id: str) -> AgentRunJobRecord:
    job = db.get(AgentRunJobRecord, run_id)
    if job is None:
        raise ValueError("run has no persisted AgentOS execution context and cannot be resumed")
    job.status = "queued"
    job.lease_expires_at = None
    job.updated_at = time.time()
    job.last_error = None
    return job


def set_replay_comparison_context(db, replay_run_id: str, source_run_id: str, input_sha256: str) -> None:
    job = db.get(AgentRunJobRecord, replay_run_id)
    if job is None or job.status != "queued":
        raise ValueError("replay run has no queued durable job")
    context = dict(job.execution_context_json)
    context["replay_comparison"] = {
        "source_run_id": source_run_id,
        "input_sha256": input_sha256,
    }
    job.execution_context_json = context
    job.context_sha256 = _canonical_digest(context)
    job.updated_at = time.time()
    run = db.get(DepartmentRun, replay_run_id)
    if run is not None:
        _append_run_event(run, {
            "event_type": "agent_job_context_updated",
            "context_sha256": job.context_sha256,
            "reason": "replay comparison source pinned for durable completion",
            "replay_source_run_id": source_run_id,
            "replay_input_sha256": input_sha256,
        })


def compare_replay_runs(source_run_id: str, replay_run_id: str, input_sha256: str, session_factory) -> None:
    """Persist an idempotent replay comparison after the replay DAG completes."""
    with session_factory() as db:
        source_run = db.get(DepartmentRun, source_run_id)
        replay_run = db.get(DepartmentRun, replay_run_id)
        if source_run is None or replay_run is None:
            raise ValueError("replay comparison source or replay run is missing")
        existing = next((
            event for event in (replay_run.events or [])
            if event.get("event_type") == "replay_comparison"
            and event.get("source_run_id") == source_run_id
            and event.get("input_sha256") == input_sha256
        ), None)
        if existing:
            return
        source_nodes = nodes(db, source_run_id)
        replay_nodes = nodes(db, replay_run_id)
        source_by_role = {node.role: node for node in source_nodes}
        replay_by_role = {node.role: node for node in replay_nodes}

        def output_digest(node):
            if node.output_json is None:
                return None
            canonical = json.dumps(node.output_json, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

        node_comparisons = []
        for role in sorted(set(source_by_role) | set(replay_by_role)):
            source_node, replay_node = source_by_role.get(role), replay_by_role.get(role)
            source_digest = output_digest(source_node) if source_node else None
            replay_digest = output_digest(replay_node) if replay_node else None
            node_comparisons.append({
                "role": role,
                "source_gate_status": source_node.status if source_node else None,
                "replay_gate_status": replay_node.status if replay_node else None,
                "source_output_sha256": source_digest,
                "replay_output_sha256": replay_digest,
                "outputs_match": source_digest == replay_digest,
                "gate_status_matches": bool(source_node and replay_node and source_node.status == replay_node.status),
            })
        source_budget = next((e.get("budget", {}) for e in (source_run.events or []) if e.get("event_type") == "budget_configured"), {})
        replay_budget = next((e.get("budget", {}) for e in (replay_run.events or []) if e.get("event_type") == "budget_configured"), {})
        source_events, replay_events = source_run.events or [], replay_run.events or []
        replay_run.events = [*(replay_run.events or []), {
            "event_type": "replay_comparison",
            "source_run_id": source_run_id,
            "input_sha256": input_sha256,
            "outputs_match": all(item["outputs_match"] for item in node_comparisons),
            "gate_results_match": all(item["gate_status_matches"] for item in node_comparisons),
            "nodes": node_comparisons,
            "resource_use": {
                "source_verifier_steps_used": sum(1 for item in source_events if item.get("status") == "verifying" and item.get("node_id")),
                "replay_verifier_steps_used": sum(1 for item in replay_events if item.get("status") == "verifying" and item.get("node_id")),
                "source_provider_calls_used": sum(1 for item in source_events if item.get("event_type") == "provider_call_attempt"),
                "replay_provider_calls_used": sum(1 for item in replay_events if item.get("event_type") == "provider_call_attempt"),
                "source_external_writes_used": sum(1 for item in source_events if item.get("event_type") == "external_write_attempt"),
                "replay_external_writes_used": sum(1 for item in replay_events if item.get("event_type") == "external_write_attempt"),
                "source_verifier_steps_budget": source_budget.get("max_verifier_steps"),
                "replay_verifier_steps_budget": replay_budget.get("max_verifier_steps"),
                "source_provider_calls_budget": source_budget.get("provider_calls", source_budget.get("max_provider_calls_per_run")),
                "replay_provider_calls_budget": replay_budget.get("provider_calls", replay_budget.get("max_provider_calls_per_run")),
                "source_external_writes_budget": source_budget.get("external_writes"),
                "replay_external_writes_budget": replay_budget.get("external_writes"),
                "wall_time": "unavailable",
            },
            "comparison_policy": "canonical_node_output_hash_gate_status_and_recorded_local_budgets_v1",
        }]
        db.commit()


async def recovery_worker(session_factory) -> None:
    """Recover abandoned queued/expired jobs; the DB lease elects one worker."""
    while True:
        try:
            now = time.time()
            queued_cutoff = now - QUEUED_RECOVERY_AGE_SECONDS
            with session_factory() as db:
                run_id = db.scalar(
                    select(AgentRunJobRecord.run_id)
                    .where(or_(
                        and_(AgentRunJobRecord.status == "queued", AgentRunJobRecord.updated_at <= queued_cutoff),
                        and_(
                            AgentRunJobRecord.status == "running",
                            AgentRunJobRecord.lease_expires_at.is_not(None),
                            AgentRunJobRecord.lease_expires_at <= now,
                        ),
                    ))
                    .order_by(AgentRunJobRecord.updated_at, AgentRunJobRecord.run_id)
                    .limit(1)
                )
            if run_id:
                processed = await asyncio.to_thread(execute_agent_job, run_id, session_factory)
                if processed:
                    continue
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("AgentOS recovery worker iteration failed")
        await asyncio.sleep(WORKER_POLL_SECONDS)


def quarantine_untracked_running_runs(session_factory) -> int:
    """Mark pre-queue or corrupted running rows as halted instead of implying recoverability."""
    with session_factory() as db:
        runs = list(db.scalars(
            select(DepartmentRun)
            .outerjoin(AgentRunJobRecord, AgentRunJobRecord.run_id == DepartmentRun.id)
            .where(DepartmentRun.status == "running", AgentRunJobRecord.run_id.is_(None))
        ))
        for run in runs:
            run.status = "halted"
            _append_run_event(run, {
                "event_type": "agent_job_missing_context",
                "reason": "This run predates durable AgentOS job context or its job record is missing; automatic resume is unsafe.",
            })
        if runs:
            db.commit()
        return len(runs)
