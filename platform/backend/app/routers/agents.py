import asyncio
import json
import logging

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy import select
from sse_starlette.sse import EventSourceResponse

from ..config import settings  # noqa: F401
from ..db.models import DepartmentRun
from ..db.session import Session, session
from ..schemas.agents import Launch, LocalKpiWorkPlanApprovalInput, PlanReviewDecisionInput
from ..services.agent_jobs import execute_next_fair_agent_job
from ..services.agents_service import (  # noqa: F401
    MAX_EXTERNAL_SOURCE_BYTES,
    AgentPlanReviewDecisionRecord,
    _reject_plan_review_decision_delete,
    _reject_plan_review_decision_update,
    _verified_run_event_records,
    _verified_run_events,
    approve_human_gate,
    build_agent_telemetry,
    build_decision_outcome_replan_context,
    build_decision_run_link_event,
    build_local_kpi_followup_context,
    build_provider_budget_contract,
    build_run_detail,
    execute_plan_review_decision,
    finalize_replay_run,
    launch_run,
    list_blueprints,
    prepare_local_kpi_followup_launch,
    prepare_replay_launch,
    request_run_cancellation_service,
    validate_and_resolve_fabric_budget,
    validate_external_provider_source,
)
from ..services.reviewer_auth import (
    atlas_principal_capabilities,
    atlas_principal_tenant,
    require_atlas_capability,
)

router = APIRouter(prefix="/departments")
logger = logging.getLogger(__name__)


# Each node consumes the verified output of its predecessor.
@router.get("/blueprints")
def blueprints():
    return list_blueprints()


@router.post("/runs", status_code=201)
def launch(
    w: Launch,
    tasks: BackgroundTasks,
    db=Depends(session),
    reviewer: str = Depends(require_atlas_capability("agent.run")),
):
    result, should_dispatch = launch_run(db, w, reviewer)
    if should_dispatch:
        tasks.add_task(execute_next_fair_agent_job, Session)
    return result


@router.post("/local-kpi-followups/{proposal_id}/runs", status_code=201)
def create_local_kpi_followup_run(
    proposal_id: str,
    tasks: BackgroundTasks,
    reviewer: str = Depends(require_atlas_capability("agent.run")),
    db=Depends(session),
):
    """Queue a deterministic, digest-rechecking DAG for an accepted local KPI proposal."""
    tenant_id = atlas_principal_tenant(reviewer)
    launch_payload = prepare_local_kpi_followup_launch(db, proposal_id, tenant_id)
    return launch(launch_payload, tasks, db, reviewer=reviewer)


@router.post("/decisions/{decision_run_id}/outcomes/{sample_id}/replan", status_code=201)
def create_decision_outcome_replan(
    decision_run_id: str,
    sample_id: str,
    tasks: BackgroundTasks,
    reviewer: str = Depends(require_atlas_capability("agent.run")),
    db=Depends(session),
):
    """Start a deterministic AgentOS checklist for one still-open outcome."""
    return launch(
        Launch(
            blueprint_id="decision-outcome-replan",
            router_mode="local_replay",
            decision_run_id=decision_run_id,
            replan_sample_id=sample_id,
        ),
        tasks,
        db,
        reviewer=reviewer,
    )


@router.get("/telemetry")
def telemetry(reviewer: str = Depends(require_atlas_capability("agent.read")), db=Depends(session)):
    return build_agent_telemetry(db, atlas_principal_tenant(reviewer))


@router.get("/runs/{id}")
def detail(id: str, reviewer: str = Depends(require_atlas_capability("agent.read")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    capabilities = atlas_principal_capabilities(reviewer)
    return build_run_detail(db, id, tenant_id, capabilities)


@router.post("/runs/{id}/plan-review-decisions", status_code=201)
def decide_plan_review(
    id: str, body: PlanReviewDecisionInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session),
):
    """Record a second-person decision and, if accepted, rerun one bounded local simulation."""
    return execute_plan_review_decision(db, id, body, reviewer)


@router.post("/runs/{id}/cancel", status_code=202)
def request_run_cancellation(id: str, request: Request, db=Depends(session)):
    return request_run_cancellation_service(db, id, request.headers.get("authorization", ""))


@router.post("/runs/{id}/replay", status_code=201)
def replay_plan_review(
    id: str, tasks: BackgroundTasks,
    reviewer: str = Depends(require_atlas_capability("agent.run")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    original, launch_payload, input_sha256, source_artifact_refs = prepare_replay_launch(db, id, tenant_id)
    result = launch(launch_payload, tasks, db, reviewer=reviewer)
    finalize_replay_run(db, original, result["id"], input_sha256, source_artifact_refs)
    return {**result, "replay_of": original.id, "input_sha256": input_sha256}


@router.post("/runs/{id}/gates/{node_id}/approve")
def approve(
    id: str,
    node_id: str,
    tasks: BackgroundTasks,
    body: LocalKpiWorkPlanApprovalInput | None = None,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    result = approve_human_gate(db, id, node_id, body, reviewer)
    tasks.add_task(execute_next_fair_agent_job, Session)
    return result


@router.get("/runs/{id}/stream")
async def stream(id: str, request: Request, reviewer: str = Depends(require_atlas_capability("agent.read"))):
    tenant_id = atlas_principal_tenant(reviewer)
    with Session() as db:
        if not db.scalar(select(DepartmentRun.id).where(DepartmentRun.id == id, DepartmentRun.tenant_id == tenant_id)):
            raise HTTPException(404, "Unknown run")
    try:
        cursor = max(0, int(request.headers.get("last-event-id", "0")))
    except ValueError:
        raise HTTPException(400, "Invalid event cursor")

    async def events():
        nonlocal cursor
        while not await request.is_disconnected():
            with Session() as db:
                r = db.scalar(select(DepartmentRun).where(DepartmentRun.id == id, DepartmentRun.tenant_id == tenant_id))
                try:
                    all_events = _verified_run_events(db, r)
                except HTTPException as exc:
                    yield {"event": "integrity_error", "data": str(exc.detail)}
                    break
                batch = all_events[cursor:]
                status = r.status
            for entry in batch:
                cursor += 1
                yield {"id": str(cursor), "data": json.dumps(entry)}
            if status in ("completed", "halted", "aborted"):
                yield {"event": "settled", "data": status}
                break
            await asyncio.sleep(0.08)

    return EventSourceResponse(events())
