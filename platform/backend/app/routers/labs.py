from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from ..db.models import LabDefinition, LabExecutionRecord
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


@router.post("/{repo_id}/{lab_id}/run")
def run(repo_id: str, lab_id: str, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    lab = db.get(LabDefinition, f"{repo_id}:{lab_id}")
    if not lab:
        raise HTTPException(404, "Unknown lab")
    path = Path(lab.file_path).resolve()
    if path != ROOT / repo_id / "labs" / (lab_id + ".py") or not path.is_file():
        raise HTTPException(404, "Missing source")
    data = execute(path)
    execution = LabExecutionRecord(
        id=str(uuid4()), lab_id=lab.id, tenant_id=atlas_principal_tenant(reviewer),
        created_by=reviewer, created_at=datetime.now(timezone.utc).isoformat(),
        metrics_json=data["metrics"], takeaway=data.get("takeaway"),
    )
    db.add(execution)
    db.commit()
    return {**data, "execution_id": execution.id, "created_at": execution.created_at,
            "created_by": reviewer, "evidence_class": "deterministic_local_lab_simulation"}


router.add_api_route("/phase-sweep", sweep, methods=["POST"])
