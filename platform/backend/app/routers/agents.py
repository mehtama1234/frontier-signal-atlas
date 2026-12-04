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
from ..services.model_router import (
    EXTRACTION_QUESTION,
    MAX_EXTERNAL_PROMPT_CHARS,
    MAX_PROVIDER_CALLS_PER_RUN,
    SUPPORTED_MODES,
    prompt_char_count,
)
from .decisions import DecisionRun

router = APIRouter(prefix="/departments")
MAX_EXTERNAL_SOURCE_BYTES = 16 * 1024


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
    linked_decision = None
    if w.decision_run_id is not None:
        linked_decision = db.get(DecisionRun, w.decision_run_id)
        if linked_decision is None:
            raise HTTPException(404, "Unknown linked DecisionRun")
        if not linked_decision.review:
            raise HTTPException(409, "A signed DecisionRun review is required before linking outcomes")
    external_provider_mode = w.router_mode in {"llamacpp_http", "openai_compat"}
    if w.max_provider_calls_per_run is not None and not external_provider_mode:
        raise HTTPException(422, "max_provider_calls_per_run only applies to external provider runs")
    if external_provider_mode:
        if w.blueprint_id != "research-paper-to-mml" or not w.source_text:
            raise HTTPException(422, "External model routing requires explicit source_text on research-paper-to-mml")
        if len(w.source_text.encode("utf-8")) > MAX_EXTERNAL_SOURCE_BYTES:
            raise HTTPException(413, f"External model source exceeds the {MAX_EXTERNAL_SOURCE_BYTES}-byte budget")
        source_lines = [line.strip() for line in w.source_text.splitlines() if line.strip()]
        packet_lines = {f"S{i + 1}": line for i, line in enumerate(source_lines)}
        if prompt_char_count(EXTRACTION_QUESTION, packet_lines) > MAX_EXTERNAL_PROMPT_CHARS:
            raise HTTPException(413, f"External model prompt exceeds the {MAX_EXTERNAL_PROMPT_CHARS}-character budget")
    max_verifier_steps = None
    max_provider_calls_per_run = None
    if w.blueprint_id == "roofline-plan-review":
        if w.router_mode != "local_replay":
            raise HTTPException(422, "roofline-plan-review only uses local deterministic verifiers")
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
    elif external_provider_mode:
        max_provider_calls_per_run = w.max_provider_calls_per_run or MAX_PROVIDER_CALLS_PER_RUN
        run.events = [{
            "event_type": "budget_configured",
            "budget": {
                "max_source_bytes": MAX_EXTERNAL_SOURCE_BYTES,
                "max_prompt_chars": MAX_EXTERNAL_PROMPT_CHARS,
                "max_provider_calls_per_extraction_attempt": 2,
                "max_provider_calls_per_run": max_provider_calls_per_run,
                "max_extraction_attempts_per_run": 2,
                "provider_request_timeout_seconds": 10,
                "external_writes": 0,
            },
            "budget_mode": "bounded_explicit_source_only",
        }]
    if linked_decision is not None:
        evidence_revision = hashlib.sha256(
            json.dumps(
                {"evidence": linked_decision.evidence, "review": linked_decision.review},
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
            ).encode("utf-8")
        ).hexdigest()
        run.events = [
            *(run.events or []),
            {
                "event_type": "decision_run_link",
                "decision_run_id": linked_decision.id,
                "decision_snapshot_sha256": evidence_revision,
                "link_policy": "explicit_signed_decision_run",
            },
        ]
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


@router.post("/runs/{id}/replay", status_code=201)
def replay_plan_review(id: str, tasks: BackgroundTasks, db=Depends(session)):
    original = db.get(DepartmentRun, id)
    if not original:
        raise HTTPException(404, "Unknown run")
    if original.blueprint_id != "roofline-plan-review":
        raise HTTPException(409, "Replay is currently supported only for local roofline-plan-review runs")
    imported = next(
        (node for node in nodes(db, id) if node.role == "import_plan" and node.status == "passed"),
        None,
    )
    if imported is None:
        raise HTTPException(409, "Run has no validated MissionSpec, EvidenceBundle, and PlanBundle snapshot to replay")
    saved = imported.output_json
    input_contract = {
        "mission_spec": saved["mission_spec"],
        "evidence_bundles": saved["evidence_bundles"],
        "plan_bundle": saved["plan_bundle"],
    }
    canonical = json.dumps(input_contract, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    input_sha256 = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    original_budget = next(
        (event.get("budget", {}) for event in (original.events or []) if event.get("event_type") == "budget_configured"),
        {},
    )
    result = launch(
        Launch(
            blueprint_id="roofline-plan-review",
            router_mode="local_replay",
            input_contract=input_contract,
            max_verifier_steps=original_budget.get("max_verifier_steps", 5),
        ),
        tasks,
        db,
    )
    replayed = db.get(DepartmentRun, result["id"])
    replayed.events = [*(replayed.events or []), {
        "event_type": "replay_of",
        "source_run_id": original.id,
        "input_sha256": input_sha256,
        "source_artifact_refs": [saved["mission_spec"]["id"], saved["plan_bundle"]["id"], *[bundle["id"] for bundle in saved["evidence_bundles"]]],
    }]
    db.commit()
    return {**result, "replay_of": original.id, "input_sha256": input_sha256}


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
