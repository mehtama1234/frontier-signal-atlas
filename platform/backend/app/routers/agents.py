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
    AgentRunJobRecord,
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
    _current_replan_context,
    _canonical_digest,
    _producer_revision,
    _validate_platform_contract,
    event,
    nodes,
)
from ..services.agent_jobs import (
    enqueue_agent_job,
    execute_next_fair_agent_job,
    requeue_approved_run,
    set_replay_comparison_context,
)
from ..services.reviewer_auth import (
    atlas_principal_capabilities,
    atlas_principal_tenant,
    authenticated_reviewer,
    require_atlas_capability,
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
    reviewer: str = Depends(require_atlas_capability("agent.run")),
):
    tenant_id = atlas_principal_tenant(reviewer)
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
        if linked_decision is None or linked_decision.tenant_id != tenant_id:
            raise HTTPException(404, "Unknown linked DecisionRun")
        if not linked_decision.review:
            raise HTTPException(409, "A signed DecisionRun review is required before linking outcomes")
    if w.blueprint_id == "decision-outcome-replan":
        if (
            linked_decision is None
            or w.replan_sample_id is None
            or w.router_mode != "local_replay"
            or w.input_contract is not None
            or w.source_text is not None
            or w.max_verifier_steps is not None
            or w.max_provider_calls_per_run is not None
            or w.fabric_agent_budget is not None
        ):
            raise HTTPException(422, "Decision replan requires a linked signed outcome and deterministic local mode")
        from .outcomes import OutcomeRecord, snapshot, unresolved_reopening_ids

        opening = db.get(OutcomeRecord, (linked_decision.id, w.replan_sample_id))
        opening_rows = list(
            db.scalars(select(OutcomeRecord).where(OutcomeRecord.run_id == linked_decision.id))
        )
        if (
            opening is None
            or not opening.reopen
            or opening.sample_id not in unresolved_reopening_ids(opening_rows)
        ):
            raise HTTPException(409, "Only an unresolved DecisionOutcome reopening can start a replan")
        origin = opening.payload.get("origin_observation")
        additional_evidence = opening.payload.get("additional_evidence_required")
        if (
            not isinstance(origin, dict)
            or not isinstance(origin.get("sha256"), str)
            or len(origin["sha256"]) != 64
            or not isinstance(additional_evidence, str)
            or not additional_evidence.strip()
        ):
            raise HTTPException(409, "Reopening is missing its pinned origin or evidence requirement")
        decision_snapshot_sha256 = _canonical_digest({
            "evidence": linked_decision.evidence,
            "review": linked_decision.review,
        })
        opening_sha256 = _canonical_digest(snapshot(opening))
        resolved_input_contract = {
            "decision_run_id": linked_decision.id,
            "opening_sample_id": opening.sample_id,
            "tenant_id": tenant_id,
        }
        replan_event = {
            "event_type": "decision_outcome_replan",
            "decision_run_id": linked_decision.id,
            "decision_snapshot_sha256": decision_snapshot_sha256,
            "opening_sample_id": opening.sample_id,
            "opening_sha256": opening_sha256,
            "origin_observation": origin,
            "additional_evidence_required": additional_evidence,
            "execution_policy": "local_deterministic_no_provider_no_external_writes",
        }
    else:
        if w.replan_sample_id is not None:
            raise HTTPException(422, "replan_sample_id is only supported by decision-outcome-replan")
        resolved_input_contract = w.input_contract
        replan_event = None
    external_provider_mode = w.router_mode in {"llamacpp_http", "openai_compat"}
    fabric_budget_contract = None
    fabric_budget_sha256 = None
    provider_budget_provenance = None
    fabric_run_wall_time_seconds = w.max_run_wall_time_seconds
    run_wall_time_provenance = (
        "caller_supplied" if "max_run_wall_time_seconds" in w.model_fields_set
        else "workflow_policy_default"
    )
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
            observed_plan_digest = _canonical_digest(fabric_budget_contract["plan_request"])
        except (JSONSchemaValidationError, PydanticValidationError, KeyError, TypeError, ValueError) as exc:
            raise HTTPException(422, "fabric_agent_budget contract or plan request is invalid") from exc
        policy = plan_request.agent_os_budget_policy
        if policy is not None:
            fabric_run_wall_time_seconds = fabric_budget_contract.get("run_wall_time", {}).get(
                "value", policy.max_run_wall_time_seconds
            )
            fabric_wall_provenance = fabric_budget_contract.get("run_wall_time", {}).get(
                "provenance", "workflow_policy_default"
            )
            run_wall_time_provenance = (
                "fabric_operator_policy"
                if fabric_wall_provenance == "operator_supplied_policy"
                else "workflow_policy_default"
            )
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
            or policy.max_run_wall_time_seconds != fabric_run_wall_time_seconds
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
    elif w.blueprint_id == "decision-outcome-replan":
        if w.max_verifier_steps is not None:
            raise HTTPException(422, "max_verifier_steps is not supported by decision-outcome-replan")
    elif w.input_contract is not None or w.max_verifier_steps is not None:
        raise HTTPException(422, "input_contract and max_verifier_steps are only supported by roofline-plan-review")
    id = str(uuid4())
    created_at = datetime.now(timezone.utc)
    run = DepartmentRun(id=id, tenant_id=tenant_id, name=w.blueprint_id, blueprint_id=w.blueprint_id, status="running", created_at=created_at)
    provider_budget_contract = None
    provider_budget_sha256 = None
    if w.blueprint_id == "roofline-plan-review":
        run.events = [{
            "event_type": "budget_configured",
            "budget": {
                "max_verifier_steps": max_verifier_steps,
                "max_wall_time_seconds_per_advance": 10,
                "max_run_wall_time_seconds": w.max_run_wall_time_seconds,
                "max_run_wall_time_provenance": run_wall_time_provenance,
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
            "contract_version": "1.2.0",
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
            "run_wall_time": {
                "resource": "active_wall_time",
                "value": fabric_run_wall_time_seconds,
                "unit": "seconds",
                "scope": "cumulative_active_per_run",
                "classification": "hard_ceiling",
                "provenance": run_wall_time_provenance,
                "enforcement_point": "before_step_and_provider_attempt",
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
            "policy_version": "research-paper-to-mml.external-provider.v2",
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
                "max_run_wall_time_seconds": fabric_run_wall_time_seconds,
                "max_run_wall_time_provenance": run_wall_time_provenance,
                "provider_elapsed_measurement": "client_monotonic_clock",
                "external_writes": 0,
                "unbounded_resources": ["provider_tokens", "total_run_wall_time", "spend"],
            },
            "budget_mode": "bounded_explicit_source_only",
        }]
    elif w.blueprint_id == "decision-outcome-replan":
        run.events = [{
            "event_type": "budget_configured",
            "budget": {
                "max_run_wall_time_seconds": w.max_run_wall_time_seconds,
                "max_run_wall_time_provenance": run_wall_time_provenance,
                "scope": "cumulative_active_per_run",
                "provider_calls": 0,
                "external_writes": 0,
                "budget_mode": "deterministic_local_replan",
            },
        }]
    else:
        run.events = [{
            "event_type": "budget_configured",
            "budget": {
                "max_run_wall_time_seconds": w.max_run_wall_time_seconds,
                "max_run_wall_time_provenance": run_wall_time_provenance,
                "scope": "cumulative_active_per_run",
                "budget_mode": "bounded_active_agent_execution",
            },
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
    if replan_event is not None:
        run.events = [*(run.events or []), replan_event]
    db.add(run)
    db.flush()
    if provider_budget_contract is not None:
        db.add(PlatformContractRecord(
            id=provider_budget_contract["id"],
            run_id=id,
            tenant_id=tenant_id,
            contract_type=provider_budget_contract["contract_type"],
            sha256=provider_budget_sha256,
            contract_json=provider_budget_contract,
        ))
    for i, (role, mode, gate) in enumerate(plan):
        db.add(
            WorkNodeRecord(
                id=id + ":" + role,
                run_id=id,
                tenant_id=tenant_id,
                step_order=i,
                role=role,
                reasoning_mode=mode,
                depends_on_json=[id + ":" + plan[i - 1][0]] if i else [],
                gate_type=gate,
                gate_spec=role,
                status="pending",
            )
        )
    execution_context = {
        "inject": w.inject_failure_on_node,
        "source_text": w.source_text,
        "router_mode": w.router_mode,
        "input_contract": resolved_input_contract,
        "max_verifier_steps": max_verifier_steps,
        "max_run_wall_time_seconds": fabric_run_wall_time_seconds,
    }
    job = enqueue_agent_job(db, id, execution_context)
    run.events = [*(run.events or []), {
        "event_type": "agent_job_queued",
        "job_attempt": 0,
        "execution_context_sha256": job.context_sha256,
    }]
    db.commit()
    tasks.add_task(execute_next_fair_agent_job, Session)
    return {"id": id, "status": "running", "execution_authorized": False}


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
    tenant_id = atlas_principal_tenant(reviewer)
    runs = list(
        db.scalars(select(DepartmentRun).where(DepartmentRun.tenant_id == tenant_id).order_by(DepartmentRun.created_at.desc()))
    )
    total_tokens_used = sum(r.total_tokens_used for r in runs)
    total_tokens_saved = sum(r.tokens_saved_by_routing for r in runs)
    total_fabric_ms_saved = 0.0
    alerts = []
    watchlist_audits = []
    provider_attempt_records = list(db.scalars(select(ProviderCallAttemptRecord).where(ProviderCallAttemptRecord.tenant_id == tenant_id)))
    provider_result_records = list(db.scalars(select(ProviderCallResultRecord).where(ProviderCallResultRecord.tenant_id == tenant_id)))
    cancellation_requests = list(db.scalars(select(AgentRunCancellationRecord).where(AgentRunCancellationRecord.tenant_id == tenant_id)))
    agent_jobs = list(db.scalars(select(AgentRunJobRecord).where(AgentRunJobRecord.tenant_id == tenant_id)))
    now_epoch = datetime.now(timezone.utc).timestamp()
    oldest_queued_age_seconds = max(
        (now_epoch - job.updated_at for job in agent_jobs if job.status == "queued"),
        default=0.0,
    )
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
        "agent_jobs_queued": sum(1 for job in agent_jobs if job.status == "queued"),
        "agent_jobs_running": sum(1 for job in agent_jobs if job.status == "running"),
        "agent_jobs_failed": sum(1 for job in agent_jobs if job.status == "failed"),
        "agent_jobs_with_expired_lease": sum(
            1 for job in agent_jobs
            if job.status == "running" and job.lease_expires_at is not None and job.lease_expires_at <= now_epoch
        ),
        "agent_jobs_oldest_queued_age_seconds": round(oldest_queued_age_seconds, 3),
        "agent_jobs_global_concurrency_limit": settings.agentos_global_concurrency_limit,
        "agent_jobs_global_concurrency_scope": (
            "postgresql_database" if db.get_bind().dialect.name == "postgresql" else "current_process"
        ),
        "agent_jobs_queue_policy": "tenant_round_robin_then_fifo_then_run_id",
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
def detail(id: str, reviewer: str = Depends(require_atlas_capability("agent.read")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    r = db.scalar(select(DepartmentRun).where(DepartmentRun.id == id, DepartmentRun.tenant_id == tenant_id))
    if not r:
        raise HTTPException(404, "Unknown run")
    cancellation = db.scalar(select(AgentRunCancellationRecord).where(
        AgentRunCancellationRecord.run_id == id, AgentRunCancellationRecord.tenant_id == tenant_id,
    ))
    agent_job = db.scalar(select(AgentRunJobRecord).where(
        AgentRunJobRecord.run_id == id, AgentRunJobRecord.tenant_id == tenant_id,
    ))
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
        select(PlatformContractRecord).where(
            PlatformContractRecord.run_id == id, PlatformContractRecord.tenant_id == tenant_id,
        ).order_by(PlatformContractRecord.created_at, PlatformContractRecord.id)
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
        "agent_job": ({
            "status": agent_job.status,
            "attempts": agent_job.attempts,
            "context_sha256": agent_job.context_sha256,
            "lease_expires_at": agent_job.lease_expires_at,
            "active_started_at": agent_job.active_started_at,
            "active_wall_time_seconds": agent_job.active_wall_time_seconds,
            "max_run_wall_time_seconds": agent_job.execution_context_json.get("max_run_wall_time_seconds", 120),
            "remaining_wall_time_seconds": round(max(0.0, agent_job.execution_context_json.get("max_run_wall_time_seconds", 120) - agent_job.active_wall_time_seconds - (max(0.0, datetime.now(timezone.utc).timestamp() - agent_job.active_started_at) if agent_job.active_started_at else 0.0)), 3),
            "wall_time_budget_exhausted": any(e.get("event_type") == "run_wall_time_budget_exhausted" for e in events),
            "last_error": agent_job.last_error,
        } if agent_job else None),
        "platform_contracts": contract_payloads,
        "nodes": [record(n) for n in nodes(db, id, tenant_id)],
    }


@router.post("/runs/{id}/cancel", status_code=202)
def request_run_cancellation(id: str, request: Request, db=Depends(session)):
    configured_token = settings.agentos_operator_token
    authorization = request.headers.get("authorization", "")
    if not configured_token and not authorization:
        raise HTTPException(503, "AgentOS operator cancellation is not configured")
    scheme, _, supplied_token = authorization.partition(" ")
    actor = None
    if scheme.lower() == "bearer" and configured_token is not None and hmac.compare_digest(supplied_token, configured_token):
        tenant_id = "legacy"
        actor = "agentos_operator"
    else:
        if configured_token is not None and settings.allow_unauthenticated_reviewer_actions:
            raise HTTPException(401, "Valid operator or tenant-bound reviewer bearer token required")
        actor = authenticated_reviewer(authorization)
        capabilities = atlas_principal_capabilities(actor)
        if capabilities is None or "agent.cancel" not in capabilities:
            if not configured_token:
                raise HTTPException(503, "AgentOS operator cancellation is not configured")
            raise HTTPException(403, "The authenticated principal lacks the required AgentOS capability")
        tenant_id = atlas_principal_tenant(actor)
    run = db.scalar(select(DepartmentRun).where(DepartmentRun.id == id, DepartmentRun.tenant_id == tenant_id))
    if run is None:
        raise HTTPException(404, "Unknown run")
    existing = db.scalar(select(AgentRunCancellationRecord).where(
        AgentRunCancellationRecord.run_id == id, AgentRunCancellationRecord.tenant_id == tenant_id,
    ))
    if existing is not None:
        return {
            "cancel_requested": True,
            "duplicate": True,
            "requested_at": existing.requested_at,
        }
    if run.status != "running":
        raise HTTPException(409, f"Run is {run.status}; only running jobs can be cancelled")
    cancellation = AgentRunCancellationRecord(run_id=id, tenant_id=tenant_id)
    duplicate = False
    db.add(cancellation)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(AgentRunCancellationRecord).where(
            AgentRunCancellationRecord.run_id == id, AgentRunCancellationRecord.tenant_id == tenant_id,
        ))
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
def replay_plan_review(
    id: str, tasks: BackgroundTasks,
    reviewer: str = Depends(require_atlas_capability("agent.run")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    original = db.scalar(select(DepartmentRun).where(DepartmentRun.id == id, DepartmentRun.tenant_id == tenant_id))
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
        reviewer=reviewer,
    )
    replayed = db.get(DepartmentRun, result["id"])
    replayed.events = [*(replayed.events or []), {
        "event_type": "replay_of",
        "source_run_id": original.id,
        "input_sha256": input_sha256,
        "source_artifact_refs": [saved["mission_spec"]["id"], saved["plan_bundle"]["id"], *[bundle["id"] for bundle in saved["evidence_bundles"]]],
    }]
    db.commit()
    try:
        set_replay_comparison_context(db, replayed.id, original.id, input_sha256)
        db.commit()
    except ValueError as exc:
        db.rollback()
        raise HTTPException(409, str(exc)) from exc
    return {**result, "replay_of": original.id, "input_sha256": input_sha256}


@router.post("/runs/{id}/gates/{node_id}/approve")
def approve(
    id: str,
    node_id: str,
    tasks: BackgroundTasks,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    key = node_id if node_id.startswith(id + ":") else id + ":" + node_id
    tenant_id = atlas_principal_tenant(reviewer)
    run = db.scalar(select(DepartmentRun).where(DepartmentRun.id == id, DepartmentRun.tenant_id == tenant_id))
    if run is None:
        raise HTTPException(404, "Unknown run")
    if run.blueprint_id == "decision-outcome-replan":
        job = db.scalar(select(AgentRunJobRecord).where(
            AgentRunJobRecord.run_id == id,
            AgentRunJobRecord.tenant_id == tenant_id,
        ))
        try:
            _current_replan_context(db, {
                "_agent_run_id": id,
                "_platform_input": job.execution_context_json.get("input_contract") if job else None,
            })
        except (ValueError, TypeError, KeyError) as exc:
            raise HTTPException(409, "The pinned reopening changed; start a new local replan") from exc
    changed = db.execute(
        update(WorkNodeRecord)
        .where(
            WorkNodeRecord.run_id == id,
            WorkNodeRecord.tenant_id == tenant_id,
            WorkNodeRecord.id == key,
            WorkNodeRecord.gate_type == "human",
            WorkNodeRecord.status == "verifying",
        )
        .values(status="passed")
    )
    if not changed.rowcount:
        raise HTTPException(409, "Gate is not awaiting approval")
    r = run
    r.status = "running"
    try:
        requeue_approved_run(db, id)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(409, str(exc)) from exc
    event(db, r, db.get(WorkNodeRecord, key), "passed", f"Approved by authenticated reviewer {reviewer}")
    tasks.add_task(execute_next_fair_agent_job, Session)
    return {"approved": True}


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
