"""Tenant-scoped operational summaries and explicit queue controls."""

import hashlib
import json
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StrictBool
import httpx
from fastapi.responses import Response
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError

from ..db.models import (
    AgentRunJobRecord,
    DepartmentRun,
    LabExecutionEvent,
    LabExecutionDispositionRecord,
    LabDefinition,
    LabExecutionJobRecord,
    LabExecutionQueueStateRecord,
    LabExecutionRecord,
    LabAuditReviewDecisionRecord,
    LabAuditDispositionLinkRecord,
    LabAuditReviewPacketRecord,
    HardwareEvidenceCandidateLinkRecord,
    PublicationOutboxRecord,
    ProviderCallAttemptRecord,
    ProviderCallResultRecord,
    PublicationDeliveryEventRecord,
    WatchlistAgentRunLinkRecord,
    WatchlistObservationRecord,
    WatchlistPublicationOutboxRecord,
    WorkNodeRecord,
    verified_agent_run_event_records,
)
from ..db.session import session
from ..config import settings
from ..services.agent_jobs import _stored_tenant_limit
from ..services.reviewer_auth import atlas_principal_capabilities, atlas_principal_tenant, require_atlas_capability
from ..services.lab_jobs import enqueue_lab_job, set_lab_queue_mode_in_session
from ..services.lab_audit_verifier import verify as verify_lab_audit

router = APIRouter(prefix="/operations")
MAX_LAB_AUDIT_EXPORT_EXECUTIONS = 500


def _canonical_json(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _sha256_json(value) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


class LabReplayRequest(BaseModel):
    acknowledge_possible_duplicate: StrictBool


class LabAuditPacketUpload(BaseModel):
    archive: dict


class LabAuditPacketReview(BaseModel):
    decision: str = Field(pattern="^(accept_for_internal_review|request_changes)$")
    rationale: str = Field(min_length=12, max_length=2000)


def _iso(value):
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()


def _utc(value):
    if value is None:
        return None
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def _delivery_event_is_intact(row) -> bool:
    created_at = _iso(row.created_at)
    material = {
        "proposal_type": row.proposal_type,
        "proposal_id": row.proposal_id,
        "event": row.event_json,
        "created_at": created_at,
    }
    if row.tenant_id != "legacy":
        material["tenant_id"] = row.tenant_id
    if row.recorded_by is not None:
        material["recorded_by"] = row.recorded_by
    canonical = json.dumps(material, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest() == row.event_sha256


def _lab_worker_snapshot(db, tenant_id: str, now: datetime):
    """Probe the private worker and summarize this tenant's most recent attempts."""
    worker_url = (settings.lab_worker_url or "").strip().rstrip("/")
    if not worker_url:
        health = {"status": "not_configured", "admission": "unknown", "active_executions": None,
                  "concurrency_limit": None, "capacity_scope": "unknown",
                  "capacity_note": f"Dedicated sandbox worker is not configured; the durable backend queue allows up to {settings.lab_execution_concurrency_limit} active lease(s)."}
    elif not settings.lab_worker_token:
        health = {"status": "misconfigured", "admission": "unknown", "active_executions": None,
                  "concurrency_limit": 1, "capacity_scope": "single_worker_process",
                  "capacity_note": "Worker URL is configured but its service credential is missing."}
    else:
        try:
            response = httpx.get(worker_url + "/internal/health", timeout=1.0, trust_env=False)
            response.raise_for_status()
            payload = response.json()
            if (
                not isinstance(payload, dict)
                or payload.get("status") != "ok"
                or payload.get("capacity_scope") != "single_worker_process"
                or payload.get("admission") not in {"available", "busy"}
                or type(payload.get("active_executions")) is not int
                or type(payload.get("concurrency_limit")) is not int
                or payload["active_executions"] < 0
                or payload["concurrency_limit"] < 1
                or payload["active_executions"] > payload["concurrency_limit"]
            ):
                raise ValueError("Unexpected worker health response")
            health = {"status": "healthy", "admission": payload.get("admission", "unknown"),
                      "active_executions": payload.get("active_executions"),
                      "concurrency_limit": payload.get("concurrency_limit"),
                      "capacity_scope": payload["capacity_scope"],
                      "capacity_note": f"Sandbox capacity applies within one worker process; the durable backend queue allows up to {settings.lab_execution_concurrency_limit} active lease(s)."}
        except (httpx.HTTPError, ValueError, TypeError, AttributeError):
            health = {"status": "unavailable", "admission": "unknown", "active_executions": None,
                      "concurrency_limit": 1, "capacity_scope": "single_worker_process",
                      "capacity_note": "The configured worker probe failed; capacity is unknown until the worker is reachable."}

    events = db.scalars(
        select(LabExecutionEvent)
        .where(LabExecutionEvent.tenant_id == tenant_id)
        .order_by(LabExecutionEvent.created_at.desc(), LabExecutionEvent.id.desc())
        .limit(500)
    )
    attempts = {}
    for event in events:
        item = attempts.setdefault(event.execution_id, {
            "execution_id": event.execution_id, "lab_id": event.lab_id,
            "status": event.status, "updated_at": event.created_at,
            "reason": event.reason,
        })
    cutoff = now.timestamp() - 30
    queue_jobs = list(db.scalars(
        select(LabExecutionJobRecord)
        .where(
            LabExecutionJobRecord.tenant_id == tenant_id,
            LabExecutionJobRecord.status.in_(["queued", "running", "completed", "failed", "rejected", "timed_out"]),
        )
    ))
    valid_running_leases = {
        job.id for job in queue_jobs
        if job.status == "running" and job.lease_expires_at is not None and job.lease_expires_at > now.timestamp()
    }
    for item in attempts.values():
        if item["status"] == "running":
            try:
                started = datetime.fromisoformat(item["updated_at"])
                if started.tzinfo is None:
                    started = started.replace(tzinfo=timezone.utc)
                if started.timestamp() < cutoff and item["execution_id"] not in valid_running_leases:
                    item["status"] = "interrupted"
                    item["reason"] = "Worker stopped before recording a terminal event"
            except (TypeError, ValueError):
                item["status"] = "unknown"
                item["reason"] = "Lifecycle timestamp could not be interpreted"
    recent = sorted(attempts.values(), key=lambda item: item["updated_at"], reverse=True)
    attention = [item for item in recent if item["status"] in {"rejected", "failed", "timed_out", "interrupted", "unknown"}]
    statuses = ("queued", "running", "completed", "rejected", "failed", "timed_out", "interrupted", "unknown")
    queued_jobs = sorted(
        (job for job in queue_jobs if job.status == "queued"),
        key=lambda job: (job.created_at, job.id),
    )
    queued_count = len(queued_jobs)
    running_count = sum(job.status == "running" for job in queue_jobs)
    queue_state = db.get(LabExecutionQueueStateRecord, 1)
    all_active_leases = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
        LabExecutionJobRecord.status == "running",
        LabExecutionJobRecord.lease_expires_at > now.timestamp(),
    )) or 0
    replayed_sources = {job.replay_of_execution_id for job in queue_jobs if job.replay_of_execution_id}
    disposition_by_source = {
        row.source_execution_id: row for row in db.scalars(select(LabExecutionDispositionRecord).where(
            LabExecutionDispositionRecord.tenant_id == tenant_id,
        ))
    }
    replays_by_source = {}
    for job in queue_jobs:
        if job.replay_of_execution_id:
            replays_by_source.setdefault(job.replay_of_execution_id, []).append(job)
    replay_disposition_items = []
    for source in sorted(queue_jobs, key=lambda job: (job.updated_at, job.id), reverse=True):
        if source.recovery_state != "terminal_outcome_unknown":
            continue
        replays = sorted(replays_by_source.get(source.id, []), key=lambda job: (job.updated_at, job.id), reverse=True)
        replay = replays[0] if replays else None
        disposition = disposition_by_source.get(source.id)
        if disposition:
            decision_status = "recorded"
        elif replay is None:
            decision_status = "awaiting_replay"
        elif replay.status in {"queued", "running"}:
            decision_status = "awaiting_replay_completion"
        else:
            decision_status = "awaiting_disposition"
        replay_disposition_items.append({
            "source_execution_id": source.id,
            "lab_id": source.lab_id,
            "source_status": source.status,
            "replay_execution_id": disposition.replay_execution_id if disposition else (replay.id if replay else None),
            "replay_status": replay.status if replay else None,
            "decision_status": decision_status,
            "outcome": disposition.outcome if disposition else None,
            "rationale": disposition.rationale if disposition else None,
            "recorded_by": disposition.created_by if disposition else None,
            "recorded_at": disposition.created_at if disposition else None,
            "source_metrics_sha256": disposition.source_metrics_sha256 if disposition else None,
            "replay_metrics_sha256": disposition.replay_metrics_sha256 if disposition else None,
            "review_href": f"/labs#lab-run-{source.id}",
        })
        if len(replay_disposition_items) >= 10:
            break
    recovery_items = [
        {
            "execution_id": job.id,
            "lab_id": job.lab_id,
            "attempts": job.attempts,
            "failure_class": job.last_failure_class or (
                "backend_lost_during_execution"
                if job.status == "running" and (job.lease_expires_at or 0) <= now.timestamp() else None
            ),
            "decision": (
                "lease_expired_pending_reclaim"
                if job.recovery_state in {None, "none"} and job.status == "running"
                and (job.lease_expires_at or 0) <= now.timestamp()
                else job.recovery_state
            ),
            "replay_of_execution_id": job.replay_of_execution_id,
            "replay_available": (
                job.status in {"failed", "timed_out"}
                and job.recovery_state == "terminal_outcome_unknown"
                and job.id not in replayed_sources
            ),
            "reason": job.last_error or (
                "The lease expired before a result was recorded; the sandbox may have completed. A new attempt will be token-fenced."
                if job.recovery_state in {None, "none"} and job.status == "running"
                and (job.lease_expires_at or 0) <= now.timestamp()
                else "A retry completed successfully; inspect attempt history for the earlier ambiguous worker response."
                if job.recovery_state == "resolved_after_retry" else None
            ),
            "available_in_seconds": round(max(0.0, job.available_at - now.timestamp()), 2)
                if job.status == "queued" else None,
        }
        for job in sorted(queue_jobs, key=lambda item: (item.updated_at, item.id), reverse=True)
        if job.recovery_state not in {None, "none"}
        or (job.status == "running" and (job.lease_expires_at or 0) <= now.timestamp())
    ][:10]
    oldest_job = queued_jobs[0] if queued_jobs else None
    oldest_queued = None
    oldest_queued_age = 0.0
    if oldest_job is not None:
        try:
            created_at = datetime.fromisoformat(oldest_job.created_at)
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            oldest_queued_age = max(0.0, now.timestamp() - created_at.timestamp())
        except (TypeError, ValueError):
            oldest_queued_age = 0.0
        oldest_queued = {
            "execution_id": oldest_job.id,
            "lab_id": oldest_job.lab_id,
            "created_at": oldest_job.created_at,
            "age_seconds": round(oldest_queued_age, 3),
            "attempts": oldest_job.attempts,
            "available_in_seconds": round(max(0.0, oldest_job.available_at - now.timestamp()), 3),
        }
    health.update({
        "health_checked_at": now.isoformat(),
        "attempt_counts": {status: sum(item["status"] == status for item in attempts.values()) for status in statuses},
        "attempts_in_snapshot": len(attempts),
        "queue": {
            "queued": queued_count,
            "running": running_count,
            "execution_limit": settings.lab_execution_concurrency_limit,
            "drain_mode": queue_state.drain_mode if queue_state else "unknown",
            "drain_requested_at": datetime.fromtimestamp(queue_state.drain_requested_at, timezone.utc).isoformat()
                if queue_state and queue_state.drain_requested_at else None,
            "drain_requested_by": queue_state.drain_requested_by if queue_state else None,
            "drained": bool(queue_state and queue_state.drain_mode == "draining" and all_active_leases == 0),
            "active_slots": [
                {
                    "execution_id": job.id,
                    "lab_id": job.lab_id,
                    "attempt": job.attempts,
                    "lease_expires_at": datetime.fromtimestamp(job.lease_expires_at, timezone.utc).isoformat(),
                    "lease_seconds_remaining": round(max(0, job.lease_expires_at - now.timestamp()), 2),
                }
                for job in sorted(queue_jobs, key=lambda item: (item.updated_at, item.id))
                if job.status == "running" and job.lease_expires_at is not None and job.lease_expires_at > now.timestamp()
            ],
            "recovery_items": recovery_items,
            "replay_disposition_items": replay_disposition_items,
            "oldest_queued_age_seconds": round(oldest_queued_age, 3),
            "oldest_queued": oldest_queued,
            "dispatch_policy": "round_robin_tenant_fifo",
        },
        "recent_attention": [
            {"execution_id": item["execution_id"], "lab_id": item["lab_id"], "status": item["status"],
             "updated_at": item["updated_at"], "reason": item["reason"]}
            for item in attention[:10]
        ],
    })
    return health


@router.get("/summary")
def operations_summary(reviewer: str = Depends(require_atlas_capability("operations.read")), db=Depends(session)):
    """Return tenant-scoped counts plus actor-scoped shared ledger counts, never raw event content."""
    tenant_id = atlas_principal_tenant(reviewer)
    now = datetime.now(timezone.utc)
    now_epoch = now.timestamp()
    lab_worker = _lab_worker_snapshot(db, tenant_id, now)

    jobs = list(db.scalars(select(AgentRunJobRecord).where(AgentRunJobRecord.tenant_id == tenant_id)))
    runs = list(db.scalars(select(DepartmentRun).where(DepartmentRun.tenant_id == tenant_id)))
    nodes = list(db.scalars(select(WorkNodeRecord).where(WorkNodeRecord.tenant_id == tenant_id)))
    attempts = list(db.scalars(select(ProviderCallAttemptRecord).where(ProviderCallAttemptRecord.tenant_id == tenant_id)))
    results = list(db.scalars(select(ProviderCallResultRecord).where(ProviderCallResultRecord.tenant_id == tenant_id)))
    observations = list(db.scalars(select(WatchlistObservationRecord).where(WatchlistObservationRecord.tenant_id == tenant_id)))
    links = set(db.scalars(
        select(WatchlistAgentRunLinkRecord.observation_id)
        .join(WatchlistObservationRecord, WatchlistObservationRecord.id == WatchlistAgentRunLinkRecord.observation_id)
        .where(WatchlistObservationRecord.tenant_id == tenant_id)
    ))
    links.update(db.scalars(
        select(HardwareEvidenceCandidateLinkRecord.observation_id)
        .where(HardwareEvidenceCandidateLinkRecord.tenant_id == tenant_id)
    ))
    proposals = list(db.scalars(select(WatchlistPublicationOutboxRecord).where(
        WatchlistPublicationOutboxRecord.tenant_id == tenant_id,
    )))
    proposal_ids = {proposal.id for proposal in proposals}
    delivery_events = list(db.scalars(select(PublicationDeliveryEventRecord).where(
        PublicationDeliveryEventRecord.tenant_id == tenant_id,
        PublicationDeliveryEventRecord.proposal_type == "watchlist_observation_candidates",
        PublicationDeliveryEventRecord.proposal_id.in_(proposal_ids) if proposal_ids else False,
    )))
    shared_review_proposals = list(db.scalars(select(PublicationOutboxRecord).where(
        PublicationOutboxRecord.created_by == reviewer,
    )))
    shared_review_proposal_ids = {proposal.id for proposal in shared_review_proposals}
    shared_review_events = list(db.scalars(select(PublicationDeliveryEventRecord).where(
        PublicationDeliveryEventRecord.tenant_id == tenant_id,
        PublicationDeliveryEventRecord.proposal_type == "review_ledger",
        PublicationDeliveryEventRecord.proposal_id.in_(shared_review_proposal_ids) if shared_review_proposal_ids else False,
    )))

    queued = [job for job in jobs if job.status == "queued"]
    running = [job for job in jobs if job.status == "running"]
    expired = [job for job in running if job.lease_expires_at is not None and job.lease_expires_at <= now_epoch]
    queued_ages = [max(0.0, now_epoch - job.updated_at) for job in queued]
    run_statuses = {status: sum(run.status == status for run in runs) for status in ("completed", "halted", "aborted", "running")}
    verifier_failures = [node for node in nodes if node.status in {"failed", "escalated"}]
    budget_exhaustions = [node for node in verifier_failures if "budget" in (node.gate_log or "").lower()]
    try:
        run_event_records = {run.id: verified_agent_run_event_records(db, run) for run in runs}
    except ValueError as exc:
        raise HTTPException(409, "AgentOS run event history failed integrity verification") from exc
    run_events = {run_id: [record.event_json for record in records] for run_id, records in run_event_records.items()}
    runs_by_id = {run.id: run for run in runs}
    recovery_queue = []
    for job in sorted(expired, key=lambda item: (item.lease_expires_at or 0, item.run_id))[:20]:
        run = runs_by_id.get(job.run_id)
        if run is None:
            continue
        history = run_event_records.get(run.id, [])
        latest = history[-1] if history else None
        recovery_queue.append({
            "run_id": run.id,
            "run_name": run.name,
            "created_by": run.created_by,
            "attempts": job.attempts,
            "lease_expires_at": job.lease_expires_at,
            "expired_for_seconds": round(max(0.0, now_epoch - (job.lease_expires_at or now_epoch)), 3),
            "latest_event_type": (latest.event_json or {}).get("event_type") if latest else None,
            "latest_event_sequence": latest.sequence if latest else None,
            "latest_event_sha256": latest.event_sha256 if latest else None,
        })
    wall_time_exhaustions = sum(
        1 for events in run_events.values() for entry in events
        if entry.get("event_type") == "run_wall_time_budget_exhausted"
    )
    active_budget_remaining = [
        max(0.0, float(job.execution_context_json.get("max_run_wall_time_seconds", 120))
            - float(job.active_wall_time_seconds or 0.0)
            - max(0.0, now_epoch - job.active_started_at))
        for job in jobs if job.active_started_at is not None
    ]
    failed_results = sum(row.status == "raised" for row in results)
    tenant_concurrency_limit_effective = _stored_tenant_limit(db)

    valid_events = [event for event in delivery_events if _delivery_event_is_intact(event)]
    event_payloads = [event.event_json for event in valid_events]
    valid_report_proposal_ids = {event.proposal_id for event in valid_events}
    valid_shared_review_events = [event for event in shared_review_events if _delivery_event_is_intact(event)]
    shared_review_event_payloads = [event.event_json for event in valid_shared_review_events]
    shared_review_report_proposal_ids = {event.proposal_id for event in valid_shared_review_events}
    linked_observations = [row for row in observations if row.id in links]
    source_pinned = [row for row in observations if bool((row.source_url or "").strip()) and bool((row.evidence or "").strip())]
    event_times = [event.created_at for event in valid_events + valid_shared_review_events if event.created_at is not None]
    observation_times = [row.created_at for row in observations if row.created_at is not None]
    run_times = [row.created_at for row in runs if row.created_at is not None]
    latest_evidence = max((_utc(value) for value in observation_times + run_times), default=None)

    return {
        "as_of": now.isoformat(),
        "evidence_class": "tenant_scoped_operational_snapshot",
        "agent_jobs": {
            "queued": len(queued),
            "running": len(running),
            "failed": sum(job.status == "failed" for job in jobs),
            "expired_leases": len(expired),
            "expired_lease_recovery_queue": recovery_queue,
            "expired_lease_recovery_queue_truncated": len(expired) > len(recovery_queue),
            "oldest_queued_age_seconds": round(max(queued_ages, default=0.0), 3),
            "run_statuses": run_statuses,
            "verifier_failures": len(verifier_failures),
            "budget_exhaustions": len(budget_exhaustions),
            "active_wall_time_runs": len(active_budget_remaining),
            "wall_time_budget_exhaustions": wall_time_exhaustions,
            "lowest_active_run_budget_remaining_seconds": round(min(active_budget_remaining), 3) if active_budget_remaining else None,
            "provider_attempts_reserved": len(attempts),
            "provider_results_returned": sum(row.status == "returned" for row in results),
            "provider_results_raised": failed_results,
            "tenant_concurrency_limit": settings.agentos_tenant_concurrency_limit,
            "tenant_concurrency_limit_effective": tenant_concurrency_limit_effective,
            "tenant_concurrency_scope": (
                "postgresql_database" if tenant_concurrency_limit_effective is not None
                and db.get_bind().dialect.name == "postgresql" else
                "current_process" if tenant_concurrency_limit_effective is not None else "disabled"
            ),
        },
        "lab_worker": lab_worker,
        "can_manage_lab_queue": (
            "operations.manage" in (atlas_principal_capabilities(reviewer) or frozenset())
            or settings.allow_unauthenticated_reviewer_actions
        ),
        "publication": {
            "tenant_watchlist_proposals": len(proposals),
            "proposals_without_delivery_report": sum(
                proposal.id not in valid_report_proposal_ids
                for proposal in proposals
            ),
            "publisher_failures": sum(event.get("status") == "failed" for event in event_payloads),
            "publisher_successes": sum(event.get("status") == "published" for event in event_payloads),
            "ci_failures": sum(event.get("ci_status") == "failure" for event in event_payloads),
            "ci_pending": sum(event.get("ci_status") == "pending" for event in event_payloads),
            "ci_successes": sum(event.get("ci_status") == "success" for event in event_payloads),
            "publisher_result_source": "operator_reported_publisher_result",
            "authenticated_ci_event_count": sum(event.get("observation") == "github_hmac_authenticated_workflow_run" for event in event_payloads),
            "event_integrity_failures": len(delivery_events) - len(valid_events),
            "shared_review_ledger_proposals_created_by_principal": len(shared_review_proposals),
            "shared_review_ledger_proposals_without_tenant_delivery_report": sum(
                proposal.id not in shared_review_report_proposal_ids for proposal in shared_review_proposals
            ),
            "shared_review_ledger_publisher_failures": sum(event.get("status") == "failed" for event in shared_review_event_payloads),
            "shared_review_ledger_publisher_successes": sum(event.get("status") == "published" for event in shared_review_event_payloads),
            "shared_review_ledger_ci_failures": sum(event.get("ci_status") == "failure" for event in shared_review_event_payloads),
            "shared_review_ledger_ci_pending": sum(event.get("ci_status") == "pending" for event in shared_review_event_payloads),
            "shared_review_ledger_ci_successes": sum(event.get("ci_status") == "success" for event in shared_review_event_payloads),
            "shared_review_ledger_event_integrity_failures": len(shared_review_events) - len(valid_shared_review_events),
        },
        "evidence": {
            "tenant_candidate_observations": len(observations),
            "observations_with_source_and_evidence": len(source_pinned),
            "observations_with_run_or_hardware_link": len(linked_observations),
            "latest_observation_or_run_at": _iso(latest_evidence),
            "latest_activity_age_seconds": round(max(0.0, now_epoch - latest_evidence.timestamp()), 3) if latest_evidence else None,
            "latest_publication_event_at": _iso(max((_utc(value) for value in event_times), default=None)),
        },
        "limits": [
            "This snapshot describes database records visible to the authenticated tenant at one time.",
            "Queue age is operational observation, not an SLO; completed work and publication events are not external performance evidence.",
            "Shared review-ledger proposal counts include only proposals created by this mapped principal; delivery events are additionally scoped to this tenant. Legacy proposals with unknown creators are omitted.",
        ],
    }


@router.get("/labs/audit-export")
def export_lab_audit(
    reviewer: str = Depends(require_atlas_capability("operations.read")),
    db=Depends(session),
):
    """Download a bounded, tenant-owned lab attempt and replay disposition archive."""
    tenant_id = atlas_principal_tenant(reviewer)
    total_executions = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
        LabExecutionJobRecord.tenant_id == tenant_id,
    )) or 0
    total_tenant_events = db.scalar(select(func.count()).select_from(LabExecutionEvent).where(
        LabExecutionEvent.tenant_id == tenant_id,
    )) or 0
    total_tenant_dispositions = db.scalar(select(func.count()).select_from(LabExecutionDispositionRecord).where(
        LabExecutionDispositionRecord.tenant_id == tenant_id,
    )) or 0
    jobs = list(db.scalars(
        select(LabExecutionJobRecord)
        .where(LabExecutionJobRecord.tenant_id == tenant_id)
        .order_by(LabExecutionJobRecord.created_at.desc(), LabExecutionJobRecord.id.desc())
        .limit(MAX_LAB_AUDIT_EXPORT_EXECUTIONS + 1)
    ))
    truncated = len(jobs) > MAX_LAB_AUDIT_EXPORT_EXECUTIONS
    jobs = jobs[:MAX_LAB_AUDIT_EXPORT_EXECUTIONS]
    job_ids = [job.id for job in jobs]
    job_id_set = set(job_ids)
    events_by_execution = {}
    if job_ids:
        events = db.scalars(
            select(LabExecutionEvent)
            .where(LabExecutionEvent.tenant_id == tenant_id, LabExecutionEvent.execution_id.in_(job_ids))
            .order_by(LabExecutionEvent.execution_id, LabExecutionEvent.created_at, LabExecutionEvent.id)
        )
        for row in events:
            event_data = {
                "event_id": row.id, "created_at": row.created_at,
                "created_by": row.created_by, "status": row.status,
                "reason": row.reason,
            }
            event_data["event_sha256"] = _sha256_json(event_data)
            events_by_execution.setdefault(row.execution_id, []).append(event_data)
    results = {row.id: row for row in db.scalars(select(LabExecutionRecord).where(
        LabExecutionRecord.tenant_id == tenant_id,
        LabExecutionRecord.id.in_(job_ids) if job_ids else False,
    ))}
    dispositions = list(db.scalars(select(LabExecutionDispositionRecord).where(
        LabExecutionDispositionRecord.tenant_id == tenant_id,
        or_(
            LabExecutionDispositionRecord.source_execution_id.in_(job_ids),
            LabExecutionDispositionRecord.replay_execution_id.in_(job_ids),
        ) if job_ids else False,
    ).order_by(LabExecutionDispositionRecord.source_execution_id)))
    dispositions_by_source = {row.source_execution_id: row for row in dispositions}
    dispositions_by_replay = {row.replay_execution_id: row for row in dispositions}
    included_disposition_ids = set()
    entries = []
    for job in jobs:
        result = results.get(job.id)
        result_data = None
        if result is not None:
            result_data = {
                "metrics": result.metrics_json,
                "takeaway": result.takeaway,
                "created_at": result.created_at,
                "created_by": result.created_by,
                "evidence_class": "deterministic_local_lab_simulation",
                "metrics_sha256": _sha256_json(result.metrics_json),
            }
        disposition = dispositions_by_source.get(job.id)
        if disposition is None:
            candidate_disposition = dispositions_by_replay.get(job.id)
            if candidate_disposition and candidate_disposition.source_execution_id not in job_id_set:
                disposition = candidate_disposition
        disposition_data = ({
            "id": disposition.id,
            "source_execution_id": disposition.source_execution_id,
            "replay_execution_id": disposition.replay_execution_id,
            "outcome": disposition.outcome,
            "rationale": disposition.rationale,
            "created_by": disposition.created_by,
            "created_at": disposition.created_at,
            "source_metrics_sha256": disposition.source_metrics_sha256,
            "replay_metrics_sha256": disposition.replay_metrics_sha256,
        } if disposition else None)
        if disposition:
            included_disposition_ids.add(disposition.id)
        entry = {
            "execution_id": job.id,
            "tenant_id": tenant_id,
            "lab_id": job.lab_id,
            "created_by": job.created_by,
            "created_at": job.created_at,
            "status": job.status,
            "attempts": job.attempts,
            "last_failure_class": job.last_failure_class,
            "recovery_state": job.recovery_state,
            "replay_of_execution_id": job.replay_of_execution_id,
            "events": events_by_execution.get(job.id, []),
            "result": result_data,
            "disposition": disposition_data,
        }
        entry["entry_sha256"] = _sha256_json(entry)
        entries.append(entry)
    payload = {
        "format": "signal-desk-lab-audit-payload-v1",
        "schema_version": 1,
        "tenant_id": tenant_id,
        "evidence_class": "deterministic_local_lab_simulation",
        "entries": entries,
    }
    included_event_count = sum(len(entry["events"]) for entry in entries)
    truncated = truncated or total_tenant_events > included_event_count or total_tenant_dispositions > len(included_disposition_ids)
    manifest_core = {
        "format": "signal-desk-lab-audit-manifest-v1",
        "digest_algorithm": "sha256",
        "canonicalization": "utf8-json-sort-keys-compact-v1",
        "payload_sha256": _sha256_json(payload),
        "entries_sha256": _sha256_json(entries),
        "included_execution_count": len(entries),
        "total_tenant_execution_count": total_executions,
        "included_event_count": included_event_count,
        "total_tenant_event_count": total_tenant_events,
        "included_disposition_count": len(included_disposition_ids),
        "total_tenant_disposition_count": total_tenant_dispositions,
        "truncated": truncated,
        "execution_limit": MAX_LAB_AUDIT_EXPORT_EXECUTIONS,
    }
    manifest = {**manifest_core, "manifest_sha256": _sha256_json(manifest_core)}
    export = {
        "payload": payload,
        "manifest": manifest,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    return Response(
        content=_canonical_json(export),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="lab-audit-{manifest["payload_sha256"][:16]}.json"'},
    )


@router.post("/labs/drain")
def drain_lab_queue(
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    """Stop new lab claims and let currently leased sandboxes finish."""
    return set_lab_queue_mode_in_session(db, mode="draining", actor=reviewer)


def _audit_packet_row(db, row: LabAuditReviewPacketRecord, reviewer: str) -> dict:
    decisions = list(db.scalars(select(LabAuditReviewDecisionRecord).where(
        LabAuditReviewDecisionRecord.packet_id == row.id,
        LabAuditReviewDecisionRecord.tenant_id == row.tenant_id,
    ).order_by(LabAuditReviewDecisionRecord.created_at, LabAuditReviewDecisionRecord.id)))
    latest = decisions[-1] if decisions else None
    links = list(db.scalars(select(LabAuditDispositionLinkRecord).where(
        LabAuditDispositionLinkRecord.packet_id == row.id,
        LabAuditDispositionLinkRecord.tenant_id == row.tenant_id,
    ).order_by(LabAuditDispositionLinkRecord.created_at, LabAuditDispositionLinkRecord.id)))
    linked_dispositions = []
    for link in links:
        disposition = db.get(LabExecutionDispositionRecord, link.disposition_id)
        review = db.get(LabAuditReviewDecisionRecord, link.review_decision_id)
        disposition_digest = _lab_disposition_digest(disposition) if disposition else None
        review_digest = _lab_audit_review_digest(review) if review else None
        linked_dispositions.append({
            "link_id": link.id, "packet_id": link.packet_id,
            "source_execution_id": link.source_execution_id,
            "replay_execution_id": link.replay_execution_id,
            "disposition_id": link.disposition_id,
            "outcome": disposition.outcome if disposition else None,
            "linked_by": link.linked_by, "created_at": link.created_at,
            "packet_sha256": link.packet_sha256, "report_sha256": link.report_sha256,
            "review_decision_id": link.review_decision_id,
            "review_decision_sha256": link.review_decision_sha256,
            "disposition_sha256": link.disposition_sha256,
            "link_sha256": link.link_sha256,
            "integrity_valid": bool(
                disposition and review
                and disposition_digest == link.disposition_sha256
                and review_digest == link.review_decision_sha256
                and row.archive_sha256 == link.packet_sha256
                and row.report_sha256 == link.report_sha256
                and row.report_sha256 == _sha256_json(row.report_json)
                and row.evidence_class == "deterministic_local_lab_simulation"
                and review.decision == "accept_for_internal_review"
                and review.reviewer != row.uploaded_by
                and review.packet_sha256 == row.archive_sha256
                and review.report_sha256 == row.report_sha256
                and disposition.source_execution_id == link.source_execution_id
                and disposition.replay_execution_id == link.replay_execution_id
                and _sha256_json(_lab_audit_link_material(link)) == link.link_sha256
            ),
        })
    return {
        "id": row.id, "created_at": row.created_at, "uploaded_by": row.uploaded_by,
        "can_review": reviewer != row.uploaded_by,
        "archive_sha256": row.archive_sha256, "payload_sha256": row.payload_sha256,
        "manifest_sha256": row.manifest_sha256, "report_sha256": row.report_sha256,
        "report": row.report_json, "evidence_class": row.evidence_class,
        "entry_count": row.entry_count, "truncated": row.truncated,
        "latest_review": ({"id": latest.id, "reviewer": latest.reviewer, "decision": latest.decision,
                           "rationale": latest.rationale, "created_at": latest.created_at}
                          if latest else None),
        "review_history": [{"id": item.id, "reviewer": item.reviewer, "decision": item.decision,
                            "rationale": item.rationale, "created_at": item.created_at}
                           for item in decisions],
        "linked_dispositions": linked_dispositions,
        "limits": ["Integrity verification does not authenticate the archive producer or prove source evidence truth.",
                   "Packet review does not promote synthetic lab results into measurements or public claims."],
    }


def _lab_audit_review_digest(row: LabAuditReviewDecisionRecord) -> str:
    return _sha256_json({key: getattr(row, key) for key in (
        "id", "packet_id", "tenant_id", "reviewer", "decision", "rationale",
        "packet_sha256", "report_sha256", "created_at",
    )})


def _lab_disposition_digest(row: LabExecutionDispositionRecord) -> str:
    return _sha256_json(_lab_disposition_material(row))


def _lab_disposition_material(row: LabExecutionDispositionRecord) -> dict:
    return {key: getattr(row, key) for key in (
        "id", "source_execution_id", "replay_execution_id", "tenant_id", "created_by",
        "created_at", "outcome", "rationale", "source_metrics_sha256", "replay_metrics_sha256",
    )}


def _lab_disposition_archive_material(row: LabExecutionDispositionRecord) -> dict:
    material = _lab_disposition_material(row)
    material.pop("tenant_id")
    return material


def _lab_audit_link_material(row: LabAuditDispositionLinkRecord) -> dict:
    return {key: getattr(row, key) for key in (
        "id", "tenant_id", "packet_id", "disposition_id", "source_execution_id",
        "replay_execution_id", "linked_by", "created_at", "packet_sha256", "report_sha256",
        "review_decision_id", "review_decision_sha256", "disposition_sha256",
    )}


@router.get("/labs/audit-packets")
def list_lab_audit_packets(
    reviewer: str = Depends(require_atlas_capability("operations.read")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    rows = db.scalars(select(LabAuditReviewPacketRecord).where(
        LabAuditReviewPacketRecord.tenant_id == tenant_id,
    ).order_by(LabAuditReviewPacketRecord.created_at.desc(), LabAuditReviewPacketRecord.id).limit(20))
    return [_audit_packet_row(db, row, reviewer) for row in rows]


@router.post("/labs/audit-packets", status_code=201)
def create_lab_audit_packet(
    body: LabAuditPacketUpload,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    try:
        archive_json = _canonical_json(body.archive)
    except (TypeError, ValueError) as exc:
        raise HTTPException(422, "Audit archive must be finite, canonical JSON") from exc
    if len(archive_json.encode("utf-8")) > 8 * 1024 * 1024:
        raise HTTPException(413, "Audit archive exceeds the 8 MiB review-packet limit")
    report = verify_lab_audit(body.archive)
    if not report.get("valid"):
        raise HTTPException(422, {"message": "Audit archive failed independent digest verification", "errors": report.get("errors", [])[:50]})
    manifest = body.archive["manifest"]
    archive_sha256 = hashlib.sha256(archive_json.encode("utf-8")).hexdigest()
    report_sha256 = _sha256_json(report)
    existing = db.scalar(select(LabAuditReviewPacketRecord).where(
        LabAuditReviewPacketRecord.tenant_id == tenant_id,
        LabAuditReviewPacketRecord.archive_sha256 == archive_sha256,
    ))
    if existing:
        return _audit_packet_row(db, existing, reviewer)
    row = LabAuditReviewPacketRecord(
        id=str(uuid4()), tenant_id=tenant_id, uploaded_by=reviewer,
        created_at=datetime.now(timezone.utc).isoformat(), archive_sha256=archive_sha256,
        payload_sha256=manifest["payload_sha256"], manifest_sha256=manifest["manifest_sha256"],
        evidence_class=report["evidence_class"], report_json=report, report_sha256=report_sha256,
        archive_json=archive_json, entry_count=report["included_execution_count"],
        truncated=bool(report["truncated"]),
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(LabAuditReviewPacketRecord).where(
            LabAuditReviewPacketRecord.tenant_id == tenant_id,
            LabAuditReviewPacketRecord.archive_sha256 == archive_sha256,
        ))
        if existing is None:
            raise
        return _audit_packet_row(db, existing, reviewer)
    db.refresh(row)
    return _audit_packet_row(db, row, reviewer)


@router.get("/labs/audit-packets/{packet_id}/archive")
def download_lab_audit_packet_archive(
    packet_id: str,
    reviewer: str = Depends(require_atlas_capability("operations.read")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    row = db.scalar(select(LabAuditReviewPacketRecord).where(
        LabAuditReviewPacketRecord.id == packet_id,
        LabAuditReviewPacketRecord.tenant_id == tenant_id,
    ))
    if row is None:
        raise HTTPException(404, "Unknown tenant-owned lab audit packet")
    return Response(content=row.archive_json, media_type="application/json", headers={
        "Content-Disposition": f'attachment; filename="verified-lab-audit-{row.payload_sha256[:16]}.json"',
    })


@router.post("/labs/audit-packets/{packet_id}/review")
def review_lab_audit_packet(
    packet_id: str,
    body: LabAuditPacketReview,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    row = db.scalar(select(LabAuditReviewPacketRecord).where(
        LabAuditReviewPacketRecord.id == packet_id,
        LabAuditReviewPacketRecord.tenant_id == tenant_id,
    ))
    if row is None:
        raise HTTPException(404, "Unknown tenant-owned lab audit packet")
    if reviewer == row.uploaded_by:
        raise HTTPException(409, "A packet uploader cannot independently review the same packet")
    if row.report_sha256 != _sha256_json(row.report_json) or row.report_json.get("valid") is not True:
        raise HTTPException(409, "Stored packet verification report is invalid")
    decision = LabAuditReviewDecisionRecord(
        id=str(uuid4()), packet_id=row.id, tenant_id=tenant_id, reviewer=reviewer,
        decision=body.decision, rationale=body.rationale.strip(), packet_sha256=row.archive_sha256,
        report_sha256=row.report_sha256, created_at=datetime.now(timezone.utc).isoformat(),
    )
    db.add(decision)
    db.commit()
    return _audit_packet_row(db, row, reviewer)


@router.post("/labs/audit-packets/{packet_id}/dispositions/{source_execution_id}/link", status_code=201)
def link_lab_audit_packet_to_disposition(
    packet_id: str,
    source_execution_id: str,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    packet = db.scalar(select(LabAuditReviewPacketRecord).where(
        LabAuditReviewPacketRecord.id == packet_id,
        LabAuditReviewPacketRecord.tenant_id == tenant_id,
    ))
    if packet is None:
        raise HTTPException(404, "Unknown tenant-owned lab audit packet")
    prior = db.scalars(select(LabAuditReviewDecisionRecord).where(
        LabAuditReviewDecisionRecord.packet_id == packet.id,
        LabAuditReviewDecisionRecord.tenant_id == tenant_id,
    ).order_by(LabAuditReviewDecisionRecord.created_at, LabAuditReviewDecisionRecord.id)).all()
    accepted = prior[-1] if prior else None
    if (accepted is None or accepted.decision != "accept_for_internal_review"
        or accepted.reviewer == packet.uploaded_by
        or accepted.packet_sha256 != packet.archive_sha256
        or accepted.report_sha256 != packet.report_sha256):
        raise HTTPException(409, "The latest packet review must be an independent acceptance before linking")
    if (packet.evidence_class != "deterministic_local_lab_simulation"
        or packet.report_sha256 != _sha256_json(packet.report_json)
        or packet.report_json.get("valid") is not True):
        raise HTTPException(409, "The retained verification report or evidence class is invalid")
    try:
        archive = json.loads(packet.archive_json)
        current_report = verify_lab_audit(archive)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise HTTPException(409, "The retained audit archive is invalid") from exc
    if (not current_report.get("valid")
        or hashlib.sha256(_canonical_json(archive).encode("utf-8")).hexdigest() != packet.archive_sha256
        or current_report != packet.report_json):
        raise HTTPException(409, "The retained audit archive no longer matches its verified digest report")
    disposition = db.scalar(select(LabExecutionDispositionRecord).where(
        LabExecutionDispositionRecord.source_execution_id == source_execution_id,
        LabExecutionDispositionRecord.tenant_id == tenant_id,
    ))
    if disposition is None:
        raise HTTPException(404, "Unknown tenant-owned lab replay disposition")
    source = db.scalar(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.id == disposition.source_execution_id,
        LabExecutionJobRecord.tenant_id == tenant_id,
    ))
    replay = db.scalar(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.id == disposition.replay_execution_id,
        LabExecutionJobRecord.tenant_id == tenant_id,
    ))
    if source is None or replay is None:
        raise HTTPException(409, "Disposition replay lineage is incomplete for this tenant")
    entries = archive.get("payload", {}).get("entries", [])
    archived_ids = {entry.get("execution_id") for entry in entries if isinstance(entry, dict)}
    if {source.id, replay.id} - archived_ids:
        raise HTTPException(409, "The accepted packet does not contain both executions in this disposition pair")
    expected_disposition = _lab_disposition_archive_material(disposition)
    archived_dispositions = [entry.get("disposition") for entry in entries if isinstance(entry, dict)]
    if expected_disposition not in archived_dispositions:
        raise HTTPException(409, "The accepted packet does not contain the exact reviewed disposition record")
    existing = db.scalar(select(LabAuditDispositionLinkRecord).where(
        LabAuditDispositionLinkRecord.tenant_id == tenant_id,
        LabAuditDispositionLinkRecord.packet_id == packet.id,
        LabAuditDispositionLinkRecord.disposition_id == disposition.id,
    ))
    if existing:
        return _audit_packet_row(db, packet, reviewer)
    link = LabAuditDispositionLinkRecord(
        id=str(uuid4()), tenant_id=tenant_id, packet_id=packet.id, disposition_id=disposition.id,
        source_execution_id=source.id, replay_execution_id=replay.id,
        linked_by=reviewer, created_at=datetime.now(timezone.utc).isoformat(),
        packet_sha256=packet.archive_sha256, report_sha256=packet.report_sha256,
        review_decision_id=accepted.id, review_decision_sha256=_lab_audit_review_digest(accepted),
        disposition_sha256=_lab_disposition_digest(disposition), link_sha256="",
    )
    link.link_sha256 = _sha256_json(_lab_audit_link_material(link))
    db.add(link)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(LabAuditDispositionLinkRecord).where(
            LabAuditDispositionLinkRecord.tenant_id == tenant_id,
            LabAuditDispositionLinkRecord.packet_id == packet.id,
            LabAuditDispositionLinkRecord.disposition_id == disposition.id,
        ))
        if existing is None:
            raise
    return _audit_packet_row(db, packet, reviewer)


@router.post("/labs/resume")
def resume_lab_queue(
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    """Resume tenant-fair lab job claims after a controlled drain."""
    return set_lab_queue_mode_in_session(db, mode="serving", actor=reviewer)


@router.post("/labs/{execution_id}/replay", status_code=202)
def replay_uncertain_lab(
    execution_id: str,
    body: LabReplayRequest,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    """Queue one audited replay after an operator acknowledges an unknown prior result."""
    if body.acknowledge_possible_duplicate is not True:
        raise HTTPException(422, "Explicit acknowledgement of possible duplicate execution is required")
    tenant_id = atlas_principal_tenant(reviewer)
    source = db.scalar(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.id == execution_id,
        LabExecutionJobRecord.tenant_id == tenant_id,
    ))
    if source is None:
        raise HTTPException(404, "Unknown tenant-owned lab execution")
    lab = db.get(LabDefinition, source.lab_id)
    if lab is None:
        raise HTTPException(409, "Source lab definition is no longer available")
    replay = enqueue_lab_job(
        db, lab=lab, tenant_id=tenant_id, actor=reviewer,
        replay_of_execution_id=source.id,
    )
    return {
        "execution_id": replay.id,
        "replay_of_execution_id": source.id,
        "status": replay.status,
        "created_by": reviewer,
        "possible_duplicate_acknowledged": True,
    }
