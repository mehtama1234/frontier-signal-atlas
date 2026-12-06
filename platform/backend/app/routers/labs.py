from pathlib import Path
from datetime import datetime, timedelta, timezone
import hashlib
import json
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..db.models import (
    LabDefinition, LabExecutionDispositionRecord, LabExecutionEvent,
    LabExecutionJobRecord, LabExecutionRecord,
)
from ..db.session import ROOT, session
from ..services.atlas_service import record
from ..services.lab_jobs import enqueue_lab_job
from ..services.lab_runner import sweep
from ..services.reviewer_auth import atlas_principal_tenant, authenticated_reviewer, require_atlas_capability

router = APIRouter(prefix="/labs")


class LabDispositionRequest(BaseModel):
    outcome: Literal["replay_result_accepted", "replay_result_rejected", "prior_outcome_remains_unknown"]
    rationale: str = Field(min_length=8, max_length=1000)


def _metrics_digest(record):
    if record is None:
        return None
    canonical = json.dumps(record.metrics_json, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


@router.get("")
def labs(reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    latest_by_lab = {}
    for execution in db.scalars(
        select(LabExecutionRecord)
        .where(LabExecutionRecord.tenant_id == tenant_id)
        .order_by(LabExecutionRecord.created_at.desc(), LabExecutionRecord.id.desc())
    ):
        latest_by_lab.setdefault(execution.lab_id, execution)
    result = []
    for lab in db.scalars(select(LabDefinition).order_by(LabDefinition.id)):
        latest = latest_by_lab.get(lab.id)
        result.append({
            **record(lab, ("file_path", "last_metrics_json", "last_takeaway")),
            "last_metrics_json": latest.metrics_json if latest else None,
            "last_takeaway": latest.takeaway if latest else None,
            "last_execution_at": latest.created_at if latest else None,
            "last_execution_by": latest.created_by if latest else None,
        })
    return result


@router.get("/runs")
def lab_runs(reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    """Return recent tenant-owned lab attempts with their immutable lifecycle events."""
    tenant_id = atlas_principal_tenant(reviewer)
    rows = db.scalars(
        select(LabExecutionEvent)
        .where(LabExecutionEvent.tenant_id == tenant_id)
        .order_by(LabExecutionEvent.created_at.desc(), LabExecutionEvent.id.desc())
        .limit(300)
    )
    grouped = {}
    for row in rows:
        item = grouped.setdefault(row.execution_id, {
            "execution_id": row.execution_id,
            "lab_id": row.lab_id,
            "created_by": row.created_by,
            "events": [],
        })
        item["events"].append({"status": row.status, "at": row.created_at, "reason": row.reason})
    active_lease_ids = set(db.scalars(
        select(LabExecutionJobRecord.id).where(
            LabExecutionJobRecord.tenant_id == tenant_id,
            LabExecutionJobRecord.status == "running",
            LabExecutionJobRecord.lease_expires_at > datetime.now(timezone.utc).timestamp(),
        )
    ))
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=30)
    result = []
    for item in grouped.values():
        latest = item["events"][0]
        item["status"] = latest["status"]
        item["reason"] = latest["reason"]
        if latest["status"] == "running":
            started = datetime.fromisoformat(latest["at"])
            if started < cutoff and item["execution_id"] not in active_lease_ids:
                item["status"] = "interrupted"
                item["reason"] = "Worker stopped before recording a terminal event"
        item["events"].reverse()
        result.append(item)
    jobs = list(db.scalars(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.tenant_id == tenant_id,
    ).order_by(LabExecutionJobRecord.created_at.desc())))
    jobs_by_id = {job.id: job for job in jobs}
    results = {row.id: row for row in db.scalars(select(LabExecutionRecord).where(
        LabExecutionRecord.tenant_id == tenant_id,
    ))}
    dispositions = {row.source_execution_id: row for row in db.scalars(select(LabExecutionDispositionRecord).where(
        LabExecutionDispositionRecord.tenant_id == tenant_id,
    ))}
    children = {}
    for job in jobs:
        if job.replay_of_execution_id:
            children.setdefault(job.replay_of_execution_id, []).append(job)
    for item in result:
        job = jobs_by_id.get(item["execution_id"])
        evidence = results.get(item["execution_id"])
        item.update({
            "attempts": job.attempts if job else None,
            "recovery_state": job.recovery_state if job else None,
            "replay_of_execution_id": job.replay_of_execution_id if job else None,
            "result": ({"metrics": evidence.metrics_json, "takeaway": evidence.takeaway,
                        "evidence_class": "deterministic_local_lab_simulation"} if evidence else None),
            "replay_children": [
                {"execution_id": child.id, "status": child.status, "attempts": child.attempts,
                 "recovery_state": child.recovery_state}
                for child in sorted(children.get(item["execution_id"], []), key=lambda child: child.created_at)
            ],
        })
        disposition = dispositions.get(item["execution_id"])
        item["disposition"] = ({
            "id": disposition.id, "replay_execution_id": disposition.replay_execution_id,
            "outcome": disposition.outcome, "rationale": disposition.rationale,
            "created_by": disposition.created_by, "created_at": disposition.created_at,
            "source_metrics_sha256": disposition.source_metrics_sha256,
            "replay_metrics_sha256": disposition.replay_metrics_sha256,
        } if disposition else None)
    return result


@router.post("/{execution_id}/disposition", status_code=status.HTTP_201_CREATED)
def record_lab_disposition(
    execution_id: str,
    body: LabDispositionRequest,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    """Record one immutable operator conclusion for a terminal uncertain replay pair."""
    tenant_id = atlas_principal_tenant(reviewer)
    source = db.scalar(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.id == execution_id,
        LabExecutionJobRecord.tenant_id == tenant_id,
    ).with_for_update())
    if source is None:
        raise HTTPException(404, "Unknown tenant-owned source execution")
    if source.recovery_state != "terminal_outcome_unknown":
        raise HTTPException(409, "Only an execution with a terminal unknown outcome can be resolved")
    replay = db.scalar(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.replay_of_execution_id == source.id,
        LabExecutionJobRecord.tenant_id == tenant_id,
    ))
    if replay is None:
        raise HTTPException(409, "No tenant-owned replay is linked to this execution")
    if replay.status not in {"completed", "failed", "rejected", "timed_out"}:
        raise HTTPException(409, "Wait for the linked replay to reach a terminal state before resolving it")
    source_result = db.get(LabExecutionRecord, source.id)
    replay_result = db.get(LabExecutionRecord, replay.id)
    rationale = body.rationale.strip()
    if len(rationale) < 8:
        raise HTTPException(422, "Rationale must contain at least 8 non-whitespace characters")
    if body.outcome == "replay_result_accepted" and replay_result is None:
        raise HTTPException(422, "A replay result must be recorded before it can be accepted")
    row = LabExecutionDispositionRecord(
        id=str(uuid4()), source_execution_id=source.id, replay_execution_id=replay.id,
        tenant_id=tenant_id, created_by=reviewer, created_at=datetime.now(timezone.utc).isoformat(),
        outcome=body.outcome, rationale=rationale,
        source_metrics_sha256=_metrics_digest(source_result),
        replay_metrics_sha256=_metrics_digest(replay_result),
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "A final disposition has already been recorded for this execution") from exc
    return {
        "id": row.id, "source_execution_id": row.source_execution_id,
        "replay_execution_id": row.replay_execution_id, "outcome": row.outcome,
        "rationale": row.rationale, "created_by": row.created_by,
        "created_at": row.created_at,
        "source_metrics_sha256": row.source_metrics_sha256,
        "replay_metrics_sha256": row.replay_metrics_sha256,
    }


@router.post("/{repo_id}/{lab_id}/run", status_code=status.HTTP_202_ACCEPTED)
def run(repo_id: str, lab_id: str, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    lab = db.get(LabDefinition, f"{repo_id}:{lab_id}")
    if not lab:
        raise HTTPException(404, "Unknown lab")
    path = Path(lab.file_path).resolve()
    if path != ROOT / repo_id / "labs" / (lab_id + ".py") or not path.is_file():
        raise HTTPException(404, "Missing source")
    job = enqueue_lab_job(db, lab=lab, tenant_id=atlas_principal_tenant(reviewer), actor=reviewer)
    return {"execution_id": job.id, "status": "queued", "created_at": job.created_at,
            "created_by": reviewer, "evidence_class": "deterministic_local_lab_simulation"}


router.add_api_route("/phase-sweep", sweep, methods=["POST"])
