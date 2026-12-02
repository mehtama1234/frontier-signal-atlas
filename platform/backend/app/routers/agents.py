import asyncio
import json
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy import update
from sse_starlette.sse import EventSourceResponse

from ..db.models import (
    DepartmentRun,
    WorkNodeRecord,
)
from ..db.session import Session, session
from ..schemas.agents import Launch
from ..services.agent_dag import PLANS, advance, event, nodes
from ..services.atlas_service import record

router = APIRouter(prefix="/departments")


# Each node consumes the verified output of its predecessor.
@router.get("/blueprints")
def blueprints():
    return [
        dict(
            id=k,
            nodes=[
                dict(
                    id=n,
                    reasoning_mode=m,
                    gate_type=g,
                    depends_on=[plan[i - 1][0]] if i else [],
                )
                for i, (n, m, g) in enumerate(plan)
            ],
        )
        for k, plan in PLANS.items()
    ]


@router.post("/runs", status_code=201)
def launch(w: Launch, tasks: BackgroundTasks, db=Depends(session)):
    plan = PLANS.get(w.blueprint_id)
    if not plan or (
        w.inject_failure_on_node
        and w.inject_failure_on_node not in [n for n, _, g in plan if g != "human"]
    ):
        raise HTTPException(422, "Invalid blueprint or failure target")
    id = str(uuid4())
    db.add(
        DepartmentRun(
            id=id, name=w.blueprint_id, blueprint_id=w.blueprint_id, status="running"
        )
    )
    db.flush()
    for i, (role, mode, gate) in enumerate(plan):
        db.add(
            WorkNodeRecord(
                id=id + ":" + role,
                run_id=id,
                step_order=i,
                role=role,
                reasoning_mode=mode,
                depends_on_json=[id + ":" + plan[i - 1][0]] if i else [],
                gate_type=gate,
                gate_spec=role,
                status="pending",
            )
        )
    db.commit()
    tasks.add_task(advance, id, w.inject_failure_on_node)
    return {"id": id, "status": "running"}


@router.get("/runs/{id}")
def detail(id: str, db=Depends(session)):
    r = db.get(DepartmentRun, id)
    if not r:
        raise HTTPException(404, "Unknown run")
    return {**record(r, ("events",)), "nodes": [record(n) for n in nodes(db, id)]}


@router.post("/runs/{id}/gates/{node_id}/approve")
def approve(id: str, node_id: str, tasks: BackgroundTasks, db=Depends(session)):
    key = node_id if node_id.startswith(id + ":") else id + ":" + node_id
    changed = db.execute(
        update(WorkNodeRecord)
        .where(
            WorkNodeRecord.run_id == id,
            WorkNodeRecord.id == key,
            WorkNodeRecord.gate_type == "human",
            WorkNodeRecord.status == "verifying",
        )
        .values(status="passed")
    )
    if not changed.rowcount:
        raise HTTPException(409, "Gate is not awaiting approval")
    r = db.get(DepartmentRun, id)
    r.status = "running"
    event(db, r, db.get(WorkNodeRecord, key), "passed", "Approved by reviewer")
    tasks.add_task(advance, id)
    return {"approved": True}


@router.get("/runs/{id}/stream")
async def stream(id: str, request: Request):
    with Session() as db:
        if not db.get(DepartmentRun, id):
            raise HTTPException(404, "Unknown run")
    try:
        cursor = max(0, int(request.headers.get("last-event-id", "0")))
    except ValueError:
        raise HTTPException(400, "Invalid event cursor")

    async def events():
        nonlocal cursor
        while not await request.is_disconnected():
            with Session() as db:
                r = db.get(DepartmentRun, id)
                batch = r.events[cursor:]
                status = r.status
            for entry in batch:
                cursor += 1
                yield {"id": str(cursor), "data": json.dumps(entry)}
            if status in ("completed", "halted"):
                yield {"event": "settled", "data": status}
                break
            await asyncio.sleep(0.08)

    return EventSourceResponse(events())
