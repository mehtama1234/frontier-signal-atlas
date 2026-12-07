import copy
import hashlib
import json
from pathlib import Path
import time
import pytest


def _roofline_plan_input():
    root = Path(__file__).resolve().parents[3]
    contracts = root / "contracts/platform/v1"
    mission = json.loads((contracts / "examples/mission-spec.json").read_text())
    evidence = json.loads((contracts / "examples/evidence-bundle.json").read_text())
    mission["workload"] = {
        "family": "serving",
        "profile": {"profile_version": "rooflineos.serving.v1", "modality": "llm", "hardware_id": "h100_sxm_80gb", "model_params_b": 70, "num_devices": 8},
        "task_evaluation_ref": "eval-suite:agent-task-v1",
    }
    mission["constraints"] = [
        {"name": "ttft_ms", "operator": "lte", "value": 500, "unit": "ms"},
        {"name": "tpot_ms", "operator": "lte", "value": 35, "unit": "ms"},
    ]

    def digest(value):
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    plan = json.loads((contracts / "examples/plan-bundle.json").read_text())
    plan["mission_sha256"] = digest(mission)
    plan["candidates"] = [
        {
            "candidate_id": f"candidate-{hid}",
            "components": [{"kind": "simulated_serving_plan", "hardware_id": hid, "simulated_feasible": True}],
            "assumptions": ["Synthetic workflow test; no hardware was run."],
            "metrics": [{"metric": "hourly_fleet_cost", "unit": "USD/hour", "availability": "available", "value": 10.0, "evidence_class": "simulated", "unavailable_reason": None}],
            "verification_plan": ["Run the declared task evaluation on an explicitly supported target."],
            "deployment_ref": None,
        }
        for hid in ("h100_sxm_80gb", "b200_192gb")
    ]
    plan["extensions"] = {"rooflineos": {
        "telemetry_mode": "simulated_physics_kernel", "claims_allowed": False,
        "evidence_bundle_sha256": {evidence["id"]: digest(evidence)},
    }}
    return {"mission_spec": mission, "evidence_bundles": [evidence], "plan_bundle": plan}


def test_retry_and_stream(client):
    path = "/api/v1/departments/runs"
    rid = client.post(
        path,
        json={
            "blueprint_id": "code-pr-verifier-dept",
            "inject_failure_on_node": "pytest",
        },
    ).json()["id"]
    run = client.get(path + "/" + rid).json()
    assert run["status"] == "completed" and run["tokens_saved_by_routing"] > 0, json.dumps(run["events"][-8:])
    assert run["nodes"][2]["retries"] == 1
    stream = client.get(path + "/" + rid + "/stream").text
    assert stream.index('"status": "retrying"') < stream.index("Started security_lint")
    assert client.post(path + "/" + rid + "/gates/pytest/approve").status_code == 409


def test_run_detail_exposes_cancel_affordance_only_for_authenticated_capability(client, monkeypatch):
    from app.routers import agents

    run_id = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml",
    }).json()["id"]
    monkeypatch.setattr(agents, "atlas_principal_capabilities", lambda reviewer: {"agent.read"})
    assert client.get(f"/api/v1/departments/runs/{run_id}").json()["can_cancel"] is False

    monkeypatch.setattr(agents, "atlas_principal_capabilities", lambda reviewer: {"agent.read", "agent.cancel"})
    assert client.get(f"/api/v1/departments/runs/{run_id}").json()["can_cancel"] is True


def test_human_gate(client, monkeypatch):
    from app.services import agent_dag

    monkeypatch.setattr(agent_dag, "execute", lambda _path: {
        "metrics": {"synthetic_gate_fixture": 1},
    })
    path = "/api/v1/departments/runs"
    rid = client.post(path, json={"blueprint_id": "research-paper-to-mml"}).json()["id"]
    url = path + "/" + rid
    state = client.get(url).json()
    assert state["status"] == "halted" and state["nodes"][-1]["status"] == "pending"
    paused_active_time = state["agent_job"]["active_wall_time_seconds"]
    assert state["agent_job"]["active_started_at"] is None
    approval = client.post(url + "/gates/meaning_review/approve")
    assert approval.status_code == 200, approval.text
    resumed = client.get(url).json()
    assert resumed["status"] == "completed"
    assert resumed["agent_job"]["active_wall_time_seconds"] >= paused_active_time


def test_failed_verifier_exhausts_local_retries(client, monkeypatch):
    from app.services import agent_dag as agents

    original = agents.produce

    def fail(db, role, prior):
        if role == "implement":
            raise ValueError("Invalid artifact")
        return original(db, role, prior)

    monkeypatch.setattr(agents, "produce", fail)
    url = "/api/v1/departments/runs"
    rid = client.post(url, json={"blueprint_id": "code-pr-verifier-dept"}).json()["id"]
    state = client.get(url + "/" + rid).json()
    assert state["status"] == "halted"
    assert [n["status"] for n in state["nodes"]] == [
        "passed",
        "escalated",
        "pending",
        "pending",
    ]
    assert state["nodes"][1]["retries"] == 1


def test_roofline_plan_review_runs_independent_bounded_verifiers(client, monkeypatch):
    pinned_build_revision = "b" * 40
    monkeypatch.setenv("ATLASOS_BUILD_REVISION", pinned_build_revision)
    payload = _roofline_plan_input()
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": payload,
    })
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "completed"
    assert run["total_tokens_used"] == run["tokens_saved_by_routing"] == 0
    assert [node["gate_type"] for node in run["nodes"]] == [
        "json_schema", "content_hashes", "resource_bounds", "safety_policy", "json_schema"
    ]
    summary = run["nodes"][-1]["output_json"]
    assert summary["plan_review_state"] == "verifiers_passed_pending_human_decision"
    assert summary["claims_allowed"] is False
    assert summary["execution_authorized"] is False
    budget = run["events"][0]["budget"]
    assert budget["max_verifier_steps"] == 5
    assert budget["provider_calls"] == budget["external_writes"] == 0
    contract_records = {c["contract_type"]: c for c in run["platform_contracts"]}
    assert set(contract_records) == {"ExecutionPlan", "ExperimentRun", "DecisionReceipt"}
    execution_plan = contract_records["ExecutionPlan"]["contract"]
    producer_revisions = {record["contract"]["producer"]["revision"] for record in contract_records.values()}
    assert len(producer_revisions) == 1
    producer_revision = producer_revisions.pop()
    assert producer_revision == pinned_build_revision
    assert execution_plan["mission_ref"] == contract_records["ExperimentRun"]["contract"]["mission_ref"]
    assert execution_plan["plan_ref"] == contract_records["ExperimentRun"]["contract"]["plan_ref"]
    assert execution_plan["scope"] == "contract_verification_only"
    assert execution_plan["provider_policy"] == "no_provider"
    assert execution_plan["approval_required"] is True
    assert execution_plan["execution_authorized"] is False
    budgets = {item["resource"]: item for item in execution_plan["budgets"]}
    assert budgets["verifier_steps"]["value"] == 5
    wall_budgets = [item for item in execution_plan["budgets"] if item["resource"] == "wall_time"]
    assert next(item for item in wall_budgets if item["scope"] == "per_advance")["value"] == 10
    assert next(item for item in wall_budgets if item["scope"] == "cumulative_active_per_run")["value"] == 120
    assert budgets["provider_calls"]["value"] == budgets["external_writes"]["value"] == 0
    assert all(item["classification"] == "hard_ceiling" and item["provenance"] == "workflow_policy" for item in budgets.values())
    assert all(len(c["sha256"]) == 64 for c in contract_records.values())
    assert all(c["sha256"] == hashlib.sha256(json.dumps(c["contract"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest() for c in contract_records.values())
    experiment, receipt = contract_records["ExperimentRun"]["contract"], contract_records["DecisionReceipt"]["contract"]
    schema = json.loads((Path(__file__).resolve().parents[3] / "contracts/platform/v1/schema.json").read_text())
    from jsonschema import Draft202012Validator
    validator = Draft202012Validator(schema)
    validator.validate(experiment)
    validator.validate(receipt)
    validator.validate(execution_plan)
    assert experiment["status"] == "passed"
    assert experiment["environment"]["mode"] == "sandbox"
    assert experiment["extensions"]["agentos"]["execution_scope"] == "contract_verification_only"
    assert all(o["evidence_class"] == "unavailable" and o["value"] is None for o in experiment["observations"])
    assert receipt["decision"] == "hold" and receipt["gate_status"] == "incomplete"
    assert receipt["claims_allowed"] is False and receipt["approvals"] == []


def test_independent_plan_decision_runs_only_the_selected_bounded_local_simulation(client):
    from types import SimpleNamespace
    from fastapi import HTTPException
    from app.routers.agents import AgentPlanReviewDecisionRecord, decide_plan_review
    from app.routers.outcomes import RevisedFabricPlanInput
    from app.services.outcome_replan_planner import build_revised_fabric_plan
    from app.db.models import PlatformContractRecord

    decision = SimpleNamespace(id="decision-run-local-sim")
    requirement = "Check the source against the unresolved requirement."
    opening = SimpleNamespace(sample_id="sample-local-sim", payload={
        "additional_evidence_required": requirement
    })
    pin = {
        "id": "atlas:outcome-evidence:local-sim", "producer": {
            "system": "signal_desk", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": "abc123",
        }, "source_reference": "https://example.test/evidence", "source_revision": "fixture-r1",
        "locator": "section 2", "excerpt_sha256": "a" * 64, "created_at": "2026-12-05T00:00:00Z",
    }
    review = {
        "id": "atlas:outcome-evidence-review:local-sim", "contract_version": "1.5.0",
        "reviewer_id": "evidence-reviewer", "requirement_text": requirement,
        "requirement_sha256": hashlib.sha256(requirement.encode()).hexdigest(),
        "requirement_assessment": "The source locator identifies the relevant evidence span.",
    }
    payload = build_revised_fabric_plan(decision, opening, pin, review, RevisedFabricPlanInput(device_memory_gb=80))
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": payload,
    })
    assert response.status_code == 201, response.text
    run_id = response.json()["id"]
    run = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert run["status"] == "completed"
    imported = next(node["output_json"] for node in run["nodes"] if node["role"] == "import_plan")
    candidate_id = imported["plan_bundle"]["candidates"][0]["candidate_id"]

    with pytest.raises(HTTPException) as same_actor:
        with client.sessions() as db:
            decide_plan_review(
                run_id, __import__("app.schemas.agents", fromlist=["PlanReviewDecisionInput"]).PlanReviewDecisionInput(
                    decision="accept_for_local_simulation", selected_candidate_id=candidate_id,
                    rationale="The candidate is suitable for a bounded deterministic simulation.",
                ), reviewer="ci-reviewer", db=db,
            )
    assert same_actor.value.status_code == 403

    from app.schemas.agents import PlanReviewDecisionInput
    import copy
    from app.services.local_benchmark import verify_local_benchmark_contract
    body = PlanReviewDecisionInput(
        decision="accept_for_local_simulation", selected_candidate_id=candidate_id,
        rationale="The candidate is suitable for a bounded deterministic simulation.",
    )
    with client.sessions() as db:
        result = decide_plan_review(run_id, body, reviewer="independent-plan-reviewer", db=db)
        assert result["authenticated_reviewer_id"] == "independent-plan-reviewer"
        assert result["decision"]["local_simulation_authorized"] is True
        assert result["decision"]["execution_authorized"] is False
        assert result["decision"]["claims_allowed"] is False
        experiment = result["simulation"]
        benchmark = result["local_benchmark"]
        assert experiment["status"] == "passed"
        assert experiment["environment"] == {"mode": "deterministic_simulation", "host": None}
        assert experiment["extensions"]["agentos"]["hardware_evidence"] == "unknown"
        assert experiment["extensions"]["agentos"]["execution_authorized"] is False
        assert {item["evidence_class"] for item in experiment["observations"]} == {"simulated"}
        assert all(item["evidence_refs"] == [candidate_id] for item in experiment["observations"])
        assert benchmark["contract_type"] == "LocalBenchmarkRun"
        assert benchmark["plan_sha256"] == result["decision"]["plan_sha256"]
        assert benchmark["selected_candidate_id"] == candidate_id
        assert benchmark["benchmark"]["measured_iterations"] == 5
        assert len(benchmark["benchmark"]["samples_ms"]) == 5
        assert all(sample > 0 for sample in benchmark["benchmark"]["samples_ms"])
        assert benchmark["benchmark"]["total_wall_time_seconds"] <= 2
        assert benchmark["benchmark"]["measurement_class"] == "local_measured_unattested"
        assert benchmark["benchmark"]["hardware_evidence"] == "unknown"
        assert benchmark["benchmark"]["model_kpi_evidence"] == "unknown"
        assert benchmark["claims_allowed"] is False
        assert benchmark["benchmark"]["minimum_ms"] == min(benchmark["benchmark"]["samples_ms"])
        assert benchmark["benchmark"]["median_ms"] == __import__("statistics").median(benchmark["benchmark"]["samples_ms"])
        assert benchmark["benchmark"]["maximum_ms"] == max(benchmark["benchmark"]["samples_ms"])
        assert verify_local_benchmark_contract(benchmark)
        tampered_benchmark = copy.deepcopy(benchmark)
        tampered_benchmark["benchmark"]["samples_ms"][0] *= 2
        assert not verify_local_benchmark_contract(tampered_benchmark)
        assert db.get(PlatformContractRecord, benchmark["id"]).contract_json == benchmark
        assert decide_plan_review(run_id, body, reviewer="independent-plan-reviewer", db=db) == result
        saved_decision = db.get(AgentPlanReviewDecisionRecord, result["decision"]["id"])
        assert saved_decision is not None
        assert saved_decision.reviewed_by_actor == "independent-plan-reviewer"
        saved_decision.reviewed_by_actor = "forged-reviewer"
        with pytest.raises(ValueError, match="append-only"):
            db.commit()
        db.rollback()
        from sqlalchemy import update
        db.execute(update(AgentPlanReviewDecisionRecord).where(
            AgentPlanReviewDecisionRecord.id == result["decision"]["id"],
        ).values(reviewed_by_actor=None))
        db.commit()
        with pytest.raises(HTTPException) as unknown_historical_actor:
            decide_plan_review(run_id, body, reviewer="independent-plan-reviewer", db=db)
        assert unknown_historical_actor.value.status_code == 409
        db.execute(update(AgentPlanReviewDecisionRecord).where(
            AgentPlanReviewDecisionRecord.id == result["decision"]["id"],
        ).values(reviewed_by_actor="independent-plan-reviewer"))
        db.commit()
        detail = client.get(f"/api/v1/departments/runs/{run_id}")
        assert detail.status_code == 200
        assert detail.json()["plan_review_decision_authenticated_reviewer_id"] == "independent-plan-reviewer"
        stored = db.get(PlatformContractRecord, experiment["id"])
        assert stored.contract_json == experiment


def test_agentos_build_revision_uses_pinned_build_commit(monkeypatch):
    from app.services.agent_dag import _producer_revision

    pinned = "a" * 40
    monkeypatch.setenv("ATLASOS_BUILD_REVISION", pinned)
    assert _producer_revision() == pinned


def test_roofline_plan_review_replay_uses_frozen_inputs_and_preserves_history(client):
    path = "/api/v1/departments/runs"
    created = client.post(path, json={
        "blueprint_id": "roofline-plan-review", "input_contract": _roofline_plan_input(),
    })
    original_id = created.json()["id"]
    original = client.get(f"{path}/{original_id}").json()
    original_events = copy.deepcopy(original["events"])
    original_summary = original["nodes"][-1]["output_json"]

    replay = client.post(f"{path}/{original_id}/replay")
    assert replay.status_code == 201, replay.text
    replay_id = replay.json()["id"]
    repeated = client.get(f"{path}/{replay_id}").json()
    assert repeated["status"] == "completed"
    replay_link = next(event for event in repeated["events"] if event.get("event_type") == "replay_of")
    assert replay_link["source_run_id"] == original_id
    assert replay_link["input_sha256"] == replay.json()["input_sha256"]
    comparison = next(event for event in repeated["events"] if event.get("event_type") == "replay_comparison")
    assert comparison["source_run_id"] == original_id
    assert comparison["input_sha256"] == replay.json()["input_sha256"]
    assert comparison["gate_results_match"], comparison["nodes"]
    assert all(node["source_output_sha256"] and node["replay_output_sha256"] for node in comparison["nodes"])
    assert comparison["resource_use"]["source_verifier_steps_used"] == comparison["resource_use"]["replay_verifier_steps_used"] == 5
    assert comparison["resource_use"]["source_provider_calls_used"] == comparison["resource_use"]["replay_provider_calls_used"] == 0
    assert comparison["resource_use"]["source_active_wall_time_seconds"] >= 0
    assert comparison["resource_use"]["replay_active_wall_time_seconds"] >= 0
    assert repeated["nodes"][-1]["output_json"] == original_summary
    assert client.get(f"{path}/{original_id}").json()["events"] == original_events
    assert replay.json()["input_sha256"] == client.post(f"{path}/{original_id}/replay").json()["input_sha256"]


def test_roofline_plan_review_replay_requires_validated_input_snapshot(client):
    payload = _roofline_plan_input()
    payload["mission_spec"]["contract_type"] = "PlanBundle"
    created = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": payload,
    })
    original_id = created.json()["id"]
    assert client.post(f"/api/v1/departments/runs/{original_id}/replay").status_code == 409


def test_roofline_plan_review_rejects_digest_mismatch_and_records_failure(client):
    payload = _roofline_plan_input()
    payload["plan_bundle"]["extensions"]["rooflineos"]["evidence_bundle_sha256"]["fixture:evidence:one"] = "0" * 64
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": payload,
    })
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    assert run["nodes"][1]["status"] == "escalated"
    assert "evidence digests do not match" in run["nodes"][1]["gate_log"]
    assert run["nodes"][1]["output_json"]["plan_bundle"]["extensions"]["rooflineos"]["evidence_bundle_sha256"]["fixture:evidence:one"] == "0" * 64
    assert run["nodes"][2]["status"] == "pending"
    contract_records = {c["contract_type"]: c["contract"] for c in run["platform_contracts"]}
    assert contract_records["ExperimentRun"]["status"] == "failed"
    assert contract_records["DecisionReceipt"]["decision"] == "hold"
    assert contract_records["DecisionReceipt"]["gate_status"] == "failed"
    assert contract_records["DecisionReceipt"]["claims_allowed"] is False


def test_roofline_plan_review_budget_and_input_limits(client):
    capped = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": _roofline_plan_input(), "max_verifier_steps": 4,
    })
    run = client.get(f"/api/v1/departments/runs/{capped.json()['id']}").json()
    assert run["status"] == "halted"
    assert run["nodes"][-1]["status"] == "skipped"
    assert any(event.get("status") == "skipped" for event in run["events"])
    budget_contracts = {c["contract_type"]: c["contract"] for c in run["platform_contracts"]}
    execution_budgets = {item["resource"]: item for item in budget_contracts["ExecutionPlan"]["budgets"]}
    assert execution_budgets["verifier_steps"]["value"] == 4
    assert any(
        item["resource"] == "wall_time" and item["scope"] == "cumulative_active_per_run" and item["value"] == 120
        for item in budget_contracts["ExecutionPlan"]["budgets"]
    )
    assert budget_contracts["ExperimentRun"]["status"] == "escalated"
    assert budget_contracts["DecisionReceipt"]["gate_status"] == "incomplete"

    too_large = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": {"padding": "x" * (1024 * 1024)},
    })
    assert too_large.status_code == 413


def test_roofline_plan_review_step_budget_counts_retries(client):
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review",
        "input_contract": _roofline_plan_input(),
        "max_verifier_steps": 2,
        "inject_failure_on_node": "verify_plan_provenance",
    })
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    attempts = [
        event for event in run["events"]
        if event.get("node_id", "").endswith((":import_plan", ":verify_plan_provenance"))
        and event.get("status") == "verifying"
    ]
    assert len(attempts) == 2  # import_plan and one allowed provenance-verifier attempt
    retry_node = run["nodes"][1]
    assert retry_node["retries"] == 1 and retry_node["status"] == "escalated"
    assert "budget exhausted before retry" in retry_node["gate_log"].lower()
    contracts = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    assert contracts["DecisionReceipt"]["gate_status"] == "incomplete"


def test_external_provider_route_requires_explicit_bounded_source(client):
    path = "/api/v1/departments/runs"
    wrong_blueprint = client.post(path, json={"blueprint_id": "code-pr-verifier-dept", "router_mode": "openai_compat"})
    assert wrong_blueprint.status_code == 422
    missing_source = client.post(path, json={"blueprint_id": "research-paper-to-mml", "router_mode": "llamacpp_http"})
    assert missing_source.status_code == 422
    oversized = client.post(path, json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat", "source_text": "x" * (16 * 1024 + 1),
    })
    assert oversized.status_code == 413
    many_lines = client.post(path, json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat", "source_text": "x\n" * (8 * 1024),
    })
    assert many_lines.status_code == 413
    local_budget = client.post(path, json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "local_replay",
        "max_provider_calls_per_run": 1,
    })
    assert local_budget.status_code == 422
    excessive_call_budget = client.post(path, json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
        "source_text": "short source", "max_provider_calls_per_run": 5,
    })
    assert excessive_call_budget.status_code == 422
    plan_review = client.post(path, json={
        "blueprint_id": "roofline-plan-review", "router_mode": "openai_compat", "input_contract": _roofline_plan_input(),
    })
    assert plan_review.status_code == 422


def test_external_provider_run_persists_budget_and_observed_call_count(client, monkeypatch):
    from app.services import agent_dag

    class FakeRouter:
        def route_extraction(self, **kwargs):
            assert kwargs["mode"] == "openai_compat"
            kwargs["before_provider_call"]()
            kwargs["after_provider_call"](0.001, "returned")
            return {"answer": "S1", "provider_calls": 1, "escalated": False, "estimated_cpu_s": 0.42}

    monkeypatch.setattr(agent_dag, "ModelRouter", FakeRouter)
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
        "source_text": "A short operator-supplied source paragraph.",
        "max_provider_calls_per_run": 1,
    })
    assert response.status_code == 201
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    budget = next(event["budget"] for event in run["events"] if event.get("event_type") == "budget_configured")
    assert budget["max_source_bytes"] == 16 * 1024
    assert budget["max_prompt_chars"] == 32 * 1024
    assert budget["max_provider_calls_per_extraction_attempt"] == 2
    assert budget["max_provider_calls_per_run"] == 1
    assert budget["provider_request_timeout_seconds"] == 10
    assert budget["max_run_wall_time_seconds"] == 120
    assert budget["max_run_wall_time_provenance"] == "workflow_policy_default"
    assert budget["provider_request_timeout_scope"] == "per_request"
    assert budget["unbounded_resources"] == ["provider_tokens", "total_run_wall_time", "spend"]
    assert run["events"][0]["policy_version"] == "research-paper-to-mml.external-provider.v2"
    assert budget["provider_call_budget"] == {
        "resource": "provider_calls",
        "value": 1,
        "unit": "calls",
        "scope": "per_run",
        "classification": "hard_ceiling",
        "provenance": "caller_supplied",
        "enforcement_point": "before_provider_call",
    }
    provider_budget_records = [record for record in run["platform_contracts"] if record["contract_type"] == "AgentProviderBudget"]
    assert len(provider_budget_records) == 1
    provider_budget_record = provider_budget_records[0]
    assert provider_budget_record["contract"]["run_wall_time"]["value"] == 120
    assert provider_budget_record["contract"]["run_wall_time"]["provenance"] == "workflow_policy_default"
    assert provider_budget_record["contract"]["provider_calls"] == budget["provider_call_budget"]
    assert provider_budget_record["sha256"] == hashlib.sha256(
        json.dumps(provider_budget_record["contract"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()
    assert run["nodes"][1]["output_json"]["extraction"]["provider_calls"] == 1
    attempt_events = [event for event in run["events"] if event.get("event_type") == "provider_call_attempt"]
    assert len(attempt_events) == 1
    assert attempt_events[0]["attempt"] == 1
    assert attempt_events[0]["budget"] == 1
    assert attempt_events[0]["budget_mode"] == "bounded_explicit_source_only"
    assert attempt_events[0]["budget_contract_sha256"] == provider_budget_record["sha256"]
    completion = next(event for event in run["events"] if event.get("event_type") == "provider_call_completed")
    assert completion["attempt"] == 1
    assert completion["duration_seconds"] == 0.001
    assert completion["duration_source"] == "client_monotonic_clock"
    assert completion["status"] == "returned"
    telemetry = client.get("/api/v1/departments/telemetry").json()
    assert telemetry["provider_calls_attempted"] == 1
    assert telemetry["provider_calls_returned"] == 1
    assert telemetry["provider_calls_raised"] == 0
    assert telemetry["provider_call_elapsed_seconds"] == 0.001


def test_delayed_synthetic_provider_exhausts_persisted_active_wall_time_budget(client, monkeypatch):
    from app.services import agent_dag

    observed_timeouts = []

    class DelayedSyntheticRouter:
        def route_extraction(self, **kwargs):
            observed_timeouts.append(self.timeout_s)
            kwargs["before_provider_call"]()
            time.sleep(1.05)
            kwargs["after_provider_call"](1.05, "returned")
            return {"answer": "S1", "provider_calls": 1, "escalated": False, "estimated_cpu_s": 0.0}

    monkeypatch.setattr(agent_dag, "ModelRouter", DelayedSyntheticRouter)
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml",
        "router_mode": "openai_compat",
        "source_text": "Synthetic delayed-provider deadline fixture.",
        "max_run_wall_time_seconds": 1,
    })
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert 0 < observed_timeouts[0] <= 1
    assert run["status"] == "halted"
    assert run["nodes"][1]["status"] == "escalated"
    exhausted = [event for event in run["events"] if event.get("event_type") == "run_wall_time_budget_exhausted"]
    assert len(exhausted) == 1
    assert exhausted[0]["boundary"] == "provider response or verifier completion"
    provider_budget = next(item["contract"] for item in run["platform_contracts"] if item["contract_type"] == "AgentProviderBudget")
    assert provider_budget["run_wall_time"]["provenance"] == "caller_supplied"


def test_fabric_budget_offer_is_validated_persisted_and_enforced_by_agentos(client, monkeypatch):
    from app.services import agent_dag
    from app.config import settings

    monkeypatch.setattr(settings, "fabric_agent_budget_hmac_secret", "test-fabric-agent-budget-secret-longer")
    pinned_fabric_revision = "c" * 40
    monkeypatch.setenv("ATLASOS_BUILD_REVISION", pinned_fabric_revision)

    class FakeRouter:
        def route_extraction(self, **kwargs):
            assert self.timeout_s == 2
            kwargs["before_provider_call"]()
            kwargs["after_provider_call"](0.001, "returned")
            return {"answer": "S1", "provider_calls": 1, "escalated": False, "estimated_cpu_s": 0.42}

    monkeypatch.setattr(agent_dag, "ModelRouter", FakeRouter)
    planned = client.post("/api/v1/fabric/plan", json={
        "agent_os_budget_policy": {
            "workflow_ref": "research-paper-to-mml",
            "router_mode": "openai_compat",
            "max_provider_calls_per_run": 1,
            "provider_request_timeout_seconds": 2,
            "max_run_wall_time_seconds": 7,
        },
    })
    offer = planned.json()["agent_os_budget"]
    assert offer["contract"]["producer"]["revision"] == pinned_fabric_revision
    tampered = copy.deepcopy(offer)
    tampered["contract"]["provider_calls"]["value"] = 2
    tampered["sha256"] = hashlib.sha256(
        json.dumps(tampered["contract"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()
    rejected = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
        "source_text": "A short operator-supplied source paragraph.", "fabric_agent_budget": tampered,
    })
    assert rejected.status_code == 422
    monkeypatch.setattr(settings, "fabric_agent_budget_hmac_secret", None)
    unavailable = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
        "source_text": "A short operator-supplied source paragraph.", "fabric_agent_budget": offer,
    })
    assert unavailable.status_code == 503
    monkeypatch.setattr(settings, "fabric_agent_budget_hmac_secret", "test-fabric-agent-budget-secret-longer")

    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
        "source_text": "A short operator-supplied source paragraph.", "fabric_agent_budget": offer,
    })
    assert response.status_code == 201
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    budget_event = next(event for event in run["events"] if event.get("event_type") == "budget_configured")
    assert budget_event["budget_source"] == "fabric_operator_policy"
    assert budget_event["fabric_budget_ref"] == offer["contract"]["id"]
    assert budget_event["fabric_budget_sha256"] == offer["sha256"]
    assert budget_event["budget"]["provider_call_budget"]["value"] == 1
    assert budget_event["budget"]["provider_call_budget"]["provenance"] == "fabric_operator_policy"
    assert budget_event["budget"]["provider_request_timeout_seconds"] == 2
    assert budget_event["budget"]["max_run_wall_time_seconds"] == 7
    provider_budget = next(item for item in run["platform_contracts"] if item["contract_type"] == "AgentProviderBudget")
    fabric_source = provider_budget["contract"]["extensions"]["fabricos"]
    assert provider_budget["contract"]["request_limits"]["request_timeout_seconds"] == 2
    assert provider_budget["contract"]["run_wall_time"]["value"] == 7
    assert offer["contract"]["run_wall_time"]["provenance"] == "operator_supplied_policy"
    assert provider_budget["contract"]["run_wall_time"]["provenance"] == "fabric_operator_policy"
    assert fabric_source["source_contract"] == offer["contract"]
    assert fabric_source["source_sha256"] == offer["sha256"]
    assert fabric_source["source_signature"] == offer["signature"]
    assert fabric_source["authenticity"] == "hmac_sha256_shared_deployment_secret"
    attempts = [event for event in run["events"] if event.get("event_type") == "provider_call_attempt"]
    assert len(attempts) == 1 and attempts[0]["budget"] == 1
    assert attempts[0]["budget_source"] == "fabric_operator_policy"
    assert attempts[0]["fabric_budget_ref"] == offer["contract"]["id"]
    assert attempts[0]["fabric_budget_sha256"] == offer["sha256"]

    class ExhaustingRouter:
        def route_extraction(self, **kwargs):
            kwargs["before_provider_call"]()
            kwargs["after_provider_call"](0.001, "returned")
            kwargs["before_provider_call"]()

    monkeypatch.setattr(agent_dag, "ModelRouter", ExhaustingRouter)
    exhausted = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
        "source_text": "A short operator-supplied source paragraph.", "fabric_agent_budget": offer,
    })
    assert exhausted.status_code == 201
    exhausted_run = client.get(f"/api/v1/departments/runs/{exhausted.json()['id']}").json()
    exhausted_attempts = [event for event in exhausted_run["events"] if event.get("event_type") == "provider_call_attempt"]
    assert exhausted_run["status"] == "halted"
    assert len(exhausted_attempts) == 1 and exhausted_attempts[0]["budget"] == 1


def test_external_provider_run_labels_default_budget_provenance(client, monkeypatch):
    from app.services import agent_dag

    class FakeRouter:
        def route_extraction(self, **kwargs):
            kwargs["before_provider_call"]()
            kwargs["after_provider_call"](0.001, "returned")
            return {"answer": "S1", "provider_calls": 1, "escalated": False, "estimated_cpu_s": 0.42}

    monkeypatch.setattr(agent_dag, "ModelRouter", FakeRouter)
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml",
        "router_mode": "openai_compat",
        "source_text": "A short operator-supplied source paragraph.",
    })
    assert response.status_code == 201
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    budget_event = next(event for event in run["events"] if event.get("event_type") == "budget_configured")
    assert budget_event["budget"]["provider_call_budget"]["value"] == 4
    assert budget_event["budget"]["provider_call_budget"]["provenance"] == "workflow_policy_default"


def test_external_provider_execution_rejects_tampered_budget_contract(client, monkeypatch):
    from sqlalchemy import update

    from app.db.models import DepartmentRun, PlatformContractRecord, ProviderCallAttemptRecord
    from app.services import agent_dag

    calls = []

    class FakeRouter:
        def route_extraction(self, **kwargs):
            calls.append(1)
            kwargs["before_provider_call"]()
            kwargs["after_provider_call"](0.001, "returned")
            return {"answer": "S1", "provider_calls": 1, "escalated": False, "estimated_cpu_s": 0.42}

    monkeypatch.setattr(agent_dag, "ModelRouter", FakeRouter)
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml",
        "router_mode": "openai_compat",
        "source_text": "A short operator-supplied source paragraph.",
    })
    assert response.status_code == 201
    run_id = response.json()["id"]
    contract_id = f"agentos:provider-budget:{run_id}"
    with client.sessions() as db:
        row = db.get(PlatformContractRecord, contract_id)
        contract = copy.deepcopy(row.contract_json)
        contract["provider_calls"]["value"] = 1
        db.execute(update(PlatformContractRecord).where(
            PlatformContractRecord.id == contract_id
        ).values(contract_json=contract))
        db.commit()
        attempts_before = db.query(ProviderCallAttemptRecord).filter_by(run_id=run_id).count()
    assert attempts_before == 1 and len(calls) == 1

    agent_dag.advance(
        run_id,
        source_text="A short operator-supplied source paragraph.",
        router_mode="openai_compat",
    )
    with client.sessions() as db:
        state = db.get(DepartmentRun, run_id)
        assert state.status == "halted"
        assert state.events[-1]["event_type"] == "provider_budget_contract_invalid"
    assert len(calls) == 1


def test_external_provider_run_halts_when_operator_budget_is_exhausted(client, monkeypatch):
    from app.db.models import ProviderCallAttemptRecord, ProviderCallResultRecord
    from app.services import agent_dag

    class ExhaustingRouter:
        def route_extraction(self, **kwargs):
            kwargs["before_provider_call"]()
            kwargs["after_provider_call"](0.001, "returned")
            kwargs["before_provider_call"]()

    monkeypatch.setattr(agent_dag, "ModelRouter", ExhaustingRouter)
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
        "source_text": "A short operator-supplied source paragraph.",
        "max_provider_calls_per_run": 1,
    })
    assert response.status_code == 201
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    assert run["nodes"][1]["status"] == "escalated"
    assert run["nodes"][1]["retries"] == 0
    attempts = [event for event in run["events"] if event.get("event_type") == "provider_call_attempt"]
    assert len(attempts) == 1 and attempts[0]["budget"] == 1
    with client.sessions() as db:
        attempt_rows = db.query(ProviderCallAttemptRecord).filter_by(run_id=run["id"]).all()
        result_rows = db.query(ProviderCallResultRecord).filter_by(run_id=run["id"]).all()
        assert len(attempt_rows) == 1 and len(result_rows) == 1
        assert result_rows[0].attempt_id == attempt_rows[0].id
    assert "budget exhausted" in run["nodes"][1]["gate_log"].lower()


def test_recovery_escalates_uncertain_provider_call_without_retry(client, monkeypatch):
    import time
    from app.db.models import AgentRunJobRecord, DepartmentRun, WorkNodeRecord
    from app.services import agent_dag
    from app.services.agent_jobs import execute_agent_job

    calls = []

    class FakeRouter:
        def route_extraction(self, **kwargs):
            calls.append("called")
            kwargs["before_provider_call"]()
            kwargs["after_provider_call"](0.001, "returned")
            return {"answer": "S1", "provider_calls": 1, "escalated": False, "estimated_cpu_s": 0.42}

    monkeypatch.setattr(agent_dag, "ModelRouter", FakeRouter)
    run_id = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml",
        "router_mode": "openai_compat",
        "max_provider_calls_per_run": 2,
        "source_text": "A source paragraph for restart safety.",
    }).json()["id"]
    assert len(calls) == 1
    with client.sessions() as db:
        extract = db.get(WorkNodeRecord, f"{run_id}:extract")
        run = db.get(DepartmentRun, run_id)
        job = db.get(AgentRunJobRecord, run_id)
        assert extract.status == "passed"
        extract.status = "verifying"
        run.status = "running"
        job.status = "running"
        job.lease_expires_at = time.time() - 1
        db.commit()

    assert execute_agent_job(run_id, client.sessions)
    state = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert state["status"] == "halted"
    assert state["agent_job"]["status"] == "completed"
    assert len(calls) == 1
    recovery_event = next(event for event in state["events"] if event.get("event_type") == "provider_call_recovery_escalated")
    assert recovery_event["reason"].endswith("no retry issued")


def test_agent_run_cancellation_is_authenticated_durable_and_cooperative(client, monkeypatch):
    from app.config import settings
    from app.db.models import AgentRunCancellationRecord, DepartmentRun
    from app.routers import agents as agents_router
    from app.services import agent_dag

    monkeypatch.setattr(settings, "agentos_operator_token", None)
    unavailable = client.post("/api/v1/departments/runs/example/cancel")
    assert unavailable.status_code == 503

    monkeypatch.setattr(settings, "agentos_operator_token", "operator-test-token")
    monkeypatch.setattr(agents_router, "execute_next_fair_agent_job", lambda *_args, **_kwargs: None)
    launched = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "research-paper-to-mml",
        "router_mode": "local_replay",
    })
    assert launched.status_code == 201
    run_id = launched.json()["id"]
    endpoint = f"/api/v1/departments/runs/{run_id}/cancel"
    assert client.post(endpoint, headers={"Authorization": "Bearer invalid"}).status_code == 401

    requested = client.post(endpoint, headers={"Authorization": "Bearer operator-test-token"})
    assert requested.status_code == 202
    assert requested.json()["cancel_requested"] is True
    assert requested.json()["duplicate"] is False
    assert requested.json()["cancellation_mode"] == "cooperative_between_steps_and_interruptible_local_provider_transport"
    assert client.get(f"/api/v1/departments/runs/{run_id}").json()["cancellation_requested"] is True

    repeated = client.post(endpoint, headers={"Authorization": "Bearer operator-test-token"})
    assert repeated.status_code == 202 and repeated.json()["duplicate"] is True
    assert repeated.json()["cancellation_mode"] == requested.json()["cancellation_mode"]
    with client.sessions() as db:
        assert db.get(AgentRunCancellationRecord, run_id) is not None

    agent_dag.advance(run_id)
    detail = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert detail["status"] == "aborted"
    assert detail["events"][-1]["event_type"] == "run_cancelled"
    with client.sessions() as db:
        assert db.get(DepartmentRun, run_id).status == "aborted"
    telemetry = client.get("/api/v1/departments/telemetry").json()
    assert telemetry["aborted_runs"] == 1
    assert telemetry["cancellation_requests"] == 1


def test_cancellation_terminates_inflight_provider_transport_and_preserves_aborted_run(client, monkeypatch):
    import threading
    import time
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    from app.config import settings
    from app.db.models import AgentRunJobRecord, ProviderCallAttemptRecord, ProviderCallResultRecord
    from app.routers import agents as agents_router
    from app.services.agent_jobs import _halt_uncertain_provider_execution, execute_agent_job

    received = threading.Event()
    requests = []

    class SlowProvider(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", "0")))
            requests.append(self.path)
            received.set()
            time.sleep(5)
            try:
                body = b'{"choices":[{"message":{"content":"S1"}}]}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def log_message(self, *_args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), SlowProvider)
    server.daemon_threads = True
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    monkeypatch.setenv("OPENAI_COMPAT_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
    monkeypatch.delenv("OPENAI_COMPAT_API_KEY", raising=False)
    monkeypatch.setattr(settings, "agentos_operator_token", "operator-test-token")
    monkeypatch.setattr(agents_router, "execute_next_fair_agent_job", lambda *_args, **_kwargs: None)
    try:
        launched = client.post("/api/v1/departments/runs", json={
            "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
            "max_provider_calls_per_run": 1,
            "source_text": "A source paragraph with technical information for the provider to inspect.",
        })
        assert launched.status_code == 201, launched.text
        run_id = launched.json()["id"]
        worker = threading.Thread(target=execute_agent_job, args=(run_id, client.sessions), daemon=True)
        started = time.monotonic()
        worker.start()
        assert received.wait(5), "provider request did not reach the local server"
        cancelled = client.post(
            f"/api/v1/departments/runs/{run_id}/cancel",
            headers={"Authorization": "Bearer operator-test-token"},
        )
        assert cancelled.status_code == 202, cancelled.text
        worker.join(timeout=4)
        assert not worker.is_alive(), "worker stayed blocked after cancellation"
        assert time.monotonic() - started < 4

        detail = client.get(f"/api/v1/departments/runs/{run_id}").json()
        assert detail["status"] == "aborted"
        assert detail["agent_job"]["status"] == "completed"
        assert [event.get("event_type") for event in detail["events"]].count("provider_call_attempt") == 1
        extract = next(node for node in detail["nodes"] if node["role"] == "extract")
        assert extract["status"] == "verifying" and extract["retries"] == 0
        extract_index = detail["nodes"].index(extract)
        assert all(node["status"] == "pending" for node in detail["nodes"][extract_index + 1:])
        cancelled_event = next(event for event in detail["events"] if event.get("event_type") == "run_cancelled")
        assert cancelled_event["cancellation_mode"] == "cooperative_between_steps_and_interruptible_local_provider_transport"
        assert len(requests) == 1
        with client.sessions() as db:
            attempts = list(db.query(ProviderCallAttemptRecord).filter_by(run_id=run_id))
            results = list(db.query(ProviderCallResultRecord).filter_by(run_id=run_id))
            job = db.get(AgentRunJobRecord, run_id)
            assert len(attempts) == len(results) == 1
            assert results[0].status == "cancelled_local_transport_terminated_remote_outcome_unknown"
            assert job.status == "completed"
        assert _halt_uncertain_provider_execution(client.sessions, run_id) is False
        assert client.get(f"/api/v1/departments/runs/{run_id}").json()["status"] == "aborted"
        aborted_stream = client.get(f"/api/v1/departments/runs/{run_id}/stream").text
        assert "event: settled\ndata: aborted" in aborted_stream.replace("\r\n", "\n")
    finally:
        server.shutdown()
        server.server_close()


def test_platform_contract_read_detects_tampering(client):
    launched = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": _roofline_plan_input(),
    })
    run_id = launched.json()["id"]
    from sqlalchemy import update
    from app.db.models import PlatformContractRecord
    with client.sessions() as db:
        record = db.get(PlatformContractRecord, f"agentos:experiment:{run_id}")
        changed = {**record.contract_json, "status": "failed"}
        db.execute(update(PlatformContractRecord).where(PlatformContractRecord.id == record.id).values(contract_json=changed))
        db.commit()
    assert client.get(f"/api/v1/departments/runs/{run_id}").status_code == 500


def test_platform_contract_orm_rows_are_append_only(client):
    launched = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": _roofline_plan_input(),
    })
    run_id = launched.json()["id"]
    from app.db.models import PlatformContractRecord
    with client.sessions() as db:
        contract = db.get(PlatformContractRecord, f"agentos:experiment:{run_id}")
        contract.contract_json = {**contract.contract_json, "status": "failed"}
        try:
            db.commit()
        except ValueError as exc:
            assert "append-only" in str(exc)
            db.rollback()
        else:
            raise AssertionError("ORM update unexpectedly changed an append-only contract")
    assert client.get(f"/api/v1/departments/runs/{run_id}").status_code == 200


def test_atlas_feedback_proposal_is_tenant_scoped_and_requires_independent_review(client, agent_auth):
    operator = agent_auth(subject="user:feedback-author", tenant="legacy", scopes=["agent:run", "atlas:feedback:propose", "atlas:feedback:read"])
    headers = {"Authorization": f"Bearer {operator}"}
    launched = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review",
        "input_contract": _roofline_plan_input(),
    }, headers=headers)
    assert launched.status_code == 201, launched.text
    run_id = launched.json()["id"]

    path = f"/api/v1/platform/feedback/runs/{run_id}/proposals"
    created = client.post(path, headers=headers)
    assert created.status_code == 201, created.text
    proposal = created.json()["proposal"]
    assert proposal["claims_allowed"] is False
    assert proposal["atlas_promotion_authorized"] is False

    other_tenant = agent_auth(tenant="tenant:other", scopes=["atlas:feedback:read"])
    hidden = client.get(
        f"/api/v1/platform/feedback/proposals/{proposal['id']}",
        headers={"Authorization": f"Bearer {other_tenant}"},
    )
    assert hidden.status_code == 404

    curator = agent_auth(subject="user:independent-curator", tenant="legacy", roles=["atlas_curator"], scopes=["atlas:feedback:review:read", "atlas:feedback:review:record"])
    review = client.post(
        f"/api/v1/platform/feedback/proposals/{proposal['id']}/reviews",
        headers={"Authorization": f"Bearer {curator}"},
        json={"decision": "accept", "rationale": "Reviewed source pins and held receipt.", "proposal_sha256": created.json()["proposal_sha256"]},
    )
    assert review.status_code == 201, review.text
    assert review.json()["review"]["claims_allowed"] is False
    assert review.json()["review"]["atlas_promotion_authorized"] is False
