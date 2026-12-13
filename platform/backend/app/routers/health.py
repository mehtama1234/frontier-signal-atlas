from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import func, select

from ..core.observability import render_prometheus
from ..db.models import DepartmentRun, LabExecutionJobRecord
from ..db.session import ROOT, session

router = APIRouter()


@router.get("/health")
def health(db=Depends(session)):
    db.execute(select(1))
    return {"status": "ok"}


@router.get("/health/live")
def health_live():
    return {"status": "live"}


@router.get("/health/ready")
def health_ready(db=Depends(session)):
    try:
        db.execute(select(1))
    except Exception:
        return JSONResponse(status_code=503, content={"status": "degraded", "database": "unavailable"})
    return {
        "status": "ready",
        "database": "ok",
        "repos_root_exists": ROOT.exists(),
    }


@router.get("/metrics", response_class=PlainTextResponse)
def metrics(db=Depends(session)):
    """Expose Signal-Desk health gauges and bounded-cardinality Atlas HTTP RED metrics in Prometheus text format."""
    db_up = True
    lab_queued = 0
    lab_running = 0
    agent_running = 0
    try:
        db.execute(select(1))
        lab_queued = int(db.scalar(select(func.count(LabExecutionJobRecord.id)).where(LabExecutionJobRecord.status == "queued")) or 0)
        lab_running = int(db.scalar(select(func.count(LabExecutionJobRecord.id)).where(LabExecutionJobRecord.status == "running")) or 0)
        agent_running = int(db.scalar(select(func.count(DepartmentRun.id)).where(DepartmentRun.status == "running")) or 0)
    except Exception:
        db_up = False
    return PlainTextResponse(
        render_prometheus(
            db_up=db_up,
            lab_queued=lab_queued,
            lab_running=lab_running,
            agent_running=agent_running,
        ),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )
