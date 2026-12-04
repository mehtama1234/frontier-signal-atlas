import asyncio
import hashlib
import json
import time
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Request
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
from ..services.identity import Principal, require_principal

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
def launch(
    w: Launch,
    tasks: BackgroundTasks,
    db=Depends(session),
    authorization: str | None = Header(default=None),
):
    principal = require_principal(authorization, "agent:run", allowed_roles=("operator", "agent_service"))
    plan = PLANS.get(w.blueprint_id)
    if not plan or (
        w.inject_failure_on_node
        and w.inject_failure_on_node not in [n for n, _, g in plan if g != "human"]
    ):
        raise HTTPException(422, "Invalid blueprint or failure target")
    if w.router_mode not in SUPPORTED_MODES:
        raise HTTPException(422, "Invalid router_mode")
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
    max_node_retries_per_node = 0 if w.blueprint_id == "roofline-plan-review" else 1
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
        configured_steps = 7 if w.input_contract.get("task_evaluation_run") is not None else 5
        max_verifier_steps = w.max_verifier_steps or configured_steps
    elif w.input_contract is not None or w.max_verifier_steps is not None:
        raise HTTPException(422, "input_contract and max_verifier_steps are only supported by roofline-plan-review")
    id = str(uuid4())
    run = DepartmentRun(
        id=id, name=w.blueprint_id, blueprint_id=w.blueprint_id, status="running",
        owner_tenant_id=principal.tenant_id, created_by_subject=principal.subject,
        recovery_input_json=w.input_contract if w.blueprint_id == "roofline-plan-review" else None,
        recovery_input_sha256=hashlib.sha256(payload_bytes).hexdigest() if w.blueprint_id == "roofline-plan-review" else None,
    )
    if w.blueprint_id == "roofline-plan-review":
        run.events = [{
            "event_type": "budget_configured",
            "budget": {
                "max_verifier_steps": max_verifier_steps,
                "max_wall_time_seconds_per_advance": 10,
                "max_input_bytes": 1024 * 1024,
                "provider_calls": 0,
                "external_writes": 0,
                "max_node_retries_per_node": max_node_retries_per_node,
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
                "max_node_retries_per_node": max_node_retries_per_node,
            },
            "budget_mode": "bounded_explicit_source_only",
        }]
    run.events = [*(run.events or []), {
        "event_type": "authorization_decision", "decision": "allow",
        "subject": principal.subject, "tenant_id": principal.tenant_id,
        "role": next(role for role in principal.roles if role in {"operator", "agent_service"}),
        "scope": "agent:run",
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
                max_retries=max_node_retries_per_node,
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
def telemetry(authorization: str | None = Header(default=None), db=Depends(session)):
    principal = require_principal(authorization, "agent:read", allowed_roles=("operator", "agent_service", "reviewer"))
    runs = list(
        db.scalars(select(DepartmentRun).where(
            DepartmentRun.owner_tenant_id == principal.tenant_id,
        ).order_by(DepartmentRun.created_at.desc()))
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
        "cancelled_runs": sum(1 for r in runs if r.status == "cancelled"),
        "total_tokens_used": total_tokens_used,
        "total_tokens_saved": total_tokens_saved,
        "total_fabric_ms_saved": round(total_fabric_ms_saved, 2),
        "flywheel_alerts": alerts[:10],
        "watchlist_audits": watchlist_audits[:5],
    }


@router.get("/runs/{id}")
def detail(id: str, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = require_principal(authorization, "agent:read", allowed_roles=("operator", "agent_service", "reviewer"))
    r = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == id, DepartmentRun.owner_tenant_id == principal.tenant_id,
    ))
    if not r:
        raise HTTPException(404, "Unknown run")
    events = list(r.events or [])
    if r.cancellation_requested and not any(entry.get("event_type") == "cancellation_requested" for entry in events):
        requested_event = {
            "event_type": "cancellation_requested",
            "requested_by_subject": r.cancellation_requested_by_subject,
            "requested_for_tenant": r.owner_tenant_id,
            "requested_at_epoch": r.cancellation_requested_at_epoch,
            "execution_scope": "local_deterministic_read_only_plan_review",
            "provider_calls": 0,
            "external_writes": 0,
        }
        observed_index = next((i for i, entry in enumerate(events) if entry.get("event_type") == "cancellation_observed"), len(events))
        events.insert(observed_index, requested_event)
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
        **record(r, ("events", "owner_tenant_id", "created_by_subject", "recovery_input_json", "worker_lease_token", "worker_lease_expires_at_epoch")),
        "fabric_ms_saved": fabric_ms_saved,
        "flywheel_alerts": flywheel_alerts,
        "watchlist_audits": watchlist_audits,
        "events": events,
        "platform_contracts": contract_payloads,
        "nodes": [record(n) for n in nodes(db, id)],
    }


@router.post("/runs/{id}/cancel", status_code=202)
def cancel_plan_review(
    id: str,
    db=Depends(session),
    authorization: str | None = Header(default=None),
):
    principal = require_principal(authorization, "agent:run", allowed_roles=("operator", "agent_service"))
    run = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == id, DepartmentRun.owner_tenant_id == principal.tenant_id,
    ))
    if run is None:
        raise HTTPException(404, "Unknown run")
    if run.blueprint_id != "roofline-plan-review":
        raise HTTPException(409, "Cooperative cancellation is currently supported only for local roofline-plan-review runs")
    if run.status != "running":
        raise HTTPException(409, "Only a running plan review can be cancelled")
    if not run.cancellation_requested:
        result = db.execute(
            update(DepartmentRun)
            .where(
                DepartmentRun.id == id,
                DepartmentRun.owner_tenant_id == principal.tenant_id,
                DepartmentRun.status == "running",
                DepartmentRun.cancellation_requested.is_(False),
            )
            .values(
                cancellation_requested=True,
                cancellation_requested_by_subject=principal.subject,
                cancellation_requested_at_epoch=time.time(),
            )
            .execution_options(synchronize_session=False)
        )
        db.commit()
        if result.rowcount != 1:
            db.refresh(run)
            if run.status != "running":
                raise HTTPException(409, "Only a running plan review can be cancelled")
            if not run.cancellation_requested:
                raise HTTPException(409, "Cancellation request could not be recorded")
    return {"id": id, "status": "cancellation_requested"}


@router.post("/runs/{id}/recover", status_code=202)
def recover_plan_review(
    id: str,
    tasks: BackgroundTasks,
    db=Depends(session),
    authorization: str | None = Header(default=None),
):
    principal = require_principal(authorization, "agent:run", allowed_roles=("operator", "agent_service"))
    run = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == id, DepartmentRun.owner_tenant_id == principal.tenant_id,
    ))
    if run is None:
        raise HTTPException(404, "Unknown run")
    if run.blueprint_id != "roofline-plan-review":
        raise HTTPException(409, "Recovery is currently supported only for local roofline-plan-review runs")
    if run.status != "running":
        raise HTTPException(409, "Only an interrupted running plan review can be recovered")
    if not isinstance(run.recovery_input_json, dict) or not isinstance(run.recovery_input_sha256, str):
        raise HTTPException(409, "Run has no persisted recovery input snapshot")
    canonical = json.dumps(run.recovery_input_json, sort_keys=True, separators=(",", ":")).encode("utf-8")
    digest = hashlib.sha256(canonical).hexdigest()
    if digest != run.recovery_input_sha256:
        raise HTTPException(409, "Persisted recovery input failed its SHA-256 integrity check")
    if run.worker_lease_expires_at_epoch is not None and run.worker_lease_expires_at_epoch > time.time():
        raise HTTPException(409, "A worker currently holds this run's execution lease")
    budget = next(
        (entry.get("budget", {}) for entry in (run.events or []) if entry.get("event_type") == "budget_configured"),
        {},
    )
    run.events = [*(run.events or []), {
        "event_type": "recovery_requested",
        "input_sha256": digest,
        "requested_by_subject": principal.subject,
        "requested_for_tenant": principal.tenant_id,
        "execution_scope": "local_deterministic_verifiers",
    }]
    db.commit()
    tasks.add_task(
        advance,
        id,
        router_mode="local_replay",
        input_contract=run.recovery_input_json,
        max_verifier_steps=budget.get("max_verifier_steps"),
    )
    return {"id": id, "status": "recovery_scheduled", "input_sha256": digest}


@router.post("/runs/{id}/replay", status_code=201)
def replay_plan_review(
    id: str,
    tasks: BackgroundTasks,
    db=Depends(session),
    authorization: str | None = Header(default=None),
):
    principal = require_principal(authorization, "agent:run", allowed_roles=("operator", "agent_service"))
    original = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == id, DepartmentRun.owner_tenant_id == principal.tenant_id,
    ))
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
    if saved.get("task_evaluation_run") is not None:
        input_contract["task_evaluation_run"] = saved["task_evaluation_run"]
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
        authorization,
    )
    replayed = db.get(DepartmentRun, result["id"])
    replayed.events = [*(replayed.events or []), {
        "event_type": "replay_of",
        "source_run_id": original.id,
        "input_sha256": input_sha256,
        "source_artifact_refs": [saved["mission_spec"]["id"], saved["plan_bundle"]["id"], *[bundle["id"] for bundle in saved["evidence_bundles"]], *([saved["task_evaluation_run"]["id"]] if saved.get("task_evaluation_run") else [])],
    }]
    db.commit()
    return {**result, "replay_of": original.id, "input_sha256": input_sha256}


@router.post("/runs/{id}/gates/{node_id}/approve")
def approve(
    id: str,
    node_id: str,
    tasks: BackgroundTasks,
    db=Depends(session),
    authorization: str | None = Header(default=None),
):
    principal = require_principal(authorization, "agent:approve", allowed_roles=("reviewer",))
    r = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == id, DepartmentRun.owner_tenant_id == principal.tenant_id,
    ))
    if not r:
        raise HTTPException(404, "Unknown run")
    if r.created_by_subject == principal.subject:
        raise HTTPException(403, "The run requester cannot approve its own gate")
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
    r.status = "running"
    event(
        db, r, db.get(WorkNodeRecord, key), "passed", "Approved by reviewer",
        authorized_by=principal.subject, authorized_tenant_id=principal.tenant_id,
    )
    tasks.add_task(advance, id)
    return {"approved": True}


@router.get("/runs/{id}/stream")
async def stream(id: str, request: Request, authorization: str | None = Header(default=None)):
    principal = require_principal(authorization, "agent:read", allowed_roles=("operator", "agent_service", "reviewer"))
    with Session() as db:
        if not db.scalar(select(DepartmentRun).where(
            DepartmentRun.id == id, DepartmentRun.owner_tenant_id == principal.tenant_id,
        )):
            raise HTTPException(404, "Unknown run")
    try:
        cursor = max(0, int(request.headers.get("last-event-id", "0")))
    except ValueError:
        raise HTTPException(400, "Invalid event cursor")

    async def events():
        nonlocal cursor
        while not await request.is_disconnected():
            with Session() as db:
                r = db.scalar(select(DepartmentRun).where(
                    DepartmentRun.id == id, DepartmentRun.owner_tenant_id == principal.tenant_id,
                ))
                if r is None:
                    break
                batch = r.events[cursor:]
                status = r.status
            for entry in batch:
                cursor += 1
                yield {"id": str(cursor), "data": json.dumps(entry)}
            if status in ("completed", "halted", "cancelled"):
                yield {"event": "settled", "data": status}
                break
            await asyncio.sleep(0.08)

    return EventSourceResponse(events())
