from __future__ import annotations

import hashlib
import time
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from sqlalchemy import select, text, update

from app.db.models import PlatformContractRecord
from app.routers.agents import AgentPlanReviewDecisionRecord, decide_plan_review
from app.routers.local_kpis import (
    LocalKpiEvaluateInput,
    LocalKpiOutcomeRecord,
    LocalKpiOutcomeReviewInput,
    LocalKpiOutcomeReviewRecord,
    LocalKpiReplanDecisionInput,
    LocalKpiReplanFabricPlanInput,
    LocalKpiReplanFabricPlanReviewInput,
    LocalKpiReplanFabricSimulationAuthorizationInput,
    LocalKpiReplanFabricMeasurementAuthorizationInput,
    LocalKpiRuleInput,
    LocalKpiRuleRecord,
    LocalKpiRuleReviewInput,
    LocalKpiRuleReviewRecord,
    LocalKpiMeasurementAuthorizationInput,
    authorize_and_measure_local_kpi_followup,
    create_local_kpi_rule,
    create_local_kpi_replan_fabric_plan,
    authorize_and_run_local_kpi_replan_fabric_simulation,
    authorize_and_measure_local_kpi_replan_fabric,
    evaluate_local_kpi_rule,
    list_local_kpis,
    review_local_kpi_outcome,
    review_local_kpi_replan_decision,
    review_local_kpi_replan_fabric_plan,
    review_local_kpi_followup,
    review_local_kpi_rule,
    _classify_local_kpi_value,
    _verified_kpi_interpretation,
    LOCAL_KPI_INTERPRETATION_POLICY_V1,
)
from app.routers.outcomes import RevisedFabricPlanInput
from app.services.outcome_replan_planner import build_revised_fabric_plan
from local_kpi_replan_fixture import deterministic_local_benchmark


def _accepted_benchmark(client) -> str:
    source_decision = SimpleNamespace(id="decision-run-local-kpi")
    requirement = "Compare the pinned source with the unresolved requirement."
    opening = SimpleNamespace(sample_id="sample-local-kpi", payload={
        "additional_evidence_required": requirement
    })
    pin = {
        "id": "atlas:outcome-evidence:local-kpi", "producer": {
            "system": "signal_desk", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": "fixture",
        }, "source_reference": "https://example.test/evidence", "source_revision": "fixture-r1",
        "locator": "section 1", "excerpt_sha256": "a" * 64, "created_at": "2026-12-05T00:00:00Z",
    }
    review = {
        "id": "atlas:outcome-evidence-review:local-kpi", "contract_version": "1.5.0",
        "reviewer_id": "evidence-reviewer", "requirement_text": requirement,
        "requirement_sha256": hashlib.sha256(requirement.encode()).hexdigest(),
        "requirement_assessment": "The cited source passage addresses this comparison requirement.",
    }
    plan_input = build_revised_fabric_plan(
        source_decision, opening, pin, review, RevisedFabricPlanInput(device_memory_gb=80)
    )
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": plan_input,
    })
    assert response.status_code == 201, response.text
    run_id = response.json()["id"]
    run = client.get(f"/api/v1/departments/runs/{run_id}").json()
    candidate_id = next(node["output_json"]["plan_bundle"]["candidates"][0]["candidate_id"]
                        for node in run["nodes"] if node["role"] == "import_plan")
    from app.schemas.agents import PlanReviewDecisionInput
    with client.sessions() as db:
        decision = decide_plan_review(
            run_id,
            PlanReviewDecisionInput(
                decision="accept_for_local_simulation",
                selected_candidate_id=candidate_id,
                rationale="The candidate is suitable for the bounded local plan benchmark.",
            ),
            reviewer="independent-plan-reviewer",
            db=db,
        )
        assert decision["local_benchmark"] is not None
    return decision["local_benchmark"]["id"]


def test_local_kpi_interpretation_policy_pins_boundaries_and_rejects_drift():
    policy = LOCAL_KPI_INTERPRETATION_POLICY_V1
    assert _classify_local_kpi_value(5.0, 5.0, 20.0, policy) == "on_track"
    assert _classify_local_kpi_value(20.0, 5.0, 20.0, policy) == "watch"
    assert _classify_local_kpi_value(20.0001, 5.0, 20.0, policy) == "breach"
    with pytest.raises(HTTPException):
        _classify_local_kpi_value(float("nan"), 5.0, 20.0, policy)
    with pytest.raises(HTTPException):
        _verified_kpi_interpretation({"interpretation_policy": {**policy, "breach_boundary": "value >= breach_above_ms"}, "interpretation_policy_sha256": "a" * 64})


def test_reviewed_local_kpi_rule_creates_private_durable_outcome(client, monkeypatch):
    from app.routers import local_kpis

    benchmark_id = _accepted_benchmark(client)
    with client.sessions() as db:
        baseline_record = db.get(PlatformContractRecord, benchmark_id)
        baseline_median = baseline_record.contract_json["benchmark"]["median_ms"]
        source_run_id = baseline_record.contract_json["run_id"]
        monkeypatch.setattr(local_kpis, "atlas_principal_tenant", lambda _reviewer: "legacy")
        body = LocalKpiRuleInput(
            name="Local planner timing test",
            target_max_ms=baseline_median * 0.0001,
            breach_above_ms=baseline_median * 0.0002,
            rationale="Exercise a breach outcome without treating it as model or hardware evidence.",
        )
        rule = create_local_kpi_rule(body, reviewer="rule-author", db=db)
        assert rule["rule"]["contract_version"] == "1.8.0"
        assert rule["rule"]["interpretation_policy"]["policy_version"] == "1.0.0"
        assert rule["rule"]["interpretation_policy_sha256"] == local_kpis._canonical_digest(rule["rule"]["interpretation_policy"])
        with pytest.raises(HTTPException) as self_review:
            review_local_kpi_rule(rule["id"], LocalKpiRuleReviewInput(
                decision="accept", rationale="The author cannot independently approve this local KPI rule."
            ), reviewer="rule-author", db=db)
        assert self_review.value.status_code == 403
        reviewed_rule = review_local_kpi_rule(rule["id"], LocalKpiRuleReviewInput(
            decision="accept", rationale="The metric scope and thresholds are clear for local planner timing."
        ), reviewer="rule-reviewer", db=db)
        assert reviewed_rule["review_status"] == "accept"
        with pytest.raises(HTTPException) as wrong_benchmark:
            evaluate_local_kpi_rule(rule["id"], LocalKpiEvaluateInput(
                benchmark_id="unknown-benchmark", request_key="unknown-benchmark-eval"
            ), reviewer="evaluator", db=db)
        assert wrong_benchmark.value.status_code == 404
        with pytest.raises(HTTPException) as author_eval:
            evaluate_local_kpi_rule(rule["id"], LocalKpiEvaluateInput(
                benchmark_id=benchmark_id, request_key="author-eval"
            ), reviewer="rule-author", db=db)
        assert author_eval.value.status_code == 403
        evaluation_input = LocalKpiEvaluateInput(benchmark_id=benchmark_id, request_key="plan-bench-eval-1")
        outcome = evaluate_local_kpi_rule(rule["id"], evaluation_input, reviewer="evaluator", db=db)
        assert outcome["evaluated_by"] == "evaluator"
        assert outcome["contract_type"] == "LocalKpiEvaluation"
        assert outcome["interpretation_policy_version"] == "1.0.0"
        assert outcome["interpretation_policy_sha256"] == rule["rule"]["interpretation_policy_sha256"]
        assert outcome["state"] == "breach"
        assert outcome["follow_up_state"] == "awaiting_human_followup"
        assert outcome["evidence_class"] == "local_measured_unattested"
        assert outcome["hardware_evidence"] == outcome["model_kpi_evidence"] == "unknown"
        assert outcome["claims_allowed"] is False
        assert outcome["execution_authorized"] is outcome["deployment_authorized"] is False
        listed = local_kpis.list_local_kpis(reviewer="operations-reader", db=db)
        listed_outcome = next(item for item in listed["outcomes"] if item["id"] == outcome["id"])
        assert listed_outcome["source_agentos_run"]["id"] == source_run_id
        assert listed_outcome["source_agentos_run"]["event_count"] > 0
        assert listed_outcome["source_agentos_run"]["latest_event_sha256"]
        assert evaluate_local_kpi_rule(rule["id"], evaluation_input, reviewer="evaluator", db=db) == outcome
        saved_outcome = db.get(LocalKpiOutcomeRecord, outcome["id"])
        assert saved_outcome.evaluated_by == saved_outcome.payload["evaluator"] == "evaluator"
        assert local_kpis._local_kpi_outcome_integrity_valid(saved_outcome)
        from types import SimpleNamespace
        forged_actor = SimpleNamespace(
            tenant_id=saved_outcome.tenant_id, payload=saved_outcome.payload,
            outcome_sha256=saved_outcome.outcome_sha256, evaluated_by="forged-actor",
        )
        assert not local_kpis._local_kpi_outcome_integrity_valid(forged_actor)
        with pytest.raises(HTTPException) as premature_resolution:
            review_local_kpi_outcome(outcome["id"], LocalKpiOutcomeReviewInput(
                decision="accept_as_resolved", rationale="An initial breach cannot be resolved without a repeat measurement."
            ), reviewer="outcome-reviewer", db=db)
        assert premature_resolution.value.status_code == 422

        with pytest.raises(HTTPException) as self_outcome_review:
            review_local_kpi_outcome(outcome["id"], LocalKpiOutcomeReviewInput(
                decision="accept_for_internal_followup", rationale="The outcome evaluator cannot review the same result."
            ), reviewer="evaluator", db=db)
        assert self_outcome_review.value.status_code == 403
        from sqlalchemy import update
        db.execute(update(LocalKpiOutcomeRecord).where(
            LocalKpiOutcomeRecord.id == outcome["id"],
        ).values(evaluated_by=None))
        db.expire(saved_outcome, ["evaluated_by"])
        with pytest.raises(HTTPException) as unknown_historical_evaluator:
            review_local_kpi_outcome(outcome["id"], LocalKpiOutcomeReviewInput(
                decision="accept_for_internal_followup", rationale="Unknown legacy actor identity cannot authorize a new independent review."
            ), reviewer="outcome-reviewer", db=db)
        assert unknown_historical_evaluator.value.status_code == 409
        db.execute(update(LocalKpiOutcomeRecord).where(
            LocalKpiOutcomeRecord.id == outcome["id"],
        ).values(evaluated_by="evaluator"))
        db.expire(saved_outcome, ["evaluated_by"])
        accepted_outcome = review_local_kpi_outcome(outcome["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup", rationale="The linked local measurement and threshold result support internal follow-up."
        ), reviewer="outcome-reviewer", db=db)
        assert accepted_outcome["review_status"] == "accept_for_internal_followup"
        proposal = accepted_outcome["follow_up_proposal"]
        assert proposal["contract_type"] == "AgentLocalKpiFollowupProposal"
        assert proposal["outcome_sha256"] == outcome["outcome_sha256"]
        assert proposal["state"] == "awaiting_independent_review"
        assert proposal["execution_authorized"] is proposal["claims_allowed"] is False
        assert proposal["provider_calls"] == proposal["external_writes"] == 0
        assert review_local_kpi_outcome(outcome["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup", rationale="The linked local measurement and threshold result support internal follow-up."
        ), reviewer="outcome-reviewer", db=db)["follow_up_proposal"]["id"] == proposal["id"]
        with pytest.raises(HTTPException) as self_followup_review:
            review_local_kpi_followup(proposal["id"], LocalKpiOutcomeReviewInput(
                decision="accept_for_internal_followup", rationale="The proposer cannot approve their own follow-up proposal."
            ), reviewer="outcome-reviewer", db=db)
        assert self_followup_review.value.status_code == 403
        reviewed_proposal = review_local_kpi_followup(proposal["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup", rationale="The proposed local measurement loop is bounded and preserves human control."
        ), reviewer="followup-reviewer", db=db)
        assert reviewed_proposal["review"]["decision"] == "accept_for_internal_followup"
        assert reviewed_proposal["review"]["claims_allowed"] is False
        assert review_local_kpi_followup(proposal["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup", rationale="The proposed local measurement loop is bounded and preserves human control."
        ), reviewer="followup-reviewer", db=db) == reviewed_proposal
        with pytest.raises(HTTPException) as conflicting_followup_review:
            review_local_kpi_followup(proposal["id"], LocalKpiOutcomeReviewInput(
                decision="reject", rationale="A reviewed proposal cannot receive another decision."
            ), reviewer="followup-reviewer", db=db)
        assert conflicting_followup_review.value.status_code == 409
        from app.routers import agents
        from sqlalchemy import update

        db.execute(update(LocalKpiOutcomeRecord).where(
            LocalKpiOutcomeRecord.id == outcome["id"],
        ).values(evaluated_by=None))
        db.commit()
        unknown_actor_run = client.post(f"/api/v1/departments/local-kpi-followups/{proposal['id']}/runs")
        assert unknown_actor_run.status_code == 409
        db.execute(update(LocalKpiOutcomeRecord).where(
            LocalKpiOutcomeRecord.id == outcome["id"],
        ).values(evaluated_by="evaluator"))
        db.commit()

        with monkeypatch.context() as scoped:
            scoped.setattr(agents, "atlas_principal_tenant", lambda _actor: "other-tenant")
            hidden_run = client.post(f"/api/v1/departments/local-kpi-followups/{proposal['id']}/runs")
            assert hidden_run.status_code == 404
        started = client.post(f"/api/v1/departments/local-kpi-followups/{proposal['id']}/runs")
        assert started.status_code == 201, started.text
        followup_run_id = started.json()["id"]
        repeated_start = client.post(f"/api/v1/departments/local-kpi-followups/{proposal['id']}/runs")
        assert repeated_start.status_code == 201
        assert repeated_start.json()["id"] == followup_run_id
        dag = client.get(f"/api/v1/departments/runs/{followup_run_id}").json()
        assert dag["blueprint_id"] == "local-kpi-followup"
        assert dag["status"] == "halted"
        assert [node["status"] for node in dag["nodes"]] == ["passed", "passed", "passed", "verifying"]
        work_plan = next(item["contract"] for item in dag["platform_contracts"] if item["contract_type"] == "AgentLocalKpiFollowupWorkPlan")
        assert work_plan["proposal_sha256"] == proposal["sha256"]
        assert work_plan["budget"] == {"sample_count": 5, "max_wall_time_seconds": 2, "provider_calls": 0, "external_writes": 0}
        assert work_plan["measurement_authorized"] is False
        assert dag["agent_job"]["attempts"] >= 1
        saved_proposal_contract = db.get(PlatformContractRecord, proposal["id"]).contract_json
        db.execute(update(PlatformContractRecord).where(
            PlatformContractRecord.id == proposal["id"]
        ).values(contract_json={"contract_type": "tampered"}))
        db.commit()
        stale_gate = client.post(f"/api/v1/departments/runs/{followup_run_id}/gates/review_local_kpi_followup_work_plan/approve", json={
            "rationale": "The gate must reject proposal bytes that changed after the work plan was prepared."
        })
        assert stale_gate.status_code == 409
        db.execute(update(PlatformContractRecord).where(
            PlatformContractRecord.id == proposal["id"]
        ).values(contract_json=saved_proposal_contract))
        db.commit()
        assert client.post(f"/api/v1/departments/runs/{followup_run_id}/gates/review_local_kpi_followup_work_plan/approve", json={
            "rationale": "The source reviewer cannot independently approve the work plan."
        }).status_code == 403
        from app.services.reviewer_auth import authenticated_reviewer
        from app import main
        main.app.dependency_overrides[authenticated_reviewer] = lambda: "local-kpi-gate-approver"
        approved = client.post(f"/api/v1/departments/runs/{followup_run_id}/gates/review_local_kpi_followup_work_plan/approve", json={
            "rationale": "The pinned inputs and bounded measurement plan are appropriate for later operator authorization."
        })
        assert approved.status_code == 200, approved.text
        completed_dag = client.get(f"/api/v1/departments/runs/{followup_run_id}").json()
        assert completed_dag["status"] == "completed"
        plan_review = next(item["contract"] for item in completed_dag["platform_contracts"] if item["contract_type"] == "AgentLocalKpiFollowupPlanReview")
        assert plan_review["decision"] == "accept_work_plan_for_future_measurement"
        assert plan_review["measurement_authorized"] is plan_review["execution_authorized"] is False
        assert any(event.get("event_type") == "agent_local_kpi_followup_work_plan_reviewed" for event in completed_dag["events"])
        with pytest.raises(HTTPException) as same_work_plan_reviewer:
            authorize_and_measure_local_kpi_followup(proposal["id"], LocalKpiMeasurementAuthorizationInput(
                rationale="A plan reviewer cannot independently authorize the follow-up measurement."
            ), reviewer="local-kpi-gate-approver", db=db)
        assert same_work_plan_reviewer.value.status_code == 403
        with monkeypatch.context() as scoped:
            scoped.setattr(local_kpis, "atlas_principal_tenant", lambda _actor: "other-tenant")
            with pytest.raises(HTTPException) as hidden_measurement:
                authorize_and_measure_local_kpi_followup(proposal["id"], LocalKpiMeasurementAuthorizationInput(
                    rationale="A second tenant cannot authorize this private measurement."
                ), reviewer="other-tenant-approver", db=db)
            assert hidden_measurement.value.status_code == 404
        saved_rule_payload = db.get(LocalKpiRuleRecord, rule["id"]).payload
        db.execute(update(LocalKpiRuleRecord).where(LocalKpiRuleRecord.id == rule["id"]).values(payload={"contract_type": "tampered"}))
        db.commit()
        with pytest.raises(HTTPException) as stale_measurement_source:
            authorize_and_measure_local_kpi_followup(proposal["id"], LocalKpiMeasurementAuthorizationInput(
                rationale="A changed source rule must block this measurement authorization."
            ), reviewer="local-kpi-measurement-approver", db=db)
        assert stale_measurement_source.value.status_code == 409
        assert db.get(PlatformContractRecord, f"agentos:local-kpi-followup-measurement-authorization:{followup_run_id}") is None
        db.execute(update(LocalKpiRuleRecord).where(LocalKpiRuleRecord.id == rule["id"]).values(payload=saved_rule_payload))
        db.commit()

        repeat_value = body.target_max_ms / 10

        monkeypatch.setattr(local_kpis, "benchmark_plan_evaluation", deterministic_local_benchmark(repeat_value))
        measured_followup = authorize_and_measure_local_kpi_followup(proposal["id"], LocalKpiMeasurementAuthorizationInput(
            rationale="Authorize only the pinned five-sample local Fabric planner benchmark and nothing external."
        ), reviewer="local-kpi-measurement-approver", db=db)
        assert measured_followup["authorization"]["measurement_authorized"] is True
        assert measured_followup["authorization"]["execution_authorized"] is False
        assert measured_followup["measurement"]["source_benchmark_ref"] == benchmark_id
        assert measured_followup["measurement"]["outcome_ref"] == outcome["id"]
        assert measured_followup["measurement"]["rule_ref"] == rule["id"]
        assert measured_followup["measurement"]["human_kpi_evaluation_required"] is True
        measured_contract_id = measured_followup["measurement"]["benchmark_ref"]
        verified_benchmark, _ = local_kpis._verified_local_benchmark(db, measured_contract_id, "legacy")
        assert verified_benchmark.contract_json["benchmark"]["measured_iterations"] == 5
        repeated_measurement = authorize_and_measure_local_kpi_followup(proposal["id"], LocalKpiMeasurementAuthorizationInput(
            rationale="Authorize only the pinned five-sample local Fabric planner benchmark and nothing external."
        ), reviewer="local-kpi-measurement-approver", db=db)
        assert repeated_measurement == measured_followup
        repeated_evaluation = evaluate_local_kpi_rule(rule["id"], LocalKpiEvaluateInput(
            benchmark_id=measured_contract_id, request_key="followup-repeat-eval"
        ), reviewer="local-kpi-measurement-approver", db=db)
        assert repeated_evaluation["benchmark_ref"] == measured_contract_id
        assert repeated_evaluation["state"] == "on_track"
        reviewed_repeat = review_local_kpi_outcome(repeated_evaluation["id"], LocalKpiOutcomeReviewInput(
            decision="accept_as_resolved", rationale="The deterministic repeat sample is below the reviewed target and closes the KPI breach."
        ), reviewer="followup-reviewer", db=db)
        assert reviewed_repeat["review_status"] == "accept_as_resolved"
        assert reviewed_repeat["follow_up_proposal"] is None
        assert reviewed_repeat["follow_up_resolution"]["resolution"] == "resolved"
        assert reviewed_repeat["follow_up_resolution"]["continuation_proposal_ref"] is None
        assert reviewed_repeat["follow_up_resolution"]["claims_allowed"] is False
        verified_resolution = local_kpis._verified_followup_resolution(db, db.get(LocalKpiOutcomeRecord, repeated_evaluation["id"]), "legacy")
        assert verified_resolution == reviewed_repeat["follow_up_resolution"]
        saved_resolution = db.get(PlatformContractRecord, local_kpis._followup_resolution_id(repeated_evaluation["id"]))
        tampered_resolution = {**saved_resolution.contract_json, "repeat_measurement_sha256": "a" * 64}
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == saved_resolution.id).values(
            contract_json=tampered_resolution, sha256=local_kpis._canonical_digest(tampered_resolution),
        ))
        db.commit()
        with pytest.raises(HTTPException) as stale_resolution_pin:
            local_kpis._verified_followup_resolution(db, db.get(LocalKpiOutcomeRecord, repeated_evaluation["id"]), "legacy")
        assert stale_resolution_pin.value.status_code == 500
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == saved_resolution.id).values(
            contract_json=reviewed_repeat["follow_up_resolution"],
            sha256=local_kpis._canonical_digest(reviewed_repeat["follow_up_resolution"]),
        ))
        db.commit()
        assert db.get(PlatformContractRecord, measured_contract_id) is not None
        main.app.dependency_overrides[authenticated_reviewer] = lambda: "ci-reviewer"
        assert db.get(LocalKpiRuleRecord, rule["id"]) is not None
        assert db.get(LocalKpiRuleReviewRecord, reviewed_rule["review"]["id"]) is not None
        assert db.get(LocalKpiOutcomeRecord, outcome["id"]) is not None
        assert db.scalar(select(LocalKpiOutcomeReviewRecord).where(
            LocalKpiOutcomeReviewRecord.outcome_id == outcome["id"]
        )) is not None
        assert db.get(PlatformContractRecord, benchmark_id) is not None
        assert db.get(AgentPlanReviewDecisionRecord, f"agentos:plan-review-decision:{outcome['run_id']}") is not None
        listed = list_local_kpis(reviewer="outcome-reviewer", db=db)
        assert {row["id"] for row in listed["outcomes"]} == {outcome["id"], repeated_evaluation["id"]}
        listed_repeat = next(row for row in listed["outcomes"] if row["id"] == repeated_evaluation["id"])
        assert listed_repeat["repeat_followup_measurement"] is True
        assert listed_repeat["follow_up_resolution"]["resolution"] == "resolved"
        assert listed_repeat["follow_up_resolution"]["continuation_proposal_ref"] is None
        assert listed_repeat["follow_up_resolution_agentos_run"]["id"] == followup_run_id
        assert listed_repeat["follow_up_resolution_agentos_run"]["latest_event_sha256"]
        assert {row["id"] for row in listed["follow_up_proposals"]} == {proposal["id"]}

        stale_evidence_outcome = evaluate_local_kpi_rule(rule["id"], LocalKpiEvaluateInput(
            benchmark_id=benchmark_id, request_key="old-evidence-cannot-reopen"
        ), reviewer="stale-evidence-evaluator", db=db)
        stale_review = review_local_kpi_outcome(stale_evidence_outcome["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup",
            rationale="This accepted breach intentionally reuses a benchmark collected before the resolution.",
        ), reviewer="stale-evidence-reviewer", db=db)
        assert stale_review["reopening"] is None

        later_benchmark_id = _accepted_benchmark(client)
        later_outcome = evaluate_local_kpi_rule(rule["id"], LocalKpiEvaluateInput(
            benchmark_id=later_benchmark_id, request_key="later-evidence-reopen"
        ), reviewer="later-evaluator", db=db)
        assert later_outcome["state"] == "breach"
        assert later_outcome["created_at"] > repeated_evaluation["created_at"]
        reviewed_later = review_local_kpi_outcome(later_outcome["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup",
            rationale="The later independently evaluated local measurement exceeds the same reviewed threshold.",
        ), reviewer="later-outcome-reviewer", db=db)
        assert reviewed_later["reopening"]["state"] == "reopened_for_internal_followup"
        assert reviewed_later["reopening"]["resolved_outcome_ref"] == repeated_evaluation["id"]
        assert reviewed_later["reopening"]["trigger_outcome_ref"] == later_outcome["id"]
        assert reviewed_later["reopening"]["follow_up_proposal_ref"] == reviewed_later["follow_up_proposal"]["id"]
        assert reviewed_later["reopening"]["claims_allowed"] is False
        replayed_later_review = review_local_kpi_outcome(later_outcome["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup",
            rationale="The later independently evaluated local measurement exceeds the same reviewed threshold.",
        ), reviewer="later-outcome-reviewer", db=db)
        assert replayed_later_review["reopening"] == reviewed_later["reopening"]
        later_proposal = reviewed_later["follow_up_proposal"]
        reviewed_later_proposal = review_local_kpi_followup(later_proposal["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup",
            rationale="The later breach warrants another bounded local follow-up proposal.",
        ), reviewer="later-proposal-reviewer", db=db)
        assert reviewed_later_proposal["review"]["decision"] == "accept_for_internal_followup"
        blocked_replan_run = client.post(f"/api/v1/departments/local-kpi-followups/{later_proposal['id']}/runs")
        assert blocked_replan_run.status_code == 409
        with pytest.raises(HTTPException) as blocked_fabric_plan:
            create_local_kpi_replan_fabric_plan(later_proposal["id"], LocalKpiReplanFabricPlanInput(),
                reviewer="fabric-plan-author", db=db)
        assert blocked_fabric_plan.value.status_code == 409
        replan_decision = review_local_kpi_replan_decision(later_proposal["id"], LocalKpiReplanDecisionInput(
            decision="accept_replan",
            comparison="The newer benchmark exceeds the same threshold after the earlier repeat result had resolved it.",
            rationale="Proceed to an independently bounded AgentOS work plan for this reopened KPI outcome.",
        ), reviewer="independent-replan-reviewer", db=db)
        replan_decision_record = db.get(PlatformContractRecord, replan_decision["id"])
        assert replan_decision["authenticated_reviewer_id"] == "independent-replan-reviewer"
        assert replan_decision_record.authenticated_actor_id == "independent-replan-reviewer"
        assert replan_decision["replan_allowed"] is True
        assert replan_decision["execution_authorized"] is replan_decision["claims_allowed"] is False
        assert review_local_kpi_replan_decision(later_proposal["id"], LocalKpiReplanDecisionInput(
            decision="accept_replan",
            comparison="The newer benchmark exceeds the same threshold after the earlier repeat result had resolved it.",
            rationale="Proceed to an independently bounded AgentOS work plan for this reopened KPI outcome.",
        ), reviewer="independent-replan-reviewer", db=db) == replan_decision
        db.execute(text("UPDATE platform_contract_records SET authenticated_actor_id = NULL WHERE id = :id"),
            {"id": replan_decision_record.id})
        db.commit()
        db.expire(replan_decision_record)
        from app.services.agent_dag import _verified_local_kpi_followup_input
        with pytest.raises(ValueError, match="decision actor is missing"):
            _verified_local_kpi_followup_input(db, {
                "tenant_id": "legacy", "proposal_ref": later_proposal["id"],
                "proposal_sha256": later_proposal["sha256"],
                "proposal_review_ref": f"{later_proposal['id']}:review",
                "proposal_review_sha256": db.get(PlatformContractRecord, f"{later_proposal['id']}:review").sha256,
                "replan_decision_ref": replan_decision_record.id,
                "replan_decision_sha256": replan_decision_record.sha256,
            }, "legacy")
        with pytest.raises(HTTPException) as unknown_replan_actor:
            create_local_kpi_replan_fabric_plan(later_proposal["id"], LocalKpiReplanFabricPlanInput(device_memory_gb=80),
                reviewer="fabric-plan-author", db=db)
        assert unknown_replan_actor.value.status_code == 409
        db.execute(text("UPDATE platform_contract_records SET authenticated_actor_id = :actor WHERE id = :id"),
            {"actor": "independent-replan-reviewer", "id": replan_decision_record.id})
        db.commit()
        db.expire(replan_decision_record)
        plan_input = LocalKpiReplanFabricPlanInput(device_memory_gb=80)
        fabric_plan_result = create_local_kpi_replan_fabric_plan(
            later_proposal["id"], plan_input, reviewer="fabric-plan-author", db=db,
        )
        fabric_plan = fabric_plan_result["plan"]
        assert fabric_plan["contract_type"] == "PlanBundle"
        assert len(fabric_plan["candidates"]) >= 2
        assert fabric_plan["selected_candidate_id"] is None
        assert fabric_plan_result["meaning_review"] is None
        assert fabric_plan["extensions"]["rooflineos"]["local_kpi_replan"]["replan_decision_ref"] == replan_decision["id"]
        assert all(metric["evidence_class"] == "simulated" for candidate in fabric_plan["candidates"] for metric in candidate["metrics"])
        with pytest.raises(HTTPException) as no_meaning_review:
            authorize_and_run_local_kpi_replan_fabric_simulation(later_proposal["id"], LocalKpiReplanFabricSimulationAuthorizationInput(
                selected_candidate_id=fabric_plan["candidates"][0]["candidate_id"],
                rationale="Authorize only one bounded deterministic local Fabric simulation.",
            ), reviewer="independent-simulation-reviewer", db=db)
        assert no_meaning_review.value.status_code == 409
        with pytest.raises(HTTPException) as replan_reviewer_reused:
            review_local_kpi_replan_fabric_plan(later_proposal["id"], LocalKpiReplanFabricPlanReviewInput(
                decision="accept_plan_meaning", rationale="The plan assumptions are clear for local simulation only."
            ), reviewer="independent-replan-reviewer", db=db)
        assert replan_reviewer_reused.value.status_code == 403
        with pytest.raises(HTTPException) as plan_author_reused:
            review_local_kpi_replan_fabric_plan(later_proposal["id"], LocalKpiReplanFabricPlanReviewInput(
                decision="accept_plan_meaning", rationale="The assumptions are clear enough for simulation."
            ), reviewer="fabric-plan-author", db=db)
        assert plan_author_reused.value.status_code == 403
        meaning_review = review_local_kpi_replan_fabric_plan(later_proposal["id"], LocalKpiReplanFabricPlanReviewInput(
            decision="accept_plan_meaning", rationale="The pinned scenario assumptions and limits are clear for local simulation review."
        ), reviewer="independent-fabric-reviewer", db=db)
        meaning_review_record = db.get(PlatformContractRecord, meaning_review["id"])
        assert meaning_review_record.authenticated_actor_id == "independent-fabric-reviewer"
        assert meaning_review["local_simulation_authorized"] is False
        assert meaning_review["claims_allowed"] is False
        assert create_local_kpi_replan_fabric_plan(later_proposal["id"], plan_input,
            reviewer="fabric-plan-author", db=db)["meaning_review"] == meaning_review
        candidate_id = fabric_plan["candidates"][0]["candidate_id"]
        with pytest.raises(HTTPException) as meaning_reviewer_reused:
            authorize_and_run_local_kpi_replan_fabric_simulation(later_proposal["id"], LocalKpiReplanFabricSimulationAuthorizationInput(
                selected_candidate_id=candidate_id, rationale="Only a local simulation is authorized by this separate gate."
            ), reviewer="independent-fabric-reviewer", db=db)
        assert meaning_reviewer_reused.value.status_code == 403
        with pytest.raises(HTTPException) as plan_author_reused_for_simulation:
            authorize_and_run_local_kpi_replan_fabric_simulation(later_proposal["id"], LocalKpiReplanFabricSimulationAuthorizationInput(
                selected_candidate_id=candidate_id, rationale="Only a local simulation is authorized by this separate gate."
            ), reviewer="fabric-plan-author", db=db)
        assert plan_author_reused_for_simulation.value.status_code == 403
        simulation_result = authorize_and_run_local_kpi_replan_fabric_simulation(later_proposal["id"], LocalKpiReplanFabricSimulationAuthorizationInput(
            selected_candidate_id=candidate_id, rationale="Authorize one bounded deterministic local Fabric simulation of the reviewed candidate."
        ), reviewer="independent-simulation-reviewer", db=db)
        simulation_auth = simulation_result["authorization"]
        simulation_auth_record = db.get(PlatformContractRecord, simulation_auth["id"])
        assert simulation_result["authenticated_reviewer_id"] == "independent-simulation-reviewer"
        assert simulation_auth_record.authenticated_actor_id == "independent-simulation-reviewer"
        experiment = simulation_result["experiment"]
        assert simulation_auth["local_simulation_authorized"] is True
        assert simulation_auth["claims_allowed"] is simulation_auth["execution_authorized"] is False
        assert simulation_auth["plan_sha256"] == local_kpis._canonical_digest(fabric_plan)
        assert experiment["contract_type"] == "ExperimentRun"
        assert experiment["environment"]["mode"] == "deterministic_simulation"
        assert experiment["extensions"]["agentos"]["selected_candidate_id"] == candidate_id
        assert all(observation["evidence_class"] == "simulated" for observation in experiment["observations"])
        assert authorize_and_run_local_kpi_replan_fabric_simulation(later_proposal["id"], LocalKpiReplanFabricSimulationAuthorizationInput(
            selected_candidate_id=candidate_id, rationale="Authorize one bounded deterministic local Fabric simulation of the reviewed candidate."
        ), reviewer="independent-simulation-reviewer", db=db) == simulation_result
        measurement_input = LocalKpiReplanFabricMeasurementAuthorizationInput(
            rationale="Measure local planner latency for the reviewed, simulated candidate and keep it unattested."
        )
        with pytest.raises(HTTPException) as reused_simulation_reviewer:
            authorize_and_measure_local_kpi_replan_fabric(later_proposal["id"], measurement_input,
                reviewer="independent-simulation-reviewer", db=db)
        assert reused_simulation_reviewer.value.status_code == 403
        measurement_result = authorize_and_measure_local_kpi_replan_fabric(later_proposal["id"], measurement_input,
            reviewer="independent-measurement-reviewer", db=db)
        measurement_auth_record = db.get(PlatformContractRecord, measurement_result["authorization"]["id"])
        assert measurement_result["authenticated_reviewer_id"] == "independent-measurement-reviewer"
        assert measurement_auth_record.authenticated_actor_id == "independent-measurement-reviewer"
        assert measurement_result["authorization"]["measurement_authorized"] is True
        assert measurement_result["authorization"]["claims_allowed"] is False
        assert measurement_result["benchmark"]["benchmark"]["measured_iterations"] == 5
        assert measurement_result["benchmark"]["benchmark"]["measurement_class"] == "local_measured_unattested"
        assert measurement_result["benchmark"]["benchmark"]["model_kpi_evidence"] == "unknown"
        assert measurement_result["measurement"]["benchmark_ref"] == measurement_result["benchmark"]["id"]
        assert measurement_result["measurement"]["human_kpi_evaluation_required"] is True
        with pytest.raises(HTTPException) as outcome_source_reused:
            review_local_kpi_outcome(
                evaluate_local_kpi_rule(rule["id"], LocalKpiEvaluateInput(
                    benchmark_id=measurement_result["benchmark"]["id"], request_key="replan-measurement-kpi-eval"
                ), reviewer="replan-kpi-evaluator", db=db)["id"],
                LocalKpiOutcomeReviewInput(decision="accept_as_resolved", rationale="The fresh local planner result is below the accepted KPI threshold and closes this loop."),
                reviewer="independent-measurement-reviewer", db=db,
            )
        assert outcome_source_reused.value.status_code == 403
        replan_evaluation = evaluate_local_kpi_rule(rule["id"], LocalKpiEvaluateInput(
            benchmark_id=measurement_result["benchmark"]["id"], request_key="replan-measurement-kpi-eval"
        ), reviewer="replan-kpi-evaluator", db=db)
        assert replan_evaluation["state"] == "on_track"
        reviewed_replan_evaluation = review_local_kpi_outcome(replan_evaluation["id"], LocalKpiOutcomeReviewInput(
            decision="accept_as_resolved", rationale="The fresh local planner result is below the accepted KPI threshold and closes this loop."
        ), reviewer="replan-kpi-meaning-reviewer", db=db)
        assert reviewed_replan_evaluation["review_status"] == "accept_as_resolved"
        assert reviewed_replan_evaluation["follow_up_resolution"]["repeat_measurement_ref"] == measurement_result["measurement"]["id"]
        assert reviewed_replan_evaluation["follow_up_resolution"]["repeat_benchmark_ref"] == measurement_result["benchmark"]["id"]
        assert reviewed_replan_evaluation["follow_up_resolution"]["claims_allowed"] is False
        assert local_kpis._verified_followup_resolution(db, db.get(LocalKpiOutcomeRecord, replan_evaluation["id"]), "legacy") == reviewed_replan_evaluation["follow_up_resolution"]
        summary_record = db.get(PlatformContractRecord, measurement_result["measurement"]["id"])
        saved_summary = summary_record.contract_json
        tampered_summary = {**saved_summary, "source_outcome_sha256": "f" * 64}
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == summary_record.id).values(
            contract_json=tampered_summary, sha256=local_kpis._canonical_digest(tampered_summary),
        ))
        db.commit()
        with pytest.raises(HTTPException) as stale_measurement_summary:
            local_kpis._verified_local_benchmark(db, measurement_result["benchmark"]["id"], "legacy")
        assert stale_measurement_summary.value.status_code == 409
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == summary_record.id).values(
            contract_json=saved_summary, sha256=local_kpis._canonical_digest(saved_summary),
        ))
        db.commit()
        assert local_kpis._verified_local_benchmark(db, measurement_result["benchmark"]["id"], "legacy")[0].sha256 == local_kpis._canonical_digest(measurement_result["benchmark"])
        post_resolution_benchmark = _accepted_benchmark(client)
        post_resolution_outcome = evaluate_local_kpi_rule(rule["id"], LocalKpiEvaluateInput(
            benchmark_id=post_resolution_benchmark, request_key="post-replan-resolution-reopen"
        ), reviewer="post-resolution-evaluator", db=db)
        assert post_resolution_outcome["state"] == "breach"
        reopened_replan_outcome = review_local_kpi_outcome(post_resolution_outcome["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup",
            rationale="The later same-rule local benchmark breaches after the replan measurement was accepted as resolved.",
        ), reviewer="post-resolution-meaning-reviewer", db=db)
        assert reopened_replan_outcome["reopening"]["resolved_outcome_ref"] == replan_evaluation["id"]
        assert reopened_replan_outcome["reopening"]["trigger_outcome_ref"] == post_resolution_outcome["id"]
        assert reopened_replan_outcome["reopening"]["claims_allowed"] is False
        next_proposal = reopened_replan_outcome["follow_up_proposal"]
        reviewed_next_proposal = review_local_kpi_followup(next_proposal["id"], LocalKpiOutcomeReviewInput(
            decision="accept_for_internal_followup",
            rationale="The post-resolution same-rule breach merits another bounded reviewable replan.",
        ), reviewer="post-resolution-proposal-reviewer", db=db)
        next_replan_decision = review_local_kpi_replan_decision(next_proposal["id"], LocalKpiReplanDecisionInput(
            decision="accept_replan",
            comparison="A fresh same-rule breach followed the accepted resolution of the Fabric replan measurement.",
            rationale="Continue through the separately reviewed Fabric plan and authorization gates.",
        ), reviewer="post-resolution-replan-reviewer", db=db)
        assert next_replan_decision["replan_allowed"] is True
        next_fabric_plan = create_local_kpi_replan_fabric_plan(
            next_proposal["id"], LocalKpiReplanFabricPlanInput(device_memory_gb=80),
            reviewer="post-resolution-fabric-author", db=db,
        )["plan"]
        assert next_fabric_plan["selected_candidate_id"] is None
        listed_state = list_local_kpis(reviewer="operations-reader", db=db)
        listed_proposal = next(item for item in listed_state["follow_up_proposals"] if item["id"] == later_proposal["id"])
        assert listed_proposal["replan_benchmark"]["id"] == measurement_result["benchmark"]["id"]
        assert listed_proposal["replan_measurement_authorization"]["reviewer_id"] == "independent-measurement-reviewer"
        reopened_dag_input = _verified_local_kpi_followup_input(db, {
            "tenant_id": "legacy", "proposal_ref": later_proposal["id"],
            "proposal_sha256": later_proposal["sha256"],
            "proposal_review_ref": f"{later_proposal['id']}:review",
            "proposal_review_sha256": db.get(PlatformContractRecord, f"{later_proposal['id']}:review").sha256,
            "replan_decision_ref": replan_decision["id"],
            "replan_decision_sha256": replan_decision_record.sha256,
        }, "legacy")
        assert reopened_dag_input["reopening_ref"] == replan_decision["reopening_ref"]
        assert reopened_dag_input["replan_reviewer"] == "independent-replan-reviewer"
        reopened_run_response = client.post(f"/api/v1/departments/local-kpi-followups/{later_proposal['id']}/runs")
        assert reopened_run_response.status_code == 201, reopened_run_response.text
        reopened_run_id = reopened_run_response.json()["id"]
        deadline = time.monotonic() + 10
        while True:
            reopened_run = client.get(f"/api/v1/departments/runs/{reopened_run_id}").json()
            if any(item["contract_type"] == "AgentLocalKpiFollowupWorkPlan"
                   for item in reopened_run["platform_contracts"]):
                break
            if time.monotonic() >= deadline:
                pytest.fail("Reopened KPI follow-up DAG did not persist its WorkPlan within 10 seconds")
            time.sleep(0.05)
        reopened_event = next(item for item in reopened_run["events"] if item.get("event_type") == "agent_local_kpi_followup")
        assert reopened_event["replan_decision_ref"] == replan_decision["id"]
        reopened_work_plan = next(item["contract"] for item in reopened_run["platform_contracts"]
                                  if item["contract_type"] == "AgentLocalKpiFollowupWorkPlan")
        assert reopened_work_plan["replan_decision_ref"] == replan_decision["id"]
        assert reopened_work_plan["reopening_ref"] == replan_decision["reopening_ref"]
        saved_reopening = db.get(PlatformContractRecord, reviewed_later["reopening"]["id"])
        tampered_reopening = {**saved_reopening.contract_json, "trigger_outcome_sha256": "e" * 64}
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == saved_reopening.id).values(
            contract_json=tampered_reopening, sha256=local_kpis._canonical_digest(tampered_reopening),
        ))
        db.commit()
        with pytest.raises(HTTPException) as stale_reopening:
            list_local_kpis(reviewer="outcome-reviewer", db=db)
        assert stale_reopening.value.status_code == 500
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == saved_reopening.id).values(
            contract_json=reviewed_later["reopening"],
            sha256=local_kpis._canonical_digest(reviewed_later["reopening"]),
        ))
        db.commit()
        listed_after_reopen = list_local_kpis(reviewer="outcome-reviewer", db=db)
        listed_resolved = next(row for row in listed_after_reopen["outcomes"] if row["id"] == repeated_evaluation["id"])
        assert listed_resolved["reopened_by"]["trigger_outcome_ref"] == later_outcome["id"]
        listed_replan_resolved = next(row for row in listed_after_reopen["outcomes"] if row["id"] == replan_evaluation["id"])
        assert listed_replan_resolved["follow_up_resolution"]["resolution"] == "resolved"
        assert listed_replan_resolved["repeat_measurement_contract_type"] == "AgentLocalKpiReplanFabricMeasurement"
        assert listed_replan_resolved["repeat_measurement_plan_ref"] == fabric_plan["id"]
        assert listed_replan_resolved["reopened_by"]["trigger_outcome_ref"] == post_resolution_outcome["id"]
        listed_replan = next(row for row in listed_after_reopen["follow_up_proposals"] if row["id"] == later_proposal["id"])
        assert listed_replan["replan_decision"]["decision"] == "accept_replan"
        assert listed_replan["replan_decision_authenticated_reviewer_id"] == "independent-replan-reviewer"
        assert listed_replan["replan_fabric_plan"]["id"] == fabric_plan["id"]
        assert listed_replan["replan_fabric_plan_review"]["decision"] == "accept_plan_meaning"
        assert listed_replan["replan_fabric_plan_review_authenticated_reviewer_id"] == "independent-fabric-reviewer"
        assert listed_replan["replan_simulation_authorization"]["id"] == simulation_auth["id"]
        assert listed_replan["replan_simulation_authorization_authenticated_reviewer_id"] == "independent-simulation-reviewer"
        assert listed_replan["replan_measurement_authorization_authenticated_reviewer_id"] == "independent-measurement-reviewer"
        assert listed_replan["replan_experiment"]["id"] == experiment["id"]
        listed_next_proposal = next(row for row in listed_after_reopen["follow_up_proposals"] if row["id"] == next_proposal["id"])
        assert listed_next_proposal["reopening"]["resolved_outcome_ref"] == replan_evaluation["id"]
        assert listed_next_proposal["replan_decision"]["decision"] == "accept_replan"
        assert listed_next_proposal["replan_fabric_plan"]["id"] == next_fabric_plan["id"]
        saved_experiment = db.get(PlatformContractRecord, experiment["id"])
        tampered_experiment = {**saved_experiment.contract_json, "observations": [dict(value) for value in saved_experiment.contract_json["observations"]]}
        tampered_experiment["observations"][0]["value"] += 1.0
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == saved_experiment.id).values(
            contract_json=tampered_experiment, sha256=local_kpis._canonical_digest(tampered_experiment),
        ))
        db.commit()
        with pytest.raises(HTTPException) as modified_simulation:
            list_local_kpis(reviewer="outcome-reviewer", db=db)
        assert modified_simulation.value.status_code == 500
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == saved_experiment.id).values(
            contract_json=experiment, sha256=local_kpis._canonical_digest(experiment),
        ))
        db.commit()
        saved_fabric_review = db.get(PlatformContractRecord, local_kpis._replan_fabric_review_id(fabric_plan["id"]))
        tampered_fabric_review = {**saved_fabric_review.contract_json, "reviewer_id": "independent-replan-reviewer"}
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == saved_fabric_review.id).values(
            contract_json=tampered_fabric_review, sha256=local_kpis._canonical_digest(tampered_fabric_review),
        ))
        db.commit()
        with pytest.raises(HTTPException) as reused_plan_reviewer:
            list_local_kpis(reviewer="outcome-reviewer", db=db)
        assert reused_plan_reviewer.value.status_code == 500
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == saved_fabric_review.id).values(
            contract_json=meaning_review, sha256=local_kpis._canonical_digest(meaning_review),
        ))
        db.commit()
        assert len(listed_after_reopen["follow_up_proposals"]) == 4

        monkeypatch.setattr(local_kpis, "atlas_principal_tenant", lambda _actor: "other-tenant")
        hidden = list_local_kpis(reviewer="other-tenant-reader", db=db)
        assert hidden["rules"] == hidden["outcomes"] == hidden["benchmarks"] == hidden["follow_up_proposals"] == []
        with pytest.raises(HTTPException) as hidden_rule:
            review_local_kpi_rule(rule["id"], LocalKpiRuleReviewInput(
                decision="reject", rationale="A second tenant cannot see or change this private rule."
            ), reviewer="other-tenant-reviewer", db=db)
        assert hidden_rule.value.status_code == 404
        with pytest.raises(HTTPException) as hidden_followup:
            review_local_kpi_followup(proposal["id"], LocalKpiOutcomeReviewInput(
                decision="reject", rationale="A second tenant cannot see or review this private proposal."
            ), reviewer="other-tenant-reviewer", db=db)
        assert hidden_followup.value.status_code == 404
        with pytest.raises(HTTPException) as hidden_fabric_plan:
            create_local_kpi_replan_fabric_plan(later_proposal["id"], plan_input,
                reviewer="other-tenant-reviewer", db=db)
        assert hidden_fabric_plan.value.status_code == 404
        with pytest.raises(HTTPException) as hidden_simulation:
            authorize_and_run_local_kpi_replan_fabric_simulation(later_proposal["id"], LocalKpiReplanFabricSimulationAuthorizationInput(
                selected_candidate_id=candidate_id, rationale="A different tenant cannot authorize this Fabric simulation."
            ), reviewer="other-tenant-reviewer", db=db)
        assert hidden_simulation.value.status_code == 404
