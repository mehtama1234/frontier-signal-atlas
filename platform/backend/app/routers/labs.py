from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from ..db.models import LabDefinition
from ..db.session import ROOT, session
from ..services.atlas_service import record
from ..services.lab_runner import execute, sweep

router = APIRouter(prefix="/labs")


@router.get("")
def labs(db=Depends(session)):
    return [
        record(l, ("file_path",))
        for l in db.scalars(select(LabDefinition).order_by(LabDefinition.id))
    ]


@router.post("/{repo_id}/{lab_id}/run")
def run(repo_id: str, lab_id: str, db=Depends(session)):
    lab = db.get(LabDefinition, f"{repo_id}:{lab_id}")
    if not lab:
        raise HTTPException(404, "Unknown lab")
    path = Path(lab.file_path).resolve()
    if path != ROOT / repo_id / "labs" / (lab_id + ".py") or not path.is_file():
        raise HTTPException(404, "Missing source")
    data = execute(path)
    lab.last_metrics_json = data["metrics"]
    lab.last_takeaway = data.get("takeaway")
    db.commit()
    return data


router.add_api_route("/phase-sweep", sweep, methods=["POST"])
