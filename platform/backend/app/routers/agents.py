import asyncio
import hashlib
import hmac
import json
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from jsonschema.exceptions import ValidationError as JSONSchemaValidationError
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sse_starlette.sse import EventSourceResponse

from ..db.models import (
    AgentRunCancellationRecord,
    DepartmentRun,
    PlatformContractRecord,
    ProviderCallAttemptRecord,
    ProviderCallResultRecord,
    WorkNodeRecord,
)
from ..config import settings
from ..db.session import Session, session
from ..schemas.agents import Launch
from ..schemas.fabric import ClusterPlanRequest
from ..services.agent_dag import (
    PLANS,
    _canonical_digest,
    _producer_revision,
    _validate_platform_contract,
    advance,
    event,
    nodes,
)
from ..services.fabric_budget_signing import ensure_budget_signing_configured, verify_budget_digest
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


def _compare_replay_runs(source_run_id: str, replay_run_id: str, input_sha256: str) -> None:
    """Persist replay comparison after its queued advance task completes."""
    with Session() as db:
        source_run = db.get(DepartmentRun, source_run_id)
        replay_run = db.get(DepartmentRun, replay_run_id)
        if source_run is None or replay_run is None:
            return
        source_nodes = nodes(db, source_run_id)
        replay_nodes = nodes(db, replay_run_id)
        source_by_role = {node.role: node for node in source_nodes}
        replay_by_role = {node.role: node for node in replay_nodes}

        def output_digest(node):
            if node.output_json is None:
                return None
            canonical = json.dumps(node.output_json, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

        node_comparisons = []
        for role in sorted(set(source_by_role) | set(replay_by_role)):
            source_node, replay_node = source_by_role.get(role), replay_by_role.get(role)
            source_digest = output_digest(source_node) if source_node else None
            replay_digest = output_digest(replay_node) if replay_node else None
            node_comparisons.append({
                "role": role,
                "source_gate_status": source_node.status if source_node else None,
                "replay_gate_status": replay_node.status if replay_node else None,
                "source_output_sha256": source_digest,
                "replay_output_sha256": replay_digest,
                "outputs_match": source_digest == replay_digest,
                "gate_status_matches": bool(source_node and replay_node and source_node.status == replay_node.status),
            })
        source_budget = next((e.get("budget", {}) for e in (source_run.events or []) if e.get("event_type") == "budget_configured"), {})
        replay_budget = next((e.get("budget", {}) for e in (replay_run.events or []) if e.get("event_type") == "budget_configured"), {})
        source_events, replay_events = source_run.events or [], replay_run.events or []
        comparison = {
            "event_type": "replay_comparison",
            "source_run_id": source_run_id,
            "input_sha256": input_sha256,
            "outputs_match": all(item["outputs_match"] for item in node_comparisons),
            "gate_results_match": all(item["gate_status_matches"] for item in node_comparisons),
            "nodes": node_comparisons,
            "resource_use": {
                "source_verifier_steps_used": sum(1 for item in source_events if item.get("status") == "verifying" and item.get("node_id")),
                "replay_verifier_steps_used": sum(1 for item in replay_events if item.get("status") == "verifying" and item.get("node_id")),
                "source_provider_calls_used": sum(1 for item in source_events if item.get("event_type") == "provider_call_attempt"),
                "replay_provider_calls_used": sum(1 for item in replay_events if item.get("event_type") == "provider_call_attempt"),
                "source_external_writes_used": sum(1 for item in source_events if item.get("event_type") == "external_write_attempt"),
                "replay_external_writes_used": sum(1 for item in replay_events if item.get("event_type") == "external_write_attempt"),
                "source_verifier_steps_budget": source_budget.get("max_verifier_steps"),
                "replay_verifier_steps_budget": replay_budget.get("max_verifier_steps"),
                "source_provider_calls_budget": source_budget.get("provider_calls", source_budget.get("max_provider_calls_per_run")),
                "replay_provider_calls_budget": replay_budget.get("provider_calls", replay_budget.get("max_provider_calls_per_run")),
                "source_external_writes_budget": source_budget.get("external_writes"),
                "replay_external_writes_budget": replay_budget.get("external_writes"),
                "wall_time": "unavailable",
            },
            "comparison_policy": "canonical_node_output_hash_gate_status_and_recorded_local_budgets_v1",
        }
        replay_run.events = [*(replay_run.events or []), comparison]
        db.commit()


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
    fabric_budget_contract = None
    fabric_budget_sha256 = None
    provider_budget_provenance = None
    if w.max_provider_calls_per_run is not None and not external_provider_mode:
        raise HTTPException(422, "max_provider_calls_per_run only applies to external provider runs")
    if w.fabric_agent_budget is not None:
        if not external_provider_mode:
            raise HTTPException(422, "fabric_agent_budget only applies to external provider runs")
        if w.max_provider_calls_per_run is not None:
            raise HTTPException(422, "Choose either fabric_agent_budget or max_provider_calls_per_run")
        if not isinstance(w.fabric_agent_budget, dict) or set(w.fabric_agent_budget) != {"contract", "sha256", "signature"}:
            raise HTTPException(422, "fabric_agent_budget must contain a contract, sha256, and signature")
        # Fail closed when the shared signing key is absent or too short.
        ensure_budget_signing_configured()
        fabric_budget_contract = w.fabric_agent_budget["contract"]
        fabric_budget_sha256 = w.fabric_agent_budget["sha256"]
        fabric_budget_signature = w.fabric_agent_budget["signature"]
        try:
            _validate_platform_contract(fabric_budget_contract)
            supplied_digest = _canonical_digest(fabric_budget_contract)
            plan_request = ClusterPlanRequest.model_validate(fabric_budget_contract["plan_request"])
            observed_plan_digest = _canonical_digest(plan_request.model_dump(mode="json", exclude_none=True))
        except (JSONSchemaValidationError, PydanticValidationError, KeyError, TypeError, ValueError) as exc:
            raise HTTPException(422, "fabric_agent_budget contract or plan request is invalid") from exc
        policy = plan_request.agent_os_budget_policy
        if (
            supplied_digest != fabric_budget_sha256
            or not verify_budget_digest(supplied_digest, fabric_budget_signature)
            or observed_plan_digest != fabric_budget_contract["plan_request_sha256"]
            or policy is None
            or policy.workflow_ref != w.blueprint_id
            or policy.router_mode != w.router_mode
            or policy.max_provider_calls_per_run != fabric_budget_contract["provider_calls"]["value"]
            or policy.provider_request_timeout_seconds
            != fabric_budget_contract["request_limits"]["request_timeout_seconds"]
        ):
            raise HTTPException(422, "fabric_agent_budget digest, policy, or run settings do not match")
        provider_budget_provenance = "fabric_operator_policy"
    elif external_provider_mode:
        provider_budget_provenance = (
            "caller_supplied" if w.max_provider_calls_per_run is not None else "workflow_policy_default"
        )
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
    created_at = datetime.now(timezone.utc)
    run = DepartmentRun(id=id, name=w.blueprint_id, blueprint_id=w.blueprint_id, status="running", created_at=created_at)
    provider_budget_contract = None
    provider_budget_sha256 = None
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
        max_provider_calls_per_run = (
            fabric_budget_contract["provider_calls"]["value"]
            if fabric_budget_contract is not None
            else w.max_provider_calls_per_run or MAX_PROVIDER_CALLS_PER_RUN
        )
        provider_request_timeout_seconds = (
            fabric_budget_contract["request_limits"]["request_timeout_seconds"]
            if fabric_budget_contract is not None
            else 10
        )
        provider_budget_contract = {
            "contract_type": "AgentProviderBudget",
            "contract_version": "1.1.0" if fabric_budget_contract is not None else "1.0.0",
            "id": f"agentos:provider-budget:{id}",
            "created_at": created_at.isoformat(),
            "producer": {
                "system": "agentos",
                "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
                "revision": _producer_revision(),
            },
            "run_ref": id,
            "workflow_ref": w.blueprint_id,
            "router_mode": w.router_mode,
            "provider_calls": {
                "resource": "provider_calls",
                "value": max_provider_calls_per_run,
                "unit": "calls",
                "scope": "per_run",
                "classification": "hard_ceiling",
                "provenance": provider_budget_provenance,
                "enforcement_point": "before_provider_call",
            },
            "request_limits": {
                "source_bytes": MAX_EXTERNAL_SOURCE_BYTES,
                "prompt_chars": MAX_EXTERNAL_PROMPT_CHARS,
                "calls_per_extraction_attempt": 2,
                "extraction_attempts_per_run": 2,
                "request_timeout_seconds": provider_request_timeout_seconds,
                "timeout_scope": "per_request",
            },
            "unbounded_resources": ["provider_tokens", "total_run_wall_time", "spend"],
        }
        if fabric_budget_contract is not None:
            provider_budget_contract["extensions"] = {
                "fabricos": {
                    "source_contract": fabric_budget_contract,
                    "source_sha256": fabric_budget_sha256,
                    "source_signature": fabric_budget_signature,
                    "verification": "hmac_signature_schema_and_plan_request_hash_checked",
                    "authenticity": "hmac_sha256_shared_deployment_secret",
                }
            }
        _validate_platform_contract(provider_budget_contract)
        provider_budget_sha256 = _canonical_digest(provider_budget_contract)
        run.events = [{
            "event_type": "budget_configured",
            "policy_version": "research-paper-to-mml.external-provider.v1",
            "contract_ref": provider_budget_contract["id"],
            "contract_sha256": provider_budget_sha256,
            "budget_source": provider_budget_provenance,
            "fabric_budget_ref": fabric_budget_contract["id"] if fabric_budget_contract else None,
            "fabric_budget_sha256": fabric_budget_sha256,
            "budget": {
                "max_source_bytes": MAX_EXTERNAL_SOURCE_BYTES,
                "max_prompt_chars": MAX_EXTERNAL_PROMPT_CHARS,
                "max_provider_calls_per_extraction_attempt": 2,
                "max_provider_calls_per_run": max_provider_calls_per_run,
                "provider_request_timeout_seconds": provider_request_timeout_seconds,
                "provider_call_budget": {
                    "resource": "provider_calls",
                    "value": max_provider_calls_per_run,
                    "unit": "calls",
                    "scope": "per_run",
                    "classification": "hard_ceiling",
                    "provenance": provider_budget_provenance,
                    "enforcement_point": "before_provider_call",
                },
                "max_extraction_attempts_per_run": 2,
                "provider_request_timeout_scope": "per_request",
                "provider_elapsed_measurement": "client_monotonic_clock",
                "external_writes": 0,
                "unbounded_resources": ["provider_tokens", "total_run_wall_time", "spend"],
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
    if provider_budget_contract is not None:
        db.add(PlatformContractRecord(
            id=provider_budget_contract["id"],
            run_id=id,
            contract_type=provider_budget_contract["contract_type"],
            sha256=provider_budget_sha256,
            contract_json=provider_budget_contract,
        ))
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
    provider_attempt_records = list(db.scalars(select(ProviderCallAttemptRecord)))
    provider_result_records = list(db.scalars(select(ProviderCallResultRecord)))
    cancellation_requests = list(db.scalars(select(AgentRunCancellationRecord)))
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
        "aborted_runs": sum(1 for r in runs if r.status == "aborted"),
        "cancellation_requests": len(cancellation_requests),
        "total_tokens_used": total_tokens_used,
        "total_tokens_saved": total_tokens_saved,
        "total_fabric_ms_saved": round(total_fabric_ms_saved, 2),
        "provider_calls_attempted": len(provider_attempt_records),
        "provider_calls_returned": sum(1 for row in provider_result_records if row.status == "returned"),
        "provider_calls_raised": sum(1 for row in provider_result_records if row.status == "raised"),
        "provider_call_elapsed_seconds": round(sum(row.duration_seconds for row in provider_result_records), 6),
        "flywheel_alerts": alerts[:10],
        "watchlist_audits": watchlist_audits[:5],
    }


@router.get("/runs/{id}")
def detail(id: str, db=Depends(session)):
    r = db.get(DepartmentRun, id)
    if not r:
        raise HTTPException(404, "Unknown run")
    cancellation = db.get(AgentRunCancellationRecord, id)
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
        "cancellation_requested": cancellation is not None,
        "cancellation_requested_at": cancellation.requested_at if cancellation else None,
        "platform_contracts": contract_payloads,
        "nodes": [record(n) for n in nodes(db, id)],
    }


@router.post("/runs/{id}/cancel", status_code=202)
def request_run_cancellation(id: str, request: Request, db=Depends(session)):
    configured_token = settings.agentos_operator_token
    if not configured_token:
        raise HTTPException(503, "AgentOS operator cancellation is not configured")
    authorization = request.headers.get("authorization", "")
    scheme, _, supplied_token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not hmac.compare_digest(supplied_token, configured_token):
        raise HTTPException(401, "Valid operator bearer token required")
    run = db.get(DepartmentRun, id)
    if run is None:
        raise HTTPException(404, "Unknown run")
    existing = db.get(AgentRunCancellationRecord, id)
    if existing is not None:
        return {
            "cancel_requested": True,
            "duplicate": True,
            "requested_at": existing.requested_at,
        }
    if run.status != "running":
        raise HTTPException(409, f"Run is {run.status}; only running jobs can be cancelled")
    cancellation = AgentRunCancellationRecord(run_id=id)
    duplicate = False
    db.add(cancellation)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.get(AgentRunCancellationRecord, id)
        if existing is None:
            raise HTTPException(409, "Concurrent cancellation request conflict")
        cancellation = existing
        duplicate = True
    return {
        "cancel_requested": True,
        "duplicate": duplicate,
        "requested_at": cancellation.requested_at,
        "cancellation_mode": "cooperative_between_steps_and_provider_calls",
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
    tasks.add_task(_compare_replay_runs, original.id, replayed.id, input_sha256)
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
