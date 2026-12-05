from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.db.models import PlatformContractRecord
from app.routers.agents import AgentPlanReviewDecisionRecord, decide_plan_review
from app.routers.local_kpis import (
    LocalKpiEvaluateInput,
    LocalKpiOutcomeRecord,
    LocalKpiOutcomeReviewInput,
    LocalKpiOutcomeReviewRecord,
    LocalKpiRuleInput,
    LocalKpiRuleRecord,
    LocalKpiRuleReviewInput,
    LocalKpiRuleReviewRecord,
    create_local_kpi_rule,
    evaluate_local_kpi_rule,
    list_local_kpis,
    review_local_kpi_outcome,
    review_local_kpi_followup,
    review_local_kpi_rule,
)
from app.routers.outcomes import RevisedFabricPlanInput
from app.services.outcome_replan_planner import build_revised_fabric_plan


def _accepted_benchmark(client) -> str:
    source_decision = SimpleNamespace(id="decision-run-local-kpi")
    opening = SimpleNamespace(sample_id="sample-local-kpi", payload={
        "additional_evidence_required": "Compare the pinned source with the unresolved requirement."
    })
    pin = {
        "id": "atlas:outcome-evidence:local-kpi", "producer": {
            "system": "signal_desk", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": "fixture",
        }, "source_reference": "https://example.test/evidence", "source_revision": "fixture-r1",
        "locator": "section 1", "excerpt_sha256": "a" * 64, "created_at": "2026-12-05T00:00:00Z",
    }
    review = {"id": "atlas:outcome-evidence-review:local-kpi", "reviewer_id": "evidence-reviewer"}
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


def test_reviewed_local_kpi_rule_creates_private_durable_outcome(client, monkeypatch):
    from app.routers import local_kpis

    benchmark_id = _accepted_benchmark(client)
    body = LocalKpiRuleInput(
        name="Local planner timing test",
        target_max_ms=0.00000001,
        breach_above_ms=0.00000002,
        rationale="Exercise a breach outcome without treating it as model or hardware evidence.",
    )
    with client.sessions() as db:
        rule = create_local_kpi_rule(body, reviewer="rule-author", db=db)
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
        assert outcome["contract_type"] == "LocalKpiEvaluation"
        assert outcome["state"] == "breach"
        assert outcome["follow_up_state"] == "awaiting_human_followup"
        assert outcome["evidence_class"] == "local_measured_unattested"
        assert outcome["hardware_evidence"] == outcome["model_kpi_evidence"] == "unknown"
        assert outcome["claims_allowed"] is False
        assert outcome["execution_authorized"] is outcome["deployment_authorized"] is False
        assert evaluate_local_kpi_rule(rule["id"], evaluation_input, reviewer="evaluator", db=db) == outcome

        with pytest.raises(HTTPException) as self_outcome_review:
            review_local_kpi_outcome(outcome["id"], LocalKpiOutcomeReviewInput(
                decision="accept_for_internal_followup", rationale="The outcome evaluator cannot review the same result."
            ), reviewer="evaluator", db=db)
        assert self_outcome_review.value.status_code == 403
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
        assert db.get(LocalKpiRuleRecord, rule["id"]) is not None
        assert db.get(LocalKpiRuleReviewRecord, reviewed_rule["review"]["id"]) is not None
        assert db.get(LocalKpiOutcomeRecord, outcome["id"]) is not None
        assert db.scalar(select(LocalKpiOutcomeReviewRecord).where(
            LocalKpiOutcomeReviewRecord.outcome_id == outcome["id"]
        )) is not None
        assert db.get(PlatformContractRecord, benchmark_id) is not None
        assert db.get(AgentPlanReviewDecisionRecord, f"agentos:plan-review-decision:{outcome['run_id']}") is not None
        listed = list_local_kpis(reviewer="outcome-reviewer", db=db)
        assert [row["id"] for row in listed["outcomes"]] == [outcome["id"]]
        assert listed["follow_up_proposals"][0]["id"] == proposal["id"]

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
