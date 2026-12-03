import asyncio
import hashlib
import json
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy import select, update
from sse_starlette.sse import EventSourceResponse

from ..db.models import (
    DepartmentRun,
    PlatformContractRecord,
    WorkNodeRecord,
)
from ..db.session import Session, session
from ..schemas.agents import Launch
from ..services.agent_dag import PLANS, advance, event, nodes
from ..services.atlas_service import record
from ..services.model_router import SUPPORTED_MODES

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
    if w.router_mode not in SUPPORTED_MODES:
        raise HTTPException(422, "Invalid router_mode")
    max_verifier_steps = None
    if w.blueprint_id == "roofline-plan-review":
        if not isinstance(w.input_contract, dict) or w.source_text is not None:
            raise HTTPException(422, "roofline-plan-review requires input_contract and does not accept source_text")
        try:
            payload_bytes = json.dumps(w.input_contract, sort_keys=True, separators=(",", ":")).encode("utf-8")
        except (TypeError, ValueError) as exc:
            raise HTTPException(422, "input_contract must be JSON serializable") from exc
        if len(payload_bytes) > 1024 * 1024:
            raise HTTPException(413, "input_contract exceeds the 1 MiB plan-review budget")
        max_verifier_steps = w.max_verifier_steps or len(plan)
    elif w.input_contract is not None or w.max_verifier_steps is not None:
        raise HTTPException(422, "input_contract and max_verifier_steps are only supported by roofline-plan-review")
    id = str(uuid4())
    run = DepartmentRun(id=id, name=w.blueprint_id, blueprint_id=w.blueprint_id, status="running")
    if w.blueprint_id == "roofline-plan-review":
        run.events = [{
            "event_type": "budget_configured",
            "budget": {
                "max_verifier_steps": max_verifier_steps,
                "max_wall_time_seconds_per_advance": 10,
                "max_input_bytes": 1024 * 1024,
                "provider_calls": 0,
                "external_writes": 0,
            },
            "budget_mode": "deterministic_local_verifiers",
        }]
    db.add(run)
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
    tasks.add_task(
        advance,
        id,
        w.inject_failure_on_node,
        source_text=w.source_text,
        router_mode=w.router_mode,
        input_contract=w.input_contract,
        max_verifier_steps=max_verifier_steps,
    )
    return {"id": id, "status": "running", "execution_authorized": False}


@router.get("/telemetry")
def telemetry(db=Depends(session)):
    runs = list(
        db.scalars(select(DepartmentRun).order_by(DepartmentRun.created_at.desc()))
    )
    total_tokens_used = sum(r.total_tokens_used for r in runs)
    total_tokens_saved = sum(r.tokens_saved_by_routing for r in runs)
    total_fabric_ms_saved = 0.0
    alerts = []
    watchlist_audits = []
    for r in runs:
        events = r.events or []
        total_fabric_ms_saved += sum(
            float(e.get("fabric_ms_saved", 0.0))
            for e in events
            if e.get("status") == "passed"
        )
        for e in events:
            if e.get("event_type") == "flywheel_alert":
                alerts.append({"run_id": r.id, "blueprint_id": r.blueprint_id, **e})
            elif e.get("event_type") == "watchlist_audit":
                watchlist_audits.append(
                    {"run_id": r.id, "blueprint_id": r.blueprint_id, **e}
                )
    return {
        "runs_count": len(runs),
        "completed_runs": sum(1 for r in runs if r.status == "completed"),
        "halted_runs": sum(1 for r in runs if r.status == "halted"),
        "total_tokens_used": total_tokens_used,
        "total_tokens_saved": total_tokens_saved,
        "total_fabric_ms_saved": round(total_fabric_ms_saved, 2),
        "flywheel_alerts": alerts[:10],
        "watchlist_audits": watchlist_audits[:5],
    }


@router.get("/runs/{id}")
def detail(id: str, db=Depends(session)):
    r = db.get(DepartmentRun, id)
    if not r:
        raise HTTPException(404, "Unknown run")
    events = r.events or []
    fabric_ms_saved = round(
        sum(
            float(e.get("fabric_ms_saved", 0.0))
            for e in events
            if e.get("status") == "passed"
        ),
        2,
    )
    flywheel_alerts = [e for e in events if e.get("event_type") == "flywheel_alert"]
    watchlist_audits = [e for e in events if e.get("event_type") == "watchlist_audit"]
    platform_contracts = list(db.scalars(
        select(PlatformContractRecord).where(PlatformContractRecord.run_id == id).order_by(PlatformContractRecord.created_at, PlatformContractRecord.id)
    ))
    contract_payloads = []
    for c in platform_contracts:
        canonical = json.dumps(c.contract_json, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        observed_digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if observed_digest != c.sha256:
            raise HTTPException(500, f"Platform contract integrity check failed for {c.id}")
        contract_payloads.append({"id": c.id, "contract_type": c.contract_type, "sha256": c.sha256, "contract": c.contract_json})
    return {
        **record(r, ("events",)),
        "fabric_ms_saved": fabric_ms_saved,
        "flywheel_alerts": flywheel_alerts,
        "watchlist_audits": watchlist_audits,
        "events": events,
        "platform_contracts": contract_payloads,
        "nodes": [record(n) for n in nodes(db, id)],
    }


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
