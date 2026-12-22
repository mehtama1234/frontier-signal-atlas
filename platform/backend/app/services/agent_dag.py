from datetime import datetime, timezone
import time
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select

from ..db.models import (
    AgentRunCancellationRecord,
    DepartmentRun,
    LabDefinition,
    PlatformContractRecord,
    ProviderCallAttemptRecord,
    ProviderCallResultRecord,
    ThemeRecord,
    WatchlistSignal,
    WorkNodeRecord,
    verified_agent_run_events,
)
from ..db.session import ROOT, Session
from ..routers.decisions import DecisionRun
from ..routers.outcomes import OutcomeRecord
from ..services.rooflineos_task_evaluation import RooflineTaskEvaluationError, verify_rooflineos_task_evaluation
from ..schemas.fabric import SpeculativeWorkload
from ..services.atlas_service import record
from ..services.fabric_router import speculative_simulate
from ..services.lab_runner import execute
from ..services.model_router import (
    EXTRACTION_QUESTION,
    MAX_PROVIDER_CALLS_PER_EXTRACTION,
    MAX_PROVIDER_CALLS_PER_RUN,
    ModelRouter,
    ProviderCallAuditError,
    ProviderCallBudgetExceeded,
    ProviderCallCancelled,
)
from ..services.phase_reference import _survival_rate
from ..services.provenance import producer_revision as _producer_revision
from .agent_dag_helpers import (
    PLANS,
    _canonical_digest,
    _platform_contract_validator,
    _validate_platform_contract,
    agentos_producer,
    build_flywheel_alert_payload,
    build_live_source_ingest_payload,
    build_live_why_ladder,
    build_local_kpi_followup_work_plan,
    build_plan_review_contracts,
    build_replan_proposal,
    build_watchlist_audit_event,
    check_arithmetic_ast_subset,
    project_plan_verification_summary,
    run_isolated_clamp_pytest,
    validate_import_plan_inputs,
    validate_provider_budget_contract,
    validate_watchlist_thresholds,
    verify_local_kpi_followup_work_plan_payload,
    verify_plan_bounds_payload,
    verify_plan_policy_payload,
    verify_plan_provenance_payload,
    verify_replan_proposal_payload,
    verify_source_file_sha256,
)


def _current_replan_context(db, prior: dict) -> dict:
    """Re-read and verify the exact unresolved outcome when each replan gate runs."""
    from ..routers.decisions import DecisionRun
    from ..routers.outcomes import OutcomeOrigin, OutcomeRecord, _resolve_origin, snapshot, unresolved_reopening_ids

    agent_run = db.get(DepartmentRun, prior.get("_agent_run_id"))
    context = prior.get("_platform_input")
    if (
        agent_run is None
        or agent_run.blueprint_id != "decision-outcome-replan"
        or not isinstance(context, dict)
        or set(context) != {"decision_run_id", "opening_sample_id", "tenant_id"}
        or context["tenant_id"] != agent_run.tenant_id
    ):
        raise ValueError("AgentOS replan context is missing or mismatched")
    decision = db.scalar(
        select(DecisionRun).where(
            DecisionRun.id == context["decision_run_id"],
            DecisionRun.tenant_id == agent_run.tenant_id,
        )
    )
    if decision is None or not decision.signed_review:
        raise ValueError("The linked signed DecisionRun is no longer available in this tenant")
    opening = db.get(OutcomeRecord, (decision.id, context["opening_sample_id"]))
    rows = list(db.scalars(select(OutcomeRecord).where(OutcomeRecord.run_id == decision.id)))
    if opening is None or not opening.reopen or opening.sample_id not in unresolved_reopening_ids(rows):
        raise ValueError("The linked DecisionOutcome reopening is no longer unresolved")
    event_ref = next(
        (event for event in verified_agent_run_events(db, agent_run)
         if event.get("event_type") == "decision_outcome_replan"),
        None,
    )
    opening_snapshot = snapshot(opening)
    opening_sha256 = _canonical_digest(opening_snapshot)
    decision_sha256 = _canonical_digest({"evidence": decision.evidence, "review": decision.signed_review})
    origin = opening.payload.get("origin_observation")
    if not isinstance(origin, dict) or len(origin.get("sha256", "")) != 64:
        raise ValueError("The reopening has no valid pinned origin")
    resolved_origin = _resolve_origin(
        db,
        decision,
        OutcomeOrigin.model_validate({"kind": origin.get("kind"), "id": origin.get("id")}),
        agent_run.tenant_id,
    )
    if resolved_origin != origin:
        raise ValueError("The pinned origin changed since the reopening was recorded")
    if (
        event_ref is None
        or event_ref.get("decision_run_id") != decision.id
        or event_ref.get("opening_sample_id") != opening.sample_id
        or event_ref.get("opening_sha256") != opening_sha256
        or event_ref.get("decision_snapshot_sha256") != decision_sha256
        or event_ref.get("origin_observation") != origin
    ):
        raise ValueError("Reopening evidence changed after the replan was queued")
    return {
        "decision_run_id": decision.id,
        "decision_snapshot_sha256": decision_sha256,
        "opening_sample_id": opening.sample_id,
        "opening_sha256": opening_sha256,
        "origin_observation": origin,
        "additional_evidence_required": opening.payload.get("additional_evidence_required"),
    }


def _verified_local_kpi_followup_input(db, value: dict, tenant_id: str) -> dict:
    """Recheck the accepted proposal and all source digests for this tenant."""
    from ..db.models import PlatformContractRecord
    from ..routers.local_kpis import (
        LocalKpiRuleRecord, _verified_followup_outcome,
        _verified_local_kpi_replan_decision,
    )

    base_fields = frozenset({
        "tenant_id", "proposal_ref", "proposal_sha256", "proposal_review_ref", "proposal_review_sha256",
    })
    replan_fields = frozenset({"replan_decision_ref", "replan_decision_sha256"})
    value_fields = frozenset(value) if isinstance(value, dict) else frozenset()
    if value_fields not in {base_fields, base_fields | replan_fields} or value.get("tenant_id") != tenant_id:
        raise ValueError("Local KPI follow-up input is missing or belongs to another tenant")
    proposal = db.get(PlatformContractRecord, value["proposal_ref"])
    review = db.get(PlatformContractRecord, value["proposal_review_ref"])
    if (
        proposal is None or proposal.tenant_id != tenant_id
        or proposal.contract_type != "AgentLocalKpiFollowupProposal"
        or _canonical_digest(proposal.contract_json) != proposal.sha256
        or proposal.sha256 != value["proposal_sha256"]
        or review is None or review.tenant_id != tenant_id
        or review.contract_type != "AgentLocalKpiFollowupReview"
        or _canonical_digest(review.contract_json) != review.sha256
        or review.sha256 != value["proposal_review_sha256"]
        or review.contract_json.get("proposal_ref") != proposal.id
        or review.contract_json.get("proposal_sha256") != proposal.sha256
        or review.contract_json.get("decision") != "accept_for_internal_followup"
    ):
        raise ValueError("The local KPI follow-up proposal or its accepted review changed")
    _validate_platform_contract(proposal.contract_json)
    _validate_platform_contract(review.contract_json)
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    if outcome.evaluated_by is None:
        raise ValueError("The local KPI outcome evaluator identity is unknown; a new independent follow-up cannot be authorized")
    rule = db.get(LocalKpiRuleRecord, outcome.payload["rule_ref"])
    if rule is None or rule.tenant_id != tenant_id:
        raise ValueError("The local KPI follow-up rule is missing from this tenant")
    if (
        review.contract_json.get("outcome_ref") != outcome.id
        or review.contract_json.get("outcome_sha256") != outcome.outcome_sha256
    ):
        raise ValueError("The accepted follow-up review no longer matches its KPI breach")
    result = {
        "tenant_id": tenant_id,
        "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "proposal_review_ref": review.id, "proposal_review_sha256": review.sha256,
        "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
        "rule_ref": outcome.payload["rule_ref"], "rule_sha256": outcome.payload["rule_sha256"],
        "benchmark_ref": outcome.payload["benchmark_ref"], "benchmark_sha256": outcome.payload["benchmark_sha256"],
        "proposal_author": proposal.contract_json["authored_by"],
        "proposal_reviewer": review.contract_json["reviewer_id"],
        "outcome_evaluator": outcome.evaluated_by,
        "rule_author": rule.authored_by,
    }
    if replan_fields <= value_fields:
        decision_record = db.get(PlatformContractRecord, value["replan_decision_ref"])
        if (
            decision_record is None or decision_record.tenant_id != tenant_id
            or decision_record.sha256 != value["replan_decision_sha256"]
        ):
            raise ValueError("The independent replan decision is missing or changed")
        if (decision_record.authenticated_actor_id is None
                or decision_record.authenticated_actor_id != decision_record.contract_json.get("reviewer_id")):
            raise ValueError("The independent replan decision actor is missing or inconsistent")
        decision = _verified_local_kpi_replan_decision(db, decision_record, tenant_id)
        if (
            decision.get("decision") != "accept_replan" or not decision.get("replan_allowed")
            or decision.get("proposal_ref") != proposal.id
            or decision.get("proposal_sha256") != proposal.sha256
        ):
            raise ValueError("The reopening has no accepted independent replan decision")
        result.update({
            "replan_decision_ref": decision_record.id,
            "replan_decision_sha256": decision_record.sha256,
            "reopening_ref": decision["reopening_ref"],
            "reopening_sha256": decision["reopening_sha256"],
            "replan_reviewer": decision["reviewer_id"],
            "replan_comparison": decision["comparison"],
        })
    return result


def _current_local_kpi_followup_context(db, prior: dict) -> dict:
    run = db.get(DepartmentRun, prior.get("_agent_run_id"))
    if run is None or run.blueprint_id != "local-kpi-followup":
        raise ValueError("AgentOS local KPI follow-up run is missing")
    context = _verified_local_kpi_followup_input(db, prior.get("_platform_input"), run.tenant_id)
    event_ref = next((item for item in verified_agent_run_events(db, run) if item.get("event_type") == "agent_local_kpi_followup"), None)
    required_keys = [
        "proposal_ref", "proposal_sha256", "proposal_review_ref", "proposal_review_sha256",
        "outcome_ref", "outcome_sha256", "rule_ref", "rule_sha256", "benchmark_ref", "benchmark_sha256",
    ]
    if "replan_decision_ref" in context:
        required_keys.extend(["replan_decision_ref", "replan_decision_sha256", "reopening_ref", "reopening_sha256"])
    if event_ref is None or any(event_ref.get(key) != context[key] for key in required_keys):
        raise ValueError("Pinned local KPI follow-up inputs changed after the DAG was queued")
    return context


def _record_plan_review_contracts(db, run, run_nodes):
    """Append shared contracts once imported MissionSpec and PlanBundle are valid."""
    run_events = verified_agent_run_events(db, run)
    if any(e.get("event_type") == "platform_contracts_recorded" for e in run_events):
        return
    imported = next((n.output_json for n in run_nodes if n.role == "import_plan" and n.status == "passed"), None)
    if not isinstance(imported, dict):
        return
    execution_plan, experiment, receipt = build_plan_review_contracts(
        run_id=run.id,
        created=run.created_at,
        run_status=run.status,
        run_events=run_events,
        run_nodes=run_nodes,
        imported=imported,
        started_monotonic=getattr(run, "_platform_started_monotonic", time.monotonic()),
        producer_revision=_producer_revision(),
    )
    execution_id, run_id, decision_id = execution_plan["id"], experiment["id"], receipt["id"]
    for contract in (execution_plan, experiment, receipt):
        db.add(PlatformContractRecord(
            id=contract["id"], run_id=run.id, tenant_id=run.tenant_id, contract_type=contract["contract_type"],
            sha256=_canonical_digest(contract), contract_json=contract,
        ))
    run.events = [*(run.events or []), {
        "event_type": "platform_contracts_recorded",
        "contract_refs": [execution_id, run_id, decision_id],
        "contract_sha256": {execution_id: _canonical_digest(execution_plan), run_id: _canonical_digest(experiment), decision_id: _canonical_digest(receipt)},
    }]
    db.commit()


def _record_local_kpi_followup_work_plan(db, run, prior: dict) -> None:
    work_plan = prior.get("local_kpi_followup_work_plan")
    expected_sha = prior.get("local_kpi_followup_work_plan_sha256")
    if not isinstance(work_plan, dict) or expected_sha != _canonical_digest(work_plan):
        raise ValueError("Verified local KPI work plan is missing or has changed")
    _validate_platform_contract(work_plan)
    existing = db.get(PlatformContractRecord, work_plan["id"])
    if existing is not None:
        if (
            existing.tenant_id != run.tenant_id or existing.run_id != run.id
            or existing.contract_type != work_plan["contract_type"] or existing.sha256 != expected_sha
            or existing.contract_json != work_plan
        ):
            raise ValueError("A conflicting local KPI follow-up work plan already exists")
        return
    db.add(PlatformContractRecord(
        id=work_plan["id"], run_id=run.id, tenant_id=run.tenant_id,
        contract_type=work_plan["contract_type"], sha256=expected_sha, contract_json=work_plan,
    ))
    run.events = [*(run.events or []), {
        "event_type": "agent_local_kpi_followup_work_plan_recorded",
        "proposal_ref": work_plan["proposal_ref"], "proposal_sha256": work_plan["proposal_sha256"],
        "outcome_ref": work_plan["outcome_ref"], "outcome_sha256": work_plan["outcome_sha256"],
        "work_plan_ref": work_plan["id"], "work_plan_sha256": expected_sha,
        "measurement_authorized": False, "execution_authorized": False,
    }]


def nodes(db, id, tenant_id: str | None = None):
    filters = [WorkNodeRecord.run_id == id]
    if tenant_id is not None:
        filters.append(WorkNodeRecord.tenant_id == tenant_id)
    return list(
        db.scalars(
            select(WorkNodeRecord)
            .where(*filters)
            .order_by(WorkNodeRecord.step_order)
        )
    )


def event(db, r, n, status, log, **extra):
    n.status = status
    n.gate_log += log + "\n"
    entry = dict(
        node_id=n.id,
        status=status,
        retries=n.retries,
        gate_log=log,
        tokens_used=r.total_tokens_used,
    )
    if extra:
        entry.update(extra)
    r.events = [*r.events, entry]
    db.commit()


def produce(
    db, role, prior, *, max_provider_calls=None, provider_timeout_seconds=10,
    before_provider_call=None, after_provider_call=None, cancel_check=None,
):
    if role == "pin_local_kpi_followup":
        return {**prior, "local_kpi_followup_context": _current_local_kpi_followup_context(db, prior)}
    if role == "draft_local_kpi_followup_work_plan":
        context = _current_local_kpi_followup_context(db, prior)
        agent_run = db.get(DepartmentRun, prior.get("_agent_run_id"))
        if agent_run is None:
            raise ValueError("AgentOS local KPI follow-up run disappeared before work plan drafting")
        work_plan, work_plan_sha256 = build_local_kpi_followup_work_plan(
            run_id=agent_run.id,
            created_at_iso=agent_run.created_at.isoformat(),
            context=context,
            producer_revision=_producer_revision(),
        )
        return {**prior, "local_kpi_followup_work_plan": work_plan,
                "local_kpi_followup_work_plan_sha256": work_plan_sha256}
    if role == "verify_local_kpi_followup_work_plan":
        context = _current_local_kpi_followup_context(db, prior)
        verification = verify_local_kpi_followup_work_plan_payload(
            prior.get("local_kpi_followup_work_plan"),
            prior.get("local_kpi_followup_work_plan_sha256"),
            context,
            prior.get("_agent_run_id"),
        )
        return {**prior, "local_kpi_followup_verification": verification}
    if role == "pin_reopening":
        context = _current_replan_context(db, prior)
        required = context.get("additional_evidence_required")
        if not isinstance(required, str) or not required.strip():
            raise ValueError("The reopening does not state the additional evidence required")
        return {**prior, "replan_context": context}
    if role == "draft_replan":
        context = prior.get("replan_context")
        if not isinstance(context, dict):
            raise ValueError("A verified reopening is required before drafting a replan")
        agent_run = db.get(DepartmentRun, prior.get("_agent_run_id"))
        if agent_run is None:
            raise ValueError("AgentOS run disappeared before the replan draft")
        proposal, proposal_sha256 = build_replan_proposal(
            run_id=agent_run.id,
            created_at_iso=agent_run.created_at.isoformat(),
            context=context,
            producer_revision=_producer_revision(),
        )
        return {**prior, "replan_proposal": proposal, "replan_proposal_sha256": proposal_sha256}
    if role == "verify_replan":
        context = _current_replan_context(db, prior)
        verification = verify_replan_proposal_payload(
            prior.get("replan_proposal"),
            prior.get("replan_proposal_sha256"),
            context,
        )
        return {**prior, "replan_verification": verification}
    if role == "import_plan":
        payload = prior.get("_platform_input")
        mission, _evidence_bundles, plan, imported = validate_import_plan_inputs(payload)
        source_run = payload.get("task_evaluation_run")
        if source_run is not None:
            if not isinstance(source_run, dict):
                raise ValueError("RooflineOS task evaluation must be an ExperimentRun contract")
            _validate_platform_contract(source_run)
            agent_run = db.get(DepartmentRun, prior.get("_agent_run_id"))
            if agent_run is None:
                raise ValueError("AgentOS run context is missing for task-evaluation verification")
            try:
                source_validation = verify_rooflineos_task_evaluation(
                    source_run, mission=mission, plan=plan, tenant_id=agent_run.tenant_id,
                )
            except RooflineTaskEvaluationError as exc:
                raise ValueError(str(exc)) from exc
            imported["task_evaluation_run"] = source_run
            imported["task_evaluation_validation"] = source_validation
        return imported
    if role == "verify_plan_provenance":
        return {**prior, "provenance_verifier": verify_plan_provenance_payload(prior)}
    if role == "verify_plan_bounds":
        return {**prior, "bounds_verifier": verify_plan_bounds_payload(prior)}
    if role == "verify_plan_policy":
        return {**prior, "policy_verifier": verify_plan_policy_payload(prior)}
    if role == "record_plan_verification":
        return project_plan_verification_summary(prior)
    if role == "ingest":
        if prior.get("_live_source_text") is not None:
            return build_live_source_ingest_payload(
                prior["_live_source_text"],
                prior.get("_router_mode", "local_replay"),
            )
        lab_keys = {
            (lab.repo_id, lab.topic)
            for lab in db.scalars(select(LabDefinition))
        }
        def _valid_theme(t):
            mml = t.mml_json or {}
            ev = mml.get("evidence") or {}
            wl = mml.get("why_ladder") or {}
            if not (ev.get("source_sha256") and ev.get("source") and t.deep_survey_md and wl.get("disproof_test")):
                return False
            if (t.repo_id, t.slug) not in lab_keys and (t.repo_id, t.title) not in lab_keys:
                return False
            return verify_source_file_sha256(ROOT / t.repo_id, ev["source"], ev["source_sha256"])

        t = next(
            (
                t
                for t in db.scalars(select(ThemeRecord).order_by(ThemeRecord.id))
                if _valid_theme(t)
            ),
            None,
        )
        if not t:
            raise ValueError("No evidence-pinned MML source available")
        return {"theme_id": t.id}
    if role in ("extract", "why_ladder", "lab_check"):
        if prior.get("live_source"):
            if role == "extract":
                router = ModelRouter()
                router.timeout_s = provider_timeout_seconds
                res = router.route_extraction(
                    question=EXTRACTION_QUESTION,
                    packet_lines=prior["packet_lines"],
                    mode=prior.get("router_mode", "local_replay"),
                    max_provider_calls=(
                        MAX_PROVIDER_CALLS_PER_EXTRACTION
                        if max_provider_calls is None else max_provider_calls
                    ),
                    before_provider_call=before_provider_call,
                    after_provider_call=after_provider_call,
                    cancel_check=cancel_check,
                )
                ans = res["answer"]
                if ans != "ABSENT" and ans not in prior["packet_lines"]:
                    raise ValueError("Citation outside live source packet")
                cited_span = prior["packet_lines"].get(ans, "ABSENT")
                return {
                    **prior,
                    "sha256": prior["source_sha256"],
                    "extraction": res,
                    "cited_span": cited_span,
                }
            if role == "why_ladder":
                return {**prior, "why_ladder": build_live_why_ladder(prior.get("cited_span") or "")}
            if not prior.get("why_ladder", {}).get("disproof_test"):
                raise ValueError("Missing disproof test in live source why_ladder")
            return {
                **prior,
                "metrics": {
                    "live_source_verified": 1,
                    "estimated_cpu_s": prior["extraction"]["estimated_cpu_s"],
                    "escalated": int(bool(prior["extraction"]["escalated"])),
                },
            }
        t = db.get(ThemeRecord, prior["theme_id"])
        if role == "extract":
            evidence = t.mml_json["evidence"]
            root = (ROOT / t.repo_id).resolve()
            path = (root / evidence["source"]).resolve()
            if not path.is_relative_to(root):
                raise ValueError("Citation outside repository")
            if not verify_source_file_sha256(root, evidence["source"], evidence["source_sha256"]):
                raise ValueError("Citation digest mismatch")
            return {**prior, "sha256": evidence["source_sha256"]}
        if role == "why_ladder":
            ladder = t.mml_json["why_ladder"]
            if not ladder.get("disproof_test"):
                raise ValueError("Missing disproof test")
            return {**prior, "why_ladder": ladder}
        lab = db.scalar(
            select(LabDefinition).where(
                LabDefinition.repo_id == t.repo_id,
                LabDefinition.topic.in_([t.slug, t.title]),
            )
        )
        if not lab:
            raise ValueError("No matching verified lab")
        return {**prior, "metrics": execute(Path(lab.file_path))["metrics"]}
    if role == "publish":
        return {**prior, "review_status": "accepted"}
    if role == "fetch_kpi":
        s = db.scalar(select(WatchlistSignal).order_by(WatchlistSignal.id))
        if not s:
            raise ValueError("No watchlist source available")
        return record(s)
    if role in ("red_team", "threshold_check"):
        validate_watchlist_thresholds(prior)
        return {**prior, "reviewed": True}
    if role == "kelly_survival":
        return {**prior, "survival_pct": _survival_rate(1.0, 0.65)}
    if role == "spec":
        return {
            "contract": "Clamp probabilities to [0, 1]",
            "examples": [[-1, 0], [0.4, 0.4], [2, 1]],
        }
    if role == "implement":
        return {**prior, "source": "def clamp(p):\n    return max(0, min(1, p))\n"}
    if role == "pytest":
        run_isolated_clamp_pytest(prior["source"], prior["examples"])
        return {**prior, "pytest": "passed"}
    check_arithmetic_ast_subset(prior["source"])
    return {**prior, "lint": "passed"}


def _emit_flywheel_alert(db, r, n, reason):
    link = next(
        (e for e in verified_agent_run_events(db, r) if e.get("event_type") == "decision_run_link"),
        None,
    )
    decision_run_id = link.get("decision_run_id") if link else None
    decision_run = db.get(DecisionRun, decision_run_id) if decision_run_id else None
    if decision_run is None or decision_run.tenant_id != r.tenant_id or not decision_run.signed_review:
        decision_run_id = None
    sample_id, alert, observation = build_flywheel_alert_payload(
        run_id=r.id,
        node_id=n.id,
        role=n.role,
        gate_type=n.gate_type,
        retries=n.retries,
        reason=reason,
        decision_run_id=decision_run_id,
        tokens_used=r.total_tokens_used,
        tokens_saved=r.tokens_saved_by_routing,
    )
    if decision_run is not None and decision_run.signed_review:
        existing = db.get(OutcomeRecord, (decision_run.id, sample_id))
        if existing is None:
            db.add(
                OutcomeRecord(
                    run_id=decision_run.id,
                    sample_id=sample_id,
                    recorded_at=datetime.now(timezone.utc).isoformat(),
                    payload=observation,
                    reopen=True,
                )
            )
    r.events = [*r.events, alert]
    db.commit()


class AgentRunCancelled(Exception):
    pass


class AgentRunWallTimeExceeded(ProviderCallBudgetExceeded):
    pass


def _apply_cancellation_if_requested(db, run: DepartmentRun) -> bool:
    if run is None:
        return False
    request = db.get(AgentRunCancellationRecord, run.id)
    if request is None:
        return False
    if not any(item.get("event_type") == "run_cancelled" for item in verified_agent_run_events(db, run)):
        run.status = "aborted"
        run.events = [
            *(run.events or []),
            {
                "event_type": "run_cancelled",
                "request_record_id": f"agentos:cancel:{run.id}",
                "requested_at": request.requested_at,
                "cancellation_mode": "cooperative_between_steps_and_interruptible_local_provider_transport",
            },
        ]
        db.commit()
    return True


def advance(
    id, inject=None, source_text=None, router_mode="local_replay", input_contract=None,
    max_verifier_steps=None, run_deadline_at=None,
):
    with Session() as db:
        r = db.get(DepartmentRun, id)
        if _apply_cancellation_if_requested(db, r):
            return
        is_plan_review = r.blueprint_id == "roofline-plan-review"
        is_outcome_replan = r.blueprint_id == "decision-outcome-replan"
        is_local_kpi_followup = r.blueprint_id == "local-kpi-followup"
        if is_plan_review and max_verifier_steps is None:
            budget_event = next((e for e in verified_agent_run_events(db, r) if e.get("event_type") == "budget_configured"), {})
            max_verifier_steps = budget_event.get("budget", {}).get("max_verifier_steps", len(PLANS[r.blueprint_id]))
        prior = {"_platform_input": input_contract} if input_contract is not None else (
            {"_live_source_text": source_text, "_router_mode": router_mode}
            if source_text is not None else {}
        )
        if is_plan_review or is_outcome_replan:
            prior["_agent_run_id"] = id
        if is_local_kpi_followup:
            prior["_agent_run_id"] = id
        advance_started = time.monotonic()
        external_provider_mode = router_mode in {"llamacpp_http", "openai_compat"}
        budget_event = next(
            (event for event in verified_agent_run_events(db, r) if event.get("event_type") == "budget_configured"),
            {},
        )
        provider_budget_contract = None
        provider_budget_sha256 = None
        provider_budget = None
        provider_calls_used = 0
        current_node = None

        def remaining_run_seconds() -> float | None:
            if run_deadline_at is None:
                return None
            return max(0.0, float(run_deadline_at) - time.time())

        def exhaust_wall_time(node, boundary: str) -> None:
            reason = f"Active run wall-time budget exhausted before {boundary}"
            budget_seconds = float(budget_event.get("budget", {}).get("max_run_wall_time_seconds", 120))
            active_time_seconds = (
                max(0.0, budget_seconds - (float(run_deadline_at) - time.time()))
                if run_deadline_at is not None else budget_seconds
            )
            r.status = "halted"
            node.status = "escalated"
            node.gate_log = (node.gate_log or "") + reason + ".\n"
            r.events = [
                *(r.events or []),
                {
                    "event_type": "run_wall_time_budget_exhausted",
                    "node_id": node.id,
                    "budget_seconds": budget_seconds,
                    "active_time_seconds": round(active_time_seconds, 6),
                    "boundary": boundary,
                    "enforcement": "cooperative_before_step_or_provider_attempt",
                },
            ]
            event(db, r, node, "escalated", reason)
            _emit_flywheel_alert(db, r, node, reason)
            db.commit()

        def enforce_wall_time(node, boundary: str) -> float | None:
            remaining = remaining_run_seconds()
            if remaining is not None and remaining <= 0:
                exhaust_wall_time(node, boundary)
                return 0.0
            return remaining
        if external_provider_mode:
            contract_row = db.get(PlatformContractRecord, f"agentos:provider-budget:{id}")
            try:
                provider_budget_contract, provider_budget_sha256, provider_budget = validate_provider_budget_contract(
                    contract_row,
                    run_id=id,
                    blueprint_id=r.blueprint_id,
                    router_mode=router_mode,
                    budget_event=budget_event,
                )
            except Exception as exc:
                r.status = "halted"
                r.events = [
                    *(r.events or []),
                    {"event_type": "provider_budget_contract_invalid", "reason": str(exc)},
                ]
                db.commit()
                return
            provider_calls_used = len(list(db.scalars(
                select(ProviderCallAttemptRecord).where(
                    ProviderCallAttemptRecord.run_id == id,
                    ProviderCallAttemptRecord.tenant_id == r.tenant_id,
                )
            )))

        def record_provider_call_attempt():
            nonlocal provider_calls_used
            if _apply_cancellation_if_requested(db, r):
                raise AgentRunCancelled("Agent run cancellation requested before provider call")
            if enforce_wall_time(current_node, "provider attempt") == 0:
                raise AgentRunWallTimeExceeded(
                    "Agent run active wall-time budget exhausted",
                    provider_calls=provider_calls_used,
                )
            if provider_budget is None or provider_calls_used >= provider_budget:
                raise ProviderCallBudgetExceeded(
                    "per-run provider-call budget exhausted",
                    provider_calls=0,
                )
            provider_calls_used += 1
            attempt_id = str(uuid4())
            db.add(ProviderCallAttemptRecord(
                id=attempt_id,
                run_id=id,
                tenant_id=r.tenant_id,
                budget_contract_sha256=provider_budget_sha256,
                attempt_index=provider_calls_used,
            ))
            r.events = [
                *(r.events or []),
                {
                    "event_type": "provider_call_attempt",
                    "attempt": provider_calls_used,
                    "budget": provider_budget,
                    "budget_mode": (
                        "bounded_explicit_source_with_fabric_operator_policy"
                        if budget_event.get("budget_source") == "fabric_operator_policy"
                        else "bounded_explicit_source_only"
                    ),
                    "attempt_record_id": attempt_id,
                    "budget_contract_sha256": provider_budget_sha256,
                    "budget_source": budget_event.get(
                        "budget_source", provider_budget_contract["provider_calls"]["provenance"]
                    ),
                    "fabric_budget_ref": budget_event.get("fabric_budget_ref"),
                    "fabric_budget_sha256": budget_event.get("fabric_budget_sha256"),
                },
            ]
            try:
                db.commit()
            except Exception:
                db.rollback()
                raise

        def provider_cancellation_requested() -> bool:
            return _apply_cancellation_if_requested(db, r)

        def record_provider_call_result(duration_seconds: float, status: str):
            attempt = db.scalar(select(ProviderCallAttemptRecord).where(
                ProviderCallAttemptRecord.run_id == id,
                ProviderCallAttemptRecord.tenant_id == r.tenant_id,
                ProviderCallAttemptRecord.attempt_index == provider_calls_used,
            ))
            if attempt is None or attempt.budget_contract_sha256 != provider_budget_sha256:
                raise ValueError("provider call result has no matching persisted attempt reservation")
            db.add(ProviderCallResultRecord(
                attempt_id=attempt.id,
                run_id=id,
                tenant_id=r.tenant_id,
                status=status,
                duration_seconds=round(duration_seconds, 6),
                duration_source="client_monotonic_clock",
            ))
            r.events = [
                *(r.events or []),
                {
                    "event_type": "provider_call_completed",
                    "attempt": provider_calls_used,
                    "duration_seconds": round(duration_seconds, 6),
                    "duration_source": "client_monotonic_clock",
                    "status": status,
                    "attempt_record_id": attempt.id,
                    "budget_source": budget_event.get(
                        "budget_source", provider_budget_contract["provider_calls"]["provenance"]
                    ),
                    "fabric_budget_ref": budget_event.get("fabric_budget_ref"),
                    "fabric_budget_sha256": budget_event.get("fabric_budget_sha256"),
                },
            ]
            try:
                db.commit()
            except Exception:
                db.rollback()
                raise

        if is_plan_review:
            r._platform_started_monotonic = advance_started
        verifier_step_nodes = {node.id for node in nodes(db, id, r.tenant_id)}
        verifier_steps_used = sum(
            1 for entry in verified_agent_run_events(db, r)
            if entry.get("status") == "verifying" and entry.get("node_id") in verifier_step_nodes
        )
        for n in nodes(db, id, r.tenant_id):
            current_node = n
            if _apply_cancellation_if_requested(db, r):
                return
            if n.status == "passed":
                prior = n.output_json
                continue
            if enforce_wall_time(n, "DAG step") == 0:
                return
            if is_plan_review and verifier_steps_used >= max_verifier_steps:
                r.status = "halted"
                event(db, r, n, "skipped", "Verifier-step budget exhausted before this node")
                _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
                return
            if is_plan_review and time.monotonic() - advance_started >= 10:
                r.status = "halted"
                event(db, r, n, "escalated", "10-second per-advance wall-time budget exceeded")
                _emit_flywheel_alert(db, r, n, "10-second per-advance wall-time budget exceeded")
                if is_plan_review:
                    _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
                return
            if n.gate_type == "human":
                r.status = "halted"
                n.output_json = prior
                event(db, r, n, "verifying", "Awaiting meaning review")
                return
            while True:
                if enforce_wall_time(n, "DAG step attempt") == 0:
                    return
                if _apply_cancellation_if_requested(db, r):
                    return
                if is_plan_review and verifier_steps_used >= max_verifier_steps:
                    r.status = "halted"
                    event(db, r, n, "escalated", "Verifier-step budget exhausted before retry")
                    _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
                    return
                if is_plan_review:
                    verifier_steps_used += 1
                event(db, r, n, "running", "Started " + n.role)
                try:
                    event(db, r, n, "verifying", "Checking " + n.gate_type)
                    if inject == n.role and n.retries == 0:
                        raise ValueError("Injected gate failure")
                    if external_provider_mode and n.role == "extract" and prior.get("live_source"):
                        remaining_for_call = enforce_wall_time(n, "provider attempt")
                        if remaining_for_call == 0:
                            raise AgentRunWallTimeExceeded(
                                "Agent run active wall-time budget exhausted",
                                provider_calls=provider_calls_used,
                            )
                        request_timeout = float(provider_budget_contract["request_limits"]["request_timeout_seconds"])
                        if remaining_for_call is not None:
                            request_timeout = min(request_timeout, remaining_for_call)
                        remaining_provider_calls = max(0, provider_budget - provider_calls_used)
                        output = produce(
                            db,
                            n.role,
                            prior,
                            max_provider_calls=min(
                                MAX_PROVIDER_CALLS_PER_EXTRACTION,
                                remaining_provider_calls,
                            ),
                            provider_timeout_seconds=request_timeout,
                            before_provider_call=record_provider_call_attempt,
                            after_provider_call=record_provider_call_result,
                            cancel_check=provider_cancellation_requested,
                        )
                    else:
                        output = produce(db, n.role, prior)
                    if _apply_cancellation_if_requested(db, r):
                        return
                    if remaining_run_seconds() is not None and remaining_run_seconds() <= 0:
                        exhaust_wall_time(n, "provider response or verifier completion")
                        return
                    if not isinstance(output, dict) or not output:
                        raise ValueError("Expected a populated artifact")
                    if is_plan_review and time.monotonic() - advance_started >= 10:
                        raise ValueError("10-second per-advance wall-time budget exceeded")
                    # Deterministic routing budget estimates, not provider billing.
                    deterministic_local = is_plan_review or is_outcome_replan or is_local_kpi_followup
                    cost = 0 if deterministic_local else (256 if n.reasoning_mode == "think" else 64)
                    r.total_tokens_used += cost
                    r.tokens_saved_by_routing += 0 if deterministic_local else 256 - cost
                    if deterministic_local:
                        fabric_metrics = {}
                    else:
                        sim = speculative_simulate(
                            SpeculativeWorkload(
                                draft_model="0.5B",
                                target_model="7B",
                                output_tokens=cost,
                                kv_prefix_share=0.5,
                                precision="q4_k_m",
                            )
                        )
                        fabric_metrics = {
                            "fabric_ms_saved": round(max(0.0, sim["baseline_total_ms"] - sim["speculative_total_ms"]), 2),
                            "fabric_baseline_ms": sim["baseline_total_ms"],
                            "fabric_speculative_ms": sim["speculative_total_ms"],
                            "fabric_speedup": sim["total_speedup"],
                        }
                    n.output_json = prior = output
                    if is_local_kpi_followup and n.role == "verify_local_kpi_followup_work_plan":
                        _record_local_kpi_followup_work_plan(db, r, output)
                    event(
                        db,
                        r,
                        n,
                        "passed",
                        "Artifact verified",
                        **fabric_metrics,
                    )
                    break
                except AgentRunCancelled:
                    return
                except ProviderCallCancelled:
                    # The cancellation callback has already durably marked the
                    # run aborted; the local child transport was terminated.
                    return
                except AgentRunWallTimeExceeded:
                    return
                except ProviderCallAuditError as exc:
                    if not external_provider_mode:
                        raise
                    r.status = "halted"
                    event(db, r, n, "escalated", str(exc))
                    _emit_flywheel_alert(db, r, n, str(exc))
                    return
                except ProviderCallBudgetExceeded as exc:
                    if not external_provider_mode:
                        raise
                    r.status = "halted"
                    event(
                        db,
                        r,
                        n,
                        "escalated",
                        str(exc),
                        provider_calls_used=provider_calls_used,
                        provider_calls_budget=provider_budget,
                    )
                    _emit_flywheel_alert(db, r, n, str(exc))
                    return
                except Exception as exc:
                    if run_deadline_at is not None and time.time() >= float(run_deadline_at):
                        exhaust_wall_time(n, "provider response or verifier completion")
                        return
                    if is_plan_review and not n.output_json:
                        n.output_json = prior
                    if n.retries >= n.max_retries:
                        r.status = "halted"
                        event(db, r, n, "escalated", str(exc))
                        _emit_flywheel_alert(db, r, n, str(exc))
                        if is_plan_review:
                            _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
                        return
                    n.retries += 1
                    event(db, r, n, "retrying", str(exc))
        if _apply_cancellation_if_requested(db, r):
            return
        r.status = "completed"
        if is_plan_review:
            _record_plan_review_contracts(db, r, nodes(db, id, r.tenant_id))
        if r.blueprint_id == "2027-watchlist-audit":
            signals = list(
                db.scalars(select(WatchlistSignal).order_by(WatchlistSignal.id))
            )
            r.events = [
                *r.events,
                build_watchlist_audit_event(
                    blueprint_id=r.blueprint_id,
                    verified_events=verified_agent_run_events(db, r),
                    signals=signals,
                    total_tokens_used=r.total_tokens_used,
                    tokens_saved_by_routing=r.tokens_saved_by_routing,
                ),
            ]
        db.commit()
