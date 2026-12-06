from pathlib import Path
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from ..db.models import LabDefinition, LabExecutionEvent, LabExecutionRecord
from ..db.session import ROOT, session
from ..services.atlas_service import record
from ..services.lab_runner import execute, sweep
from ..services.reviewer_auth import atlas_principal_tenant, authenticated_reviewer

router = APIRouter(prefix="/labs")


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
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=30)
    result = []
    for item in grouped.values():
        latest = item["events"][0]
        item["status"] = latest["status"]
        item["reason"] = latest["reason"]
        if latest["status"] == "running":
            started = datetime.fromisoformat(latest["at"])
            if started < cutoff:
                item["status"] = "interrupted"
                item["reason"] = "Worker stopped before recording a terminal event"
        item["events"].reverse()
        result.append(item)
    return result


@router.post("/{repo_id}/{lab_id}/run")
def run(repo_id: str, lab_id: str, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    lab = db.get(LabDefinition, f"{repo_id}:{lab_id}")
    if not lab:
        raise HTTPException(404, "Unknown lab")
    path = Path(lab.file_path).resolve()
    if path != ROOT / repo_id / "labs" / (lab_id + ".py") or not path.is_file():
        raise HTTPException(404, "Missing source")
    execution_id = str(uuid4())
    tenant_id = atlas_principal_tenant(reviewer)
    created_at = datetime.now(timezone.utc).isoformat()
    def append_event(status: str, reason: str | None = None):
        db.add(LabExecutionEvent(
            id=str(uuid4()), execution_id=execution_id, lab_id=lab.id,
            tenant_id=tenant_id, created_by=reviewer,
            created_at=datetime.now(timezone.utc).isoformat(), status=status, reason=reason,
        ))
        db.commit()
    append_event("running")
    try:
        data = execute(path)
    except HTTPException as exc:
        if exc.status_code == 429:
            status, reason = "rejected", "Lab worker is at its local execution limit"
        elif exc.status_code == 504:
            status, reason = "timed_out", "Lab execution exceeded its time budget"
        elif exc.status_code == 422:
            status, reason = "failed", "Lab result failed verification"
        else:
            status, reason = "failed", "Lab worker execution failed"
        append_event(status, reason)
        raise
    except Exception:
        append_event("failed", "Lab worker execution failed")
        raise
    execution = LabExecutionRecord(
        id=execution_id, lab_id=lab.id, tenant_id=tenant_id,
        created_by=reviewer, created_at=created_at,
        metrics_json=data["metrics"], takeaway=data.get("takeaway"),
    )
    db.add(execution)
    append_event("completed")
    return {**data, "execution_id": execution.id, "created_at": execution.created_at,
            "created_by": reviewer, "evidence_class": "deterministic_local_lab_simulation"}


router.add_api_route("/phase-sweep", sweep, methods=["POST"])
