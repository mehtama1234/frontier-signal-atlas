from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError


ROOT = Path(__file__).resolve().parents[3]
CONTRACTS = ROOT / "contracts" / "platform" / "v1"
SCHEMA = json.loads((CONTRACTS / "schema.json").read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())


def test_platform_contract_schema_is_valid_and_fixtures_cover_all_types() -> None:
    Draft202012Validator.check_schema(SCHEMA)
    fixtures = sorted((CONTRACTS / "examples").glob("*.json"))
    documents = [json.loads(path.read_text(encoding="utf-8")) for path in fixtures]
    assert {document["contract_type"] for document in documents} == {
        "EvidenceBundle", "MissionSpec", "PlanBundle", "ExperimentRun", "DecisionReceipt", "ExecutionPlan", "FabricAgentBudget", "AgentProviderBudget", "AgentReplanProposal", "OutcomeEvidencePin", "OutcomeEvidenceReview", "AgentPlanReviewDecision", "LocalBenchmarkRun", "LocalKpiRule", "LocalKpiEvaluation", "AgentLocalKpiFollowupProposal", "AgentLocalKpiFollowupReview", "AgentLocalKpiFollowupWorkPlan", "AgentLocalKpiFollowupPlanReview", "AgentLocalKpiFollowupMeasurementAuthorization", "AgentLocalKpiFollowupMeasurement", "AgentLocalKpiFollowupResolution", "AgentLocalKpiOutcomeReopening", "AgentLocalKpiOutcomeReplanDecision", "AgentLocalKpiReplanFabricPlanReview", "AgentLocalKpiReplanFabricSimulationAuthorization", "AgentLocalKpiReplanFabricMeasurementAuthorization", "AgentLocalKpiReplanFabricMeasurement"
    }
    for document in documents:
        VALIDATOR.validate(document)


def test_outcome_evidence_review_example_pins_requirement_comparison() -> None:
    review = json.loads((CONTRACTS / "examples" / "outcome-evidence-review.json").read_text())
    assert review["contract_version"] == "1.5.0"
    assert review["requirement_sha256"] == hashlib.sha256(review["requirement_text"].encode()).hexdigest()
    assert review["requirement_assessment"]


def test_fabric_agent_budget_pins_explicit_policy_without_promoting_estimates() -> None:
    budget = json.loads((CONTRACTS / "examples" / "fabric-agent-budget.json").read_text())
    request = json.dumps(budget["plan_request"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    assert hashlib.sha256(request.encode("utf-8")).hexdigest() == budget["plan_request_sha256"]
    assert budget["derived_from_simulation"] is False
    assert budget["provider_calls"]["classification"] == "hard_ceiling"
    assert budget["provider_calls"]["provenance"] == "operator_supplied_policy"
    assert set(budget["unbounded_resources"]) == {"provider_tokens", "total_run_wall_time", "spend"}
    legacy_version = copy.deepcopy(budget)
    legacy_version["contract_version"] = "1.0.0"
    with pytest.raises(ValidationError):
        VALIDATOR.validate(legacy_version)

    agent_budget = json.loads((CONTRACTS / "examples" / "agent-provider-budget.json").read_text())
    agent_budget["provider_calls"]["provenance"] = "fabric_operator_policy"
    with pytest.raises(ValidationError):
        VALIDATOR.validate(agent_budget)
    agent_budget["contract_version"] = "1.1.0"
    VALIDATOR.validate(agent_budget)


def test_local_kpi_interpretation_contract_versions_remain_explicit() -> None:
    rule = json.loads((CONTRACTS / "examples" / "local-kpi-rule.json").read_text())
    evaluation = json.loads((CONTRACTS / "examples" / "local-kpi-evaluation.json").read_text())
    VALIDATOR.validate(rule)
    VALIDATOR.validate(evaluation)
    rule.pop("interpretation_policy_sha256")
    rule.pop("interpretation_policy")
    rule["contract_version"] = "1.7.0"
    evaluation.pop("interpretation_policy_version")
    evaluation.pop("interpretation_policy_sha256")
    evaluation["contract_version"] = "1.7.0"
    VALIDATOR.validate(rule)
    VALIDATOR.validate(evaluation)

    current_rule = json.loads((CONTRACTS / "examples" / "local-kpi-rule.json").read_text())
    current_rule.pop("interpretation_policy_sha256")
    with pytest.raises(ValidationError):
        VALIDATOR.validate(current_rule)
    current_evaluation = json.loads((CONTRACTS / "examples" / "local-kpi-evaluation.json").read_text())
    current_evaluation.pop("interpretation_policy_sha256")
    with pytest.raises(ValidationError):
        VALIDATOR.validate(current_evaluation)


def test_local_kpi_replan_fabric_plan_review_never_authorizes_simulation_or_claims() -> None:
    review = json.loads((CONTRACTS / "examples" / "agent-local-kpi-replan-fabric-plan-review.json").read_text())
    VALIDATOR.validate(review)
    for field in ("local_simulation_authorized", "execution_authorized", "deployment_authorized", "claims_allowed"):
        invalid = copy.deepcopy(review)
        invalid[field] = True
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)


def test_local_kpi_replan_simulation_authorization_is_explicit_and_bounded() -> None:
    authorization = json.loads((CONTRACTS / "examples" / "agent-local-kpi-replan-fabric-simulation-authorization.json").read_text())
    VALIDATOR.validate(authorization)
    for field in ("execution_authorized", "deployment_authorized", "claims_allowed"):
        invalid = copy.deepcopy(authorization)
        invalid[field] = True
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)


def test_replan_measurement_contract_cannot_authorize_execution_or_claims() -> None:
    authorization = json.loads((CONTRACTS / "examples" / "agent-local-kpi-replan-fabric-measurement-authorization.json").read_text())
    measurement = json.loads((CONTRACTS / "examples" / "agent-local-kpi-replan-fabric-measurement.json").read_text())
    VALIDATOR.validate(authorization)
    VALIDATOR.validate(measurement)
    for contract in (authorization, measurement):
        for field in ("execution_authorized", "deployment_authorized", "claims_allowed"):
            invalid = copy.deepcopy(contract)
            invalid[field] = True
            with pytest.raises(ValidationError):
                VALIDATOR.validate(invalid)

def test_unreviewed_claim_cannot_be_promoted_by_contract_payload() -> None:
    evidence = json.loads((CONTRACTS / "examples" / "evidence-bundle.json").read_text())
    evidence["claims"][0]["claims_allowed"] = True
    with pytest.raises(ValidationError):
        VALIDATOR.validate(evidence)


def test_plan_review_decision_is_bound_to_local_simulation_only() -> None:
    decision = json.loads((CONTRACTS / "examples" / "agent-plan-review-decision.json").read_text())
    VALIDATOR.validate(decision)
    invalid = copy.deepcopy(decision)
    invalid["local_simulation_authorized"] = False
    with pytest.raises(ValidationError):
        VALIDATOR.validate(invalid)
    invalid = copy.deepcopy(decision)
    invalid["execution_authorized"] = True
    with pytest.raises(ValidationError):
        VALIDATOR.validate(invalid)
    invalid = copy.deepcopy(decision)
    invalid["claims_allowed"] = True
    with pytest.raises(ValidationError):
        VALIDATOR.validate(invalid)
    rejected = copy.deepcopy(decision)
    rejected.update({
        "decision": "reject", "selected_candidate_id": None,
        "local_simulation_authorized": False,
    })
    VALIDATOR.validate(rejected)


def test_local_benchmark_is_bounded_and_cannot_be_misreported_as_model_or_hardware_evidence() -> None:
    benchmark = json.loads((CONTRACTS / "examples" / "local-benchmark-run.json").read_text())
    VALIDATOR.validate(benchmark)
    for mutate in (
        lambda value: value.update(claims_allowed=True),
        lambda value: value.update(execution_authorized=True),
        lambda value: value.update(deployment_authorized=True),
        lambda value: value["benchmark"].update(hardware_evidence="measured"),
        lambda value: value["benchmark"].update(model_kpi_evidence="measured"),
        lambda value: value["benchmark"].update(samples_ms=[1.0] * 6),
        lambda value: value["benchmark"].update(total_wall_time_seconds=2.1),
    ):
        invalid = copy.deepcopy(benchmark)
        mutate(invalid)
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)


def test_local_kpi_rule_and_evaluation_stay_private_and_non_promoting() -> None:
    rule = json.loads((CONTRACTS / "examples" / "local-kpi-rule.json").read_text())
    outcome = json.loads((CONTRACTS / "examples" / "local-kpi-evaluation.json").read_text())
    VALIDATOR.validate(rule)
    VALIDATOR.validate(outcome)
    for field, value in (("claims_allowed", True), ("metric", "tokens_per_sec"), ("scope", "model_inference")):
        invalid = copy.deepcopy(rule)
        invalid[field] = value
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)
    for field, value in (("claims_allowed", True), ("hardware_evidence", "verified"), ("model_kpi_evidence", "measured"), ("execution_authorized", True), ("follow_up_state", "auto_replan")):
        invalid = copy.deepcopy(outcome)
        invalid[field] = value
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)


def test_local_kpi_followup_proposal_is_pinned_bounded_and_requires_human_review() -> None:
    proposal = json.loads((CONTRACTS / "examples" / "agent-local-kpi-followup-proposal.json").read_text())
    review = json.loads((CONTRACTS / "examples" / "agent-local-kpi-followup-review.json").read_text())
    VALIDATOR.validate(proposal)
    VALIDATOR.validate(review)
    for field, unsafe in (
        ("execution_authorized", True), ("deployment_authorized", True),
        ("claims_allowed", True), ("provider_calls", 1), ("external_writes", 1),
    ):
        invalid = copy.deepcopy(proposal)
        invalid[field] = unsafe
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)
    invalid_review = copy.deepcopy(review)
    invalid_review["execution_authorized"] = True
    with pytest.raises(ValidationError):
        VALIDATOR.validate(invalid_review)
    invalid_review = copy.deepcopy(review)
    invalid_review["proposal_sha256"] = "not-a-digest"
    with pytest.raises(ValidationError):
        VALIDATOR.validate(invalid_review)


def test_agentos_kpi_work_plan_and_gate_review_remain_bounded_and_non_authorizing() -> None:
    work_plan = json.loads((CONTRACTS / "examples" / "agent-local-kpi-followup-work-plan.json").read_text())
    plan_review = json.loads((CONTRACTS / "examples" / "agent-local-kpi-followup-plan-review.json").read_text())
    VALIDATOR.validate(work_plan)
    VALIDATOR.validate(plan_review)
    for change in (
        {"measurement_authorized": True},
        {"execution_authorized": True},
        {"claims_allowed": True},
        {"budget": {"sample_count": 6, "max_wall_time_seconds": 2, "provider_calls": 0, "external_writes": 0}},
        {"budget": {"sample_count": 5, "max_wall_time_seconds": 3, "provider_calls": 0, "external_writes": 0}},
    ):
        invalid = copy.deepcopy(work_plan)
        invalid.update(change)
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)
    invalid_review = copy.deepcopy(plan_review)
    invalid_review["measurement_authorized"] = True
    with pytest.raises(ValidationError):
        VALIDATOR.validate(invalid_review)


def test_agentos_kpi_repeat_measurement_requires_its_own_limited_authorization() -> None:
    authorization = json.loads((CONTRACTS / "examples" / "agent-local-kpi-followup-measurement-authorization.json").read_text())
    measurement = json.loads((CONTRACTS / "examples" / "agent-local-kpi-followup-measurement.json").read_text())
    VALIDATOR.validate(authorization)
    VALIDATOR.validate(measurement)
    for change in (
        {"measurement_authorized": False},
        {"execution_authorized": True},
        {"claims_allowed": True},
        {"provider_calls": 1},
    ):
        invalid = copy.deepcopy(authorization)
        invalid.update(change)
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)
    for change in (
        {"human_kpi_evaluation_required": False},
        {"execution_authorized": True},
        {"claims_allowed": True},
        {"provider_calls": 1},
    ):
        invalid = copy.deepcopy(measurement)
        invalid.update(change)
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)


def test_measured_metric_requires_pinned_evidence_and_unknown_metric_is_explicit() -> None:
    plan = json.loads((CONTRACTS / "examples" / "plan-bundle.json").read_text())
    metric = plan["candidates"][0]["metrics"][0]
    measured_without_pin = copy.deepcopy(plan)
    measured_without_pin["candidates"][0]["metrics"][0] = {
        **metric,
        "availability": "available",
        "value": 12.5,
        "evidence_class": "measured",
        "evidence_refs": [],
        "unavailable_reason": None,
    }
    with pytest.raises(ValidationError):
        VALIDATOR.validate(measured_without_pin)

    unknown = copy.deepcopy(metric)
    unknown["value"] = None
    unknown["evidence_class"] = "unavailable"
    unknown["unavailable_reason"] = "No target workload was run."
    assert not list(VALIDATOR.iter_errors({**plan, "candidates": [{**plan["candidates"][0], "metrics": [unknown]}]}))

    malformed_unknown = copy.deepcopy(unknown)
    del malformed_unknown["evidence_class"]
    with pytest.raises(ValidationError):
        VALIDATOR.validate({**plan, "candidates": [{**plan["candidates"][0], "metrics": [malformed_unknown]}]})

    missing_value = copy.deepcopy(unknown)
    del missing_value["value"]
    with pytest.raises(ValidationError):
        VALIDATOR.validate({**plan, "candidates": [{**plan["candidates"][0], "metrics": [missing_value]}]})


def test_proceed_receipt_requires_human_approval_and_cannot_publish_claim() -> None:
    receipt = json.loads((CONTRACTS / "examples" / "decision-receipt.json").read_text())
    receipt["decision"] = "proceed"
    receipt["gate_status"] = "passed"
    with pytest.raises(ValidationError):
        VALIDATOR.validate(receipt)
    receipt["approvals"] = [{
        "approver": "human-reviewer",
        "scope": "staged test operation",
        "approved_at": "2026-12-03T01:00:00Z",
        "reference": "review:fixture:one",
    }]
    receipt["claims_allowed"] = True
    with pytest.raises(ValidationError):
        VALIDATOR.validate(receipt)


def test_replan_proposal_is_pinned_bounded_and_never_promotes_claims() -> None:
    proposal = json.loads((CONTRACTS / "examples" / "agent-replan-proposal.json").read_text())
    VALIDATOR.validate(proposal)
    for key, unsafe in (
        ("claims_allowed", True),
        ("execution_authorized", True),
        ("human_review_required", False),
        ("provider_calls", 1),
        ("external_writes", 1),
    ):
        invalid = copy.deepcopy(proposal)
        invalid[key] = unsafe
        with pytest.raises(ValidationError):
            VALIDATOR.validate(invalid)
    invalid = copy.deepcopy(proposal)
    invalid["origin_observation"]["sha256"] = "not-a-digest"
    with pytest.raises(ValidationError):
        VALIDATOR.validate(invalid)


def test_execution_plan_keeps_estimates_distinct_from_hard_ceilings() -> None:
    plan = json.loads((CONTRACTS / "examples" / "execution-plan.json").read_text())
    planning_estimate = {
        "resource": "throughput",
        "unit": "tokens_per_second",
        "value": 12.5,
        "scope": "per_run",
        "classification": "planning_estimate",
        "provenance": "fabric_estimate",
        "enforcement_point": "adapter",
    }
    plan["scope"] = "sandbox_experiment"
    plan["provider_policy"] = "approved_provider"
    plan["approval_required"] = True
    plan["execution_authorized"] = False
    plan["budgets"].append(planning_estimate)
    VALIDATOR.validate(plan)

    planning_estimate["classification"] = "hard_ceiling"
    with pytest.raises(ValidationError):
        VALIDATOR.validate(plan)

    plan = json.loads((CONTRACTS / "examples" / "execution-plan.json").read_text())
    plan["budgets"][0]["unit"] = "tokens"
    with pytest.raises(ValidationError):
        VALIDATOR.validate(plan)

    plan = json.loads((CONTRACTS / "examples" / "execution-plan.json").read_text())
    plan["budgets"][0].update({
        "classification": "planning_estimate",
        "provenance": "fabric_estimate",
        "unit": "bytes",
    })
    with pytest.raises(ValidationError):
        VALIDATOR.validate(plan)

    plan = json.loads((CONTRACTS / "examples" / "execution-plan.json").read_text())
    plan["budgets"][0].update({
        "resource": "provider_calls",
        "unit": "calls",
        "classification": "planning_estimate",
        "provenance": "fabric_estimate",
    })
    with pytest.raises(ValidationError):
        VALIDATOR.validate(plan)
