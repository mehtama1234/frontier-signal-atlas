import copy
import hashlib
import json
from pathlib import Path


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
    assert run["status"] == "completed" and run["tokens_saved_by_routing"] > 0
    assert run["nodes"][2]["retries"] == 1
    stream = client.get(path + "/" + rid + "/stream").text
    assert stream.index('"status": "retrying"') < stream.index("Started security_lint")
    assert client.post(path + "/" + rid + "/gates/pytest/approve").status_code == 409


def test_human_gate(client):
    path = "/api/v1/departments/runs"
    rid = client.post(path, json={"blueprint_id": "research-paper-to-mml"}).json()["id"]
    url = path + "/" + rid
    state = client.get(url).json()
    assert state["status"] == "halted" and state["nodes"][-1]["status"] == "pending"
    assert client.post(url + "/gates/meaning_review/approve").status_code == 200
    assert client.get(url).json()["status"] == "completed"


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


def test_roofline_plan_review_runs_independent_bounded_verifiers(client):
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
    assert set(contract_records) == {"ExperimentRun", "DecisionReceipt"}
    assert all(len(c["sha256"]) == 64 for c in contract_records.values())
    assert all(c["sha256"] == hashlib.sha256(json.dumps(c["contract"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest() for c in contract_records.values())
    experiment, receipt = contract_records["ExperimentRun"]["contract"], contract_records["DecisionReceipt"]["contract"]
    schema = json.loads((Path(__file__).resolve().parents[3] / "contracts/platform/v1/schema.json").read_text())
    from jsonschema import Draft202012Validator
    validator = Draft202012Validator(schema)
    validator.validate(experiment)
    validator.validate(receipt)
    assert experiment["status"] == "passed"
    assert experiment["environment"]["mode"] == "sandbox"
    assert experiment["extensions"]["agentos"]["execution_scope"] == "contract_verification_only"
    assert all(o["evidence_class"] == "unavailable" and o["value"] is None for o in experiment["observations"])
    assert receipt["decision"] == "hold" and receipt["gate_status"] == "incomplete"
    assert receipt["claims_allowed"] is False and receipt["approvals"] == []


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
    assert budget_contracts["ExperimentRun"]["status"] == "escalated"
    assert budget_contracts["DecisionReceipt"]["gate_status"] == "incomplete"

    too_large = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": {"padding": "x" * (1024 * 1024)},
    })
    assert too_large.status_code == 413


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
