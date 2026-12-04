from __future__ import annotations

import copy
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
        "EvidenceBundle", "MissionSpec", "PlanBundle", "ExperimentRun", "DecisionReceipt", "ExecutionPlan", "AgentProviderBudget"
    }
    for document in documents:
        VALIDATOR.validate(document)


def test_unreviewed_claim_cannot_be_promoted_by_contract_payload() -> None:
    evidence = json.loads((CONTRACTS / "examples" / "evidence-bundle.json").read_text())
    evidence["claims"][0]["claims_allowed"] = True
    with pytest.raises(ValidationError):
        VALIDATOR.validate(evidence)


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
