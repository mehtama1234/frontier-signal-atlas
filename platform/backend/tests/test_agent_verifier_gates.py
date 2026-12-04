import copy
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from app.main import app


def _roofline_plan_input():
    root = Path(__file__).resolve().parents[3]
    contracts = root / "contracts/platform/v1"
    mission = json.loads((contracts / "examples/mission-spec.json").read_text())
    evidence = json.loads((contracts / "examples/evidence-bundle.json").read_text())
    mission["workload"] = {
        "family": "serving",
        "profile": {"profile_version": "rooflineos.serving.v1", "modality": "llm", "hardware_id": "h100_sxm_80gb", "model_params_b": 70, "num_devices": 8, "task_evaluation_sha256": "a" * 64, "task_evaluation_case_count": 10},
        "task_evaluation_ref": "eval-suite:agent-task-v1",
    }
    mission["constraints"] = [
        {"name": "task_quality", "operator": "gte", "value": 0.8, "unit": "ratio"},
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


def _operator_task_evaluation_run(payload, passed_cases=9, case_error=False, include_timing=False, report_origin=None):
    mission, plan = payload["mission_spec"], payload["plan_bundle"]
    report = {
        "candidate_id": plan["candidates"][0]["candidate_id"],
        "task_evaluation_ref": mission["workload"]["task_evaluation_ref"],
        "suite_sha256": mission["workload"]["profile"]["task_evaluation_sha256"],
        "target_id": "operator-asserted-target",
        "evaluator_revision": "operator-evaluator@r1",
        "results": [{"case_id": f"case-{i}", "passed": i < passed_cases, **({"duration_ms": float(i + 1)} if include_timing else {})} for i in range(10)],
    }
    if report_origin is not None:
        report["report_origin"] = report_origin
        report["report_origin_verified"] = False
    latency_summary = None
    if include_timing:
        values = [float(i + 1) for i in range(10)]
        percentile = lambda p: round(values[0] + (values[-1] - values[0]) * p, 3)
        latency_summary = {
            "metric": "evaluator_client_round_trip_p95", "unit": "ms", "p50_ms": percentile(0.5),
            "p95_ms": percentile(0.95), "sample_count": 10, "case_count": 10,
            "evidence_class": "measured" if report_origin == "rooflineos_task_evaluator" else "operator_supplied",
            "scope": "Evaluator-host wall clock from immediately before each HTTP POST until the complete response body is parsed; includes network transit, server queue/compute time, response transit, and JSON parse; excludes suite scheduling and target-internal TTFT/TPOT.",
        }
        report["latency_summary"] = latency_summary
    if case_error:
        report["results"][0]["error"] = "HTTPStatusError: synthetic runtime failure"
    digest = lambda value: hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    artifact_id = "task-eval-report:fixture"
    score = passed_cases / 10
    quality_passed = score >= 0.8 and not case_error
    return {
        "contract_type": "ExperimentRun", "contract_version": "1.0.0", "id": "run:roofline:task-eval-fixture",
        "created_at": "2026-12-04T00:00:00Z",
        "producer": {"system": "rooflineos", "version": "0.3.0", "repository": "https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research", "revision": "a" * 40},
        "mission_ref": mission["id"], "plan_ref": plan["id"], "status": "passed" if quality_passed else "failed",
        "environment": {"mode": "external_observation", "host": {"target_id": report["target_id"]}},
        "budgets": {"wall_time_seconds": 0.001, "tokens": None, "tool_calls": 0, "cost_usd": None},
        "verifiers": [{"name": "task_quality_floor", "status": "passed" if quality_passed else "failed", "result_ref": None}],
        "artifacts": [{"artifact_id": artifact_id, "sha256": digest(report), "media_type": "application/json"}],
        "observations": [
            {"metric": "task_quality", "unit": "ratio", "availability": "available", "value": score, "evidence_class": "operator_supplied", "evidence_refs": [artifact_id], "unavailable_reason": None},
            *([{"metric": "evaluator_client_round_trip_p95", "unit": "ms", "availability": "available", "value": latency_summary["p95_ms"], "evidence_class": latency_summary["evidence_class"], "evidence_refs": [artifact_id], "unavailable_reason": None}] if latency_summary else []),
        ],
        "attempt": 1,
        "extensions": {"rooflineos": {
            "candidate_id": report["candidate_id"], "task_evaluation_ref": report["task_evaluation_ref"],
            "suite_sha256": report["suite_sha256"], "evaluator_revision": report["evaluator_revision"],
            "operator_supplied_report": report_origin != "rooflineos_task_evaluator", "target_identity_verified": False, "quality_floor": 0.8,
            "case_count": 10, "idempotency_key_sha256": "b" * 64,
            "telemetry_mode": "allowlisted_openai_compatible_task_run" if report_origin == "rooflineos_task_evaluator" else "operator_supplied_task_report",
            "wall_time_scope": "bounded_runtime_evaluation_plus_report_validation" if report_origin == "rooflineos_task_evaluator" else "report_validation_and_record_construction_only",
            "runtime_timing_measured": report_origin == "rooflineos_task_evaluator",
            **({"report_origin": report_origin, "report_origin_verified": False} if report_origin is not None else {}),
            **({"latency_summary": latency_summary} if latency_summary else {}),
            "operator_report": report,
        }},
    }


def _attest_roofline_task_report(payload, monkeypatch, *, wrong_report_sha256=False, wrong_key_id=False):
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption(),
    ).decode()
    public_pem = private.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    issuer, audience = "https://rooflineos-reports.test", "atlas-agentos-report-test"
    monkeypatch.setenv("ROOFLINEOS_REPORT_ISSUER", issuer)
    monkeypatch.setenv("ROOFLINEOS_REPORT_AUDIENCE", audience)
    monkeypatch.setenv("ROOFLINEOS_REPORT_PUBLIC_KEYS_JSON", json.dumps({"test-report-key-1": public_pem}))
    report_run = payload["task_evaluation_run"]
    extension = report_run["extensions"]["rooflineos"]
    report = extension["operator_report"]
    report_sha256 = hashlib.sha256(json.dumps(
        report, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode()).hexdigest()
    claims = {
        "iss": issuer, "aud": audience, "sub": "service:rooflineos-task-evaluator", "iat": int(time.time()),
        "report_sha256": ("0" * 64 if wrong_report_sha256 else report_sha256),
        "mission_ref": report_run["mission_ref"], "plan_ref": report_run["plan_ref"],
        "run_ref": report_run["id"], "candidate_id": report["candidate_id"],
        "report_origin": extension["report_origin"],
    }
    kid = "unknown-report-key" if wrong_key_id else "test-report-key-1"
    extension["report_attestation"] = jwt.encode(claims, private_pem, algorithm="RS256", headers={"kid": kid})


def _attest_target_responses(
    payload, monkeypatch, *, tamper_completion=False, tamper_request=False, unknown_key=False,
    replay_challenge=False, replay_run=False, wrong_version=False, wrong_origin=False,
    wrong_model=False, wrong_target=False, wrong_report_target=False, wrong_report_origin=False,
    wrong_report_model=False, expired=False, malformed_token=False, bad_signature=False,
    wrong_algorithm=False, malformed_key=False, malformed_hash=False, duplicate_case=False,
    overlap_keys=False, invalid_key_window=None, protocol_version=1, wrong_manifest=False, route_plan_drift=False,
):
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption(),
    ).decode()
    public_pem = private.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    kid, target_id = "target-test-k1", "operator-asserted-target"
    origin, model_id = "https://target.test", "test-model"
    issued_at = int(time.time())
    trust = {kid: {
        "public_key_pem": public_pem, "target_id": target_id,
        "allowed_origins": [origin], "allowed_model_ids": [model_id],
        "allowed_tenant_ids": ["tenant:test"],
        "not_before": issued_at - 3600, "not_after": issued_at + 3600,
    }}
    manifest = {
        "model_id": model_id,
        "model_artifact_sha256": "1" * 64,
        "runtime_build_sha256": "2" * 64,
        "model_manifest_sha256": "3" * 64,
    }
    if protocol_version == 2:
        trust[kid]["model_manifest_allowlist"] = [manifest]
    elif protocol_version == 3:
        trust[kid]["allowed_model_ids"] = [model_id, "alternate-model"]
        trust[kid]["model_manifest_allowlist"] = [
            {**manifest, "selected_candidate_id": "candidate-primary", "route_plan_sha256": "4" * 64},
            {**manifest, "model_id": "alternate-model", "model_artifact_sha256": "5" * 64,
             "selected_candidate_id": "candidate-fallback", "route_plan_sha256": "4" * 64},
        ]
        if route_plan_drift:
            trust[kid]["model_manifest_allowlist"] += [
                {**manifest, "selected_candidate_id": "candidate-primary", "route_plan_sha256": "7" * 64},
                {**manifest, "model_id": "alternate-model", "model_artifact_sha256": "5" * 64,
                 "selected_candidate_id": "candidate-fallback", "route_plan_sha256": "7" * 64},
            ]
    second_kid = "target-test-k2"
    second_private_pem = None
    if overlap_keys:
        second_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        second_private_pem = second_private.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption(),
        ).decode()
        second_public_pem = second_private.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode()
        trust[second_kid] = {**trust[kid], "public_key_pem": second_public_pem}
    if invalid_key_window == "not_yet_valid":
        trust[kid]["not_before"] = issued_at + 1
    elif invalid_key_window == "expired_before_token_expiry":
        trust[kid]["not_after"] = issued_at + 60
    elif invalid_key_window == "too_long":
        trust[kid]["not_before"] = issued_at - 366 * 24 * 3600
    if malformed_key:
        trust[kid]["public_key_pem"] = "not a public key"
    monkeypatch.setenv("ATLAS_TARGET_ATTESTATION_TRUST_JSON", json.dumps(trust))
    run = payload["task_evaluation_run"]
    report = run["extensions"]["rooflineos"]["operator_report"]
    run["created_at"] = datetime.fromtimestamp(issued_at, timezone.utc).isoformat()
    report.update({"target_origin": origin, "model_id": model_id, "target_challenge": "c" * 43})
    extension = run["extensions"]["rooflineos"]
    extension.update({"target_origin": origin, "model_id": model_id})
    if wrong_report_target:
        report["target_id"] = "different-target-label"
    if wrong_report_origin:
        report["target_origin"] = extension["target_origin"] = "https://wrong.test"
    if wrong_report_model:
        report["model_id"] = extension["model_id"] = "wrong-model"
    if duplicate_case:
        report["results"][1]["case_id"] = report["results"][0]["case_id"]
    for result in report["results"]:
        result["request_sha256"] = hashlib.sha256(f"request:{result['case_id']}".encode()).hexdigest()
        result["output_sha256"] = hashlib.sha256(f"completion:{result['case_id']}".encode()).hexdigest()
        claims = {
            "attestation_type": "signal-desk.target-response",
            "attestation_version": 2 if wrong_version else protocol_version,
            "iss": "unexpected-target" if wrong_target else target_id,
            "sub": "unexpected-target" if wrong_target else target_id,
            "aud": f"signal-desk-target-response-v{protocol_version}",
            "iat": issued_at, "exp": issued_at - 1 if expired else issued_at + 120,
            "challenge": report["target_challenge"],
            "case_id": result["case_id"], "request_sha256": result["request_sha256"],
            "completion_sha256": ("0" * 64 if tamper_completion else result["output_sha256"]),
            "run_ref": "task-eval-run:replay" if replay_run else run["id"],
            "target_origin": "https://wrong.test" if wrong_origin else origin,
            "model_id": "wrong-model" if wrong_model else model_id,
        }
        if protocol_version == 2:
            claims.update(manifest)
            if wrong_manifest:
                claims["model_artifact_sha256"] = "4" * 64
        elif protocol_version == 3:
            fallback = int(result["case_id"].rsplit("-", 1)[-1]) % 2 == 0
            claims.update({
                "router_id": "wrong-model" if wrong_model else model_id,
                "route_plan_sha256": ("7" if route_plan_drift and fallback else "4") * 64,
                "selected_candidate_id": "candidate-fallback" if fallback else "candidate-primary",
                "model_id": "alternate-model" if fallback else model_id,
                "model_artifact_sha256": "5" * 64 if fallback else manifest["model_artifact_sha256"],
                "runtime_build_sha256": manifest["runtime_build_sha256"],
                "model_manifest_sha256": manifest["model_manifest_sha256"],
            })
            if wrong_manifest:
                claims["model_artifact_sha256"] = "6" * 64
        if tamper_request:
            claims["request_sha256"] = "0" * 64
        selected_kid = second_kid if overlap_keys and int(result["case_id"].rsplit("-", 1)[-1]) % 2 else kid
        selected_private_pem = second_private_pem if selected_kid == second_kid else private_pem
        if malformed_token:
            result["target_attestation"] = "not.a.valid.jwt"
        elif wrong_algorithm:
            result["target_attestation"] = jwt.encode(
                claims, "attacker-controlled-secret-is-over-32-bytes", algorithm="HS256",
                headers={"kid": selected_kid},
            )
        else:
            result["target_attestation"] = jwt.encode(
                claims, selected_private_pem, algorithm="RS256",
                headers={"kid": "unknown-target-kid" if unknown_key else selected_kid},
            )
            if bad_signature:
                token = result["target_attestation"]
                header, body, signature = token.split(".")
                result["target_attestation"] = ".".join((header, body, ("A" if signature[0] != "A" else "B") + signature[1:]))
    if malformed_hash:
        report["results"][0]["request_sha256"] = "not-a-sha256"
    if replay_challenge:
        report["target_challenge"] = "d" * 43
    digest = hashlib.sha256(json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    run["artifacts"][0]["sha256"] = digest
    _attest_roofline_task_report(payload, monkeypatch)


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
    assert client.post(path + "/" + rid + "/gates/pytest/approve").status_code == 403


def test_agent_run_tokens_enforce_tenant_scope_and_separate_reviewer(client, agent_auth):
    path = "/api/v1/departments/runs"
    body = {"blueprint_id": "research-paper-to-mml"}
    assert client.post(path, json=body, headers={"Authorization": ""}).status_code == 401
    assert client.post(path, json=body, headers={"Authorization": "Bearer malformed"}).status_code == 401
    read_only = agent_auth(roles=["operator"], scopes=["agent:read"])
    assert client.post(path, json=body, headers={"Authorization": f"Bearer {read_only}"}).status_code == 403
    wrong_audience = agent_auth(aud="fabricos")
    assert client.post(path, json=body, headers={"Authorization": f"Bearer {wrong_audience}"}).status_code == 401
    wrong_role = agent_auth(roles=["reviewer"], scopes=["agent:run"])
    assert client.post(path, json=body, headers={"Authorization": f"Bearer {wrong_role}"}).status_code == 403

    launched = client.post(path, json=body)
    assert launched.status_code == 201, launched.text
    run_id = launched.json()["id"]
    state = client.get(f"{path}/{run_id}").json()
    assert state["status"] == "halted"
    assert "owner_tenant_id" not in state and "created_by_subject" not in state
    owner_event = next(e for e in state["events"] if e.get("event_type") == "authorization_decision")
    assert owner_event["tenant_id"] == "tenant:test" and owner_event["subject"] == "user:test-operator"

    same_subject_reviewer = agent_auth(roles=["reviewer"], scopes=["agent:approve"])
    assert client.post(
        f"{path}/{run_id}/gates/meaning_review/approve",
        headers={"Authorization": f"Bearer {same_subject_reviewer}"},
    ).status_code == 403

    other_tenant_token = agent_auth(subject="user:other", tenant="tenant:other")
    with TestClient(app, headers={"Authorization": f"Bearer {other_tenant_token}"}) as other_tenant:
        assert other_tenant.get(f"{path}/{run_id}").status_code == 404
        assert other_tenant.get(f"{path}/{run_id}/stream").status_code == 404
        assert other_tenant.post(f"{path}/{run_id}/replay").status_code == 404
        assert other_tenant.post(f"{path}/{run_id}/gates/meaning_review/approve").status_code == 404
        assert other_tenant.get("/api/v1/departments/telemetry").json()["runs_count"] == 0

    reviewer_token = agent_auth(subject="user:reviewer", roles=["reviewer"], scopes=["agent:approve"])
    approved = client.post(
        f"{path}/{run_id}/gates/meaning_review/approve",
        headers={"Authorization": f"Bearer {reviewer_token}"},
    )
    assert approved.status_code == 200, approved.text
    final_state = client.get(f"{path}/{run_id}").json()
    approval_event = next(e for e in final_state["events"] if e.get("authorized_by") == "user:reviewer")
    assert approval_event["authorized_tenant_id"] == "tenant:test"


def test_agent_run_operations_fail_closed_in_production_profile(client, monkeypatch):
    monkeypatch.setenv("PLATFORM_ENVIRONMENT", "production")
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "research-paper-to-mml"})
    assert response.status_code == 503


def test_human_gate(client, agent_auth):
    path = "/api/v1/departments/runs"
    rid = client.post(path, json={"blueprint_id": "research-paper-to-mml"}).json()["id"]
    url = path + "/" + rid
    state = client.get(url).json()
    assert state["status"] == "halted" and state["nodes"][-1]["status"] == "pending"
    reviewer = agent_auth(subject="user:human-reviewer", roles=["reviewer"], scopes=["agent:approve"])
    assert client.post(url + "/gates/meaning_review/approve", headers={"Authorization": f"Bearer {reviewer}"}).status_code == 200
    assert client.get(url).json()["status"] == "completed"


def test_failed_verifier_exhausts_local_retries(client, monkeypatch):
    from app.services import agent_dag as agents

    original = agents.produce

    def fail(db, role, prior, **kwargs):
        if role == "implement":
            raise ValueError("Invalid artifact")
        return original(db, role, prior, **kwargs)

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
        "json_schema", "content_hashes", "resource_bounds", "safety_policy", "content_hashes", "resource_bounds", "json_schema"
    ]
    summary = run["nodes"][-1]["output_json"]
    assert summary["plan_review_state"] == "verifiers_passed_pending_human_decision"
    assert summary["claims_allowed"] is False
    assert summary["execution_authorized"] is False
    budget = run["events"][0]["budget"]
    assert budget["max_verifier_steps"] == 5
    assert budget["provider_calls"] == budget["external_writes"] == 0
    assert budget["max_node_retries_per_node"] == 0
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
    assert execution_plan["extensions"]["agentos"] == {
        "maximum_retries_per_node": 0,
        "retry_policy": "fail_fast_on_immutable_input_verifier_failure",
    }
    budgets = {item["resource"]: item for item in execution_plan["budgets"]}
    assert budgets["verifier_steps"]["value"] == 5
    assert budgets["wall_time"]["value"] == 10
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


def test_roofline_plan_review_independently_verifies_operator_task_report(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="operator_import",
    )
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "completed"
    summary = run["nodes"][-1]["output_json"]
    assert summary["task_evaluation_verifier"]["status"] == "verified"
    assert summary["task_evaluation_verifier"]["report_origin"] == "operator_import"
    assert summary["task_evaluation_verifier"]["report_origin_verified"] is False
    assert summary["task_evaluation_verifier"]["quality_passed"] is True
    assert summary["verifier_results"]["task_quality"]["status"] == "passed"
    records = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    experiment, receipt = records["ExperimentRun"], records["DecisionReceipt"]
    task_quality = next(item for item in experiment["observations"] if item["metric"] == "task_quality")
    assert task_quality["value"] == 0.9 and task_quality["evidence_class"] == "operator_supplied", json.dumps({"nodes": run["nodes"][-3:], "experiment": experiment}, indent=2)
    latency = next(item for item in experiment["observations"] if item["metric"] == "evaluator_client_round_trip_p95")
    assert latency["value"] == 9.55 and latency["evidence_class"] == "operator_supplied"
    verified_latency = summary["task_evaluation_verifier"]["client_latency_summary"]
    assert verified_latency["source_evidence_class"] == "operator_supplied" and verified_latency["scope"].endswith("target-internal TTFT/TPOT.")
    assert experiment["extensions"]["agentos"]["target_identity_verified"] is False
    assert receipt["decision"] == "hold" and receipt["gate_status"] == "human_review_required"
    assert receipt["claims_allowed"] is False


def test_roofline_plan_review_records_declared_runtime_origin_without_verifying_it(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "completed"
    verifier = run["nodes"][-1]["output_json"]["task_evaluation_verifier"]
    assert verifier["status"] == "verified"
    assert verifier["report_origin"] == "rooflineos_task_evaluator"
    assert verifier["report_origin_verified"] is False
    records = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    experiment = records["ExperimentRun"]
    assert experiment["extensions"]["agentos"]["declared_task_report_origin"] == "rooflineos_task_evaluator"
    assert experiment["extensions"]["agentos"]["task_report_origin_verified"] is False
    task_quality = next(item for item in experiment["observations"] if item["metric"] == "task_quality")
    latency = next(item for item in experiment["observations"] if item["metric"] == "evaluator_client_round_trip_p95")
    assert task_quality["evidence_class"] == "operator_supplied"
    assert latency["evidence_class"] == "operator_supplied"
    assert verifier["client_latency_summary"]["source_evidence_class"] == "measured"
    assert verifier["client_latency_summary"]["evidence_class"] == "operator_supplied"


def test_roofline_plan_review_verifies_signed_report_origin_without_promoting_quality(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_roofline_task_report(payload, monkeypatch)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "completed"
    summary = run["nodes"][-1]["output_json"]
    verifier = summary["task_evaluation_verifier"]
    assert verifier["report_origin_verified"] is True
    assert verifier["target_endpoint_attestation"]["verified"] is False
    assert verifier["target_identity_verified"] is False
    assert verifier["evidence_class"] == "operator_supplied"
    experiment = next(item["contract"] for item in run["platform_contracts"] if item["contract_type"] == "ExperimentRun")
    assert experiment["extensions"]["agentos"]["task_report_origin_verified"] is True
    assert experiment["extensions"]["agentos"]["target_identity_verified"] is False
    assert next(item for item in experiment["observations"] if item["metric"] == "task_quality")["evidence_class"] == "operator_supplied"


def test_roofline_plan_review_verifies_separate_target_endpoint_attestations(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_target_responses(payload, monkeypatch)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "completed"
    summary = run["nodes"][-1]["output_json"]
    verifier = summary["task_evaluation_verifier"]
    assert verifier["report_origin_verified"] is True
    assert verifier["target_endpoint_attestation"]["verified"] is True
    assert verifier["target_endpoint_attestation"]["case_count"] == 10
    assert verifier["target_identity_verified"] is False
    assert verifier["evidence_class"] == "operator_supplied"
    records = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    experiment, receipt = records["ExperimentRun"], records["DecisionReceipt"]
    agentos = experiment["extensions"]["agentos"]
    assert agentos["target_endpoint_attested"] is True
    assert agentos["target_identity_verified"] is False
    assert receipt["decision"] == "hold" and receipt["claims_allowed"] is False
    assert next(item for item in experiment["observations"] if item["metric"] == "task_quality")["evidence_class"] == "operator_supplied"


def test_roofline_plan_review_verifies_v2_manifest_claim_without_promoting_identity_or_quality(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_target_responses(payload, monkeypatch, protocol_version=2)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "completed"
    summary = run["nodes"][-1]["output_json"]
    verifier = summary["task_evaluation_verifier"]
    target = verifier["target_endpoint_attestation"]
    assert target["verified"] is True and target["protocol_version"] == 2
    assert target["model_manifest_attestation"]["verified"] is True
    assert verifier["target_identity_verified"] is False
    assert verifier["model_identity_verified"] is False
    assert verifier["hardware_attested"] is False
    assert verifier["evidence_class"] == "operator_supplied"
    records = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    agentos = records["ExperimentRun"]["extensions"]["agentos"]
    assert agentos["model_manifest_attested"] is True
    assert agentos["model_identity_verified"] is False and agentos["hardware_attested"] is False
    assert records["DecisionReceipt"]["decision"] == "hold"
    assert records["DecisionReceipt"]["claims_allowed"] is False


def test_roofline_plan_review_verifies_v3_multi_candidate_route_without_promoting_identity_or_quality(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_target_responses(payload, monkeypatch, protocol_version=3)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "completed", [(node["role"], node.get("gate_log")) for node in run["nodes"]]
    target = run["nodes"][-1]["output_json"]["task_evaluation_verifier"]["target_endpoint_attestation"]
    assert target["verified"] is True and target["protocol_version"] == 3
    assert target["trust_tenant_id"] == "tenant:test"
    assert "authenticated Atlas DepartmentRun tenant" in target["trust_scope"]
    assert target["model_manifest_attestation"]["verified"] is True
    assert len(target["candidate_manifests"]) == 2
    assert target["route_plan_sha256"] == "4" * 64
    receipt = next(item["contract"] for item in run["platform_contracts"] if item["contract_type"] == "DecisionReceipt")
    assert receipt["claims_allowed"] is False and receipt["decision"] == "hold"


def test_roofline_plan_review_halts_when_v3_route_plan_changes_mid_run(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_target_responses(payload, monkeypatch, protocol_version=3, route_plan_drift=True)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert "Target route plan changed during the evaluation run" in integrity["gate_log"]


def test_roofline_plan_review_rejects_target_key_from_another_tenant(client, monkeypatch, agent_auth):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_target_responses(payload, monkeypatch, protocol_version=3)
    other_tenant = agent_auth(subject="user:other-operator", tenant="tenant:other")
    response = client.post(
        "/api/v1/departments/runs",
        json={"blueprint_id": "roofline-plan-review", "input_contract": payload},
        headers={"Authorization": f"Bearer {other_tenant}"},
    )
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}", headers={"Authorization": f"Bearer {other_tenant}"}).json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert "configured tenant and target key policy" in integrity["gate_log"]
    receipt = next(item["contract"] for item in run["platform_contracts"] if item["contract_type"] == "DecisionReceipt")
    assert receipt["decision"] == "hold" and receipt["claims_allowed"] is False


def test_roofline_plan_review_halts_when_v2_manifest_is_not_allowlisted(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_target_responses(payload, monkeypatch, protocol_version=2, wrong_manifest=True)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "not in the configured key allowlist" in integrity["gate_log"]


def test_roofline_plan_review_accepts_target_key_overlap_during_rotation(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_target_responses(payload, monkeypatch, overlap_keys=True)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    verifier = run["nodes"][-1]["output_json"]["task_evaluation_verifier"]["target_endpoint_attestation"]
    assert verifier["verified"] is True
    assert verifier["key_ids"] == ["target-test-k1", "target-test-k2"]


@pytest.mark.parametrize("target_options, expected_error", [
    ({"tamper_completion": True}, "does not match its report case"),
    ({"tamper_request": True}, "does not match its report case"),
    ({"unknown_key": True}, "key ID is unsupported"),
    ({"wrong_origin": True}, "does not match its report case"),
    ({"wrong_model": True}, "does not match its report case"),
    ({"wrong_target": True}, "signature or claims are invalid"),
    ({"wrong_report_target": True}, "target label must match its ExperimentRun environment"),
    ({"wrong_report_origin": True}, "configured tenant and target key policy"),
    ({"wrong_report_model": True}, "configured tenant and target key policy"),
    ({"expired": True}, "time window is invalid"),
    ({"malformed_token": True}, "token header is invalid"),
    ({"bad_signature": True}, "signature or claims are invalid"),
    ({"wrong_algorithm": True}, "algorithm or key ID is unsupported"),
    ({"malformed_key": True}, "signature or claims are invalid"),
    ({"malformed_hash": True}, "requires request and output SHA-256 values"),
    ({"duplicate_case": True}, "case identifiers must be unique and complete"),
    ({"replay_challenge": True}, "does not match its report case"),
    ({"replay_run": True}, "does not match its report case"),
    ({"wrong_version": True}, "signature or claims are invalid"),
    ({"invalid_key_window": "not_yet_valid"}, "outside the configured target-key validity interval"),
    ({"invalid_key_window": "expired_before_token_expiry"}, "outside the configured target-key validity interval"),
    ({"invalid_key_window": "too_long"}, "Target attestation trust configuration entry is invalid"),
])
def test_roofline_plan_review_halts_on_invalid_target_attestation(client, monkeypatch, target_options, expected_error):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_target_responses(payload, monkeypatch, **target_options)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert expected_error in integrity["gate_log"]


def test_roofline_plan_review_rejects_attestation_for_a_different_report(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_roofline_task_report(payload, monkeypatch, wrong_report_sha256=True)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "does not match the pinned report" in integrity["gate_log"]


def test_roofline_plan_review_rejects_unknown_report_signing_key_id(client, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_roofline_task_report(payload, monkeypatch, wrong_key_id=True)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "key ID is missing or unknown" in integrity["gate_log"]


def test_roofline_plan_review_rejects_disagreeing_declared_report_origin(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    payload["task_evaluation_run"]["extensions"]["rooflineos"]["operator_report"]["report_origin"] = "operator_import"
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "origin disagrees" in integrity["gate_log"]


def test_roofline_plan_review_rejects_self_asserted_verified_origin(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(payload, report_origin="operator_import")
    payload["task_evaluation_run"]["extensions"]["rooflineos"]["report_origin_verified"] = True
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "must remain unverified" in integrity["gate_log"]


def test_roofline_plan_review_rejects_self_asserted_target_identity(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(payload, report_origin="operator_import")
    payload["task_evaluation_run"]["extensions"]["rooflineos"]["operator_report"]["target_identity_verified"] = True
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "cannot self-assert verified target identity" in integrity["gate_log"]


def test_roofline_plan_review_rejects_target_label_conflicting_with_run_environment(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(payload, report_origin="operator_import")
    payload["task_evaluation_run"]["extensions"]["rooflineos"]["operator_report"]["target_id"] = "different-target-label"
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "target label must match" in integrity["gate_log"]


def test_roofline_plan_review_labels_old_reports_without_origin(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(payload)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "completed"
    verifier = run["nodes"][-1]["output_json"]["task_evaluation_verifier"]
    assert verifier["report_origin"] == "legacy_unclassified"
    assert verifier["report_origin_verified"] is False


def test_roofline_plan_review_rejects_latency_summary_that_disagrees_with_cases(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(payload, include_timing=True)
    payload["task_evaluation_run"]["extensions"]["rooflineos"]["operator_report"]["latency_summary"]["p95_ms"] += 1
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "latency summary does not match" in integrity["gate_log"]


def test_roofline_plan_review_records_failed_operator_quality_without_promoting_it(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(payload, passed_cases=5)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    records = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    experiment, receipt = records["ExperimentRun"], records["DecisionReceipt"]
    task_quality = next(item for item in experiment["observations"] if item["metric"] == "task_quality")
    assert task_quality["value"] == 0.5 and task_quality["evidence_class"] == "operator_supplied"
    assert experiment["status"] == "failed"
    assert receipt["decision"] == "hold" and receipt["gate_status"] == "failed"
    assert receipt["claims_allowed"] is False


def test_roofline_plan_review_records_runtime_errors_even_if_score_meets_floor(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(payload, passed_cases=9, case_error=True)
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "passed"
    assert integrity["output_json"]["task_evaluation_verifier"]["quality_passed"] is False
    assert integrity["output_json"]["task_evaluation_verifier"]["evaluation_complete"] is False
    contracts = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    experiment, receipt = contracts["ExperimentRun"], contracts["DecisionReceipt"]
    task_quality = next(item for item in experiment["observations"] if item["metric"] == "task_quality")
    assert task_quality["value"] == 0.9 and task_quality["evidence_class"] == "operator_supplied"
    assert experiment["status"] == "failed"
    assert receipt["decision"] == "hold" and receipt["gate_status"] == "failed"
    assert receipt["claims_allowed"] is False


def test_roofline_plan_review_halts_when_operator_report_hash_is_tampered(client):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(payload)
    payload["task_evaluation_run"]["extensions"]["rooflineos"]["operator_report"]["results"][0]["passed"] = False
    response = client.post("/api/v1/departments/runs", json={"blueprint_id": "roofline-plan-review", "input_contract": payload})
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    assert run["status"] == "halted"
    integrity = next(node for node in run["nodes"] if node["role"] == "verify_task_report_integrity")
    assert integrity["status"] == "escalated"
    assert "artifact pin" in integrity["gate_log"]
    records = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    experiment, receipt = records["ExperimentRun"], records["DecisionReceipt"]
    task_quality = next(item for item in experiment["observations"] if item["metric"] == "task_quality")
    assert task_quality["availability"] == "unavailable" and task_quality["evidence_class"] == "unavailable"
    assert receipt["decision"] == "hold" and receipt["claims_allowed"] is False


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


def _leave_plan_review_interrupted(client, monkeypatch, *, checkpoint=False):
    from app.db.models import DepartmentRun
    from app.services import agent_dag

    if checkpoint:
        real_body = agent_dag._advance_body

        def stop_after_first_checkpoint(run_id, **_kwargs):
            with client.sessions() as db:
                run = db.get(DepartmentRun, run_id)
                first = agent_dag.nodes(db, run_id)[0]
                first.output_json = agent_dag.produce(db, first.role, {"_platform_input": run.recovery_input_json})
                agent_dag.event(db, run, first, "passed", "Artifact verified before simulated process stop")

        monkeypatch.setattr(agent_dag, "_advance_body", stop_after_first_checkpoint)
    else:
        from app.routers import agents as agent_router

        real_advance = agent_router.advance
        monkeypatch.setattr(agent_router, "advance", lambda *_args, **_kwargs: None)
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": _roofline_plan_input(),
    })
    assert response.status_code == 201, response.text
    if checkpoint:
        monkeypatch.setattr(agent_dag, "_advance_body", real_body)
    else:
        monkeypatch.setattr(agent_router, "advance", real_advance)
    return response.json()["id"]


def test_roofline_plan_review_recovers_from_persisted_snapshot_and_replays(client, monkeypatch, agent_auth):
    from app.db.models import DepartmentRun
    from app.db.session import session as db_dependency
    from app.services import agent_dag
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from fastapi.testclient import TestClient
    import app.main as main_module

    run_id = _leave_plan_review_interrupted(client, monkeypatch, checkpoint=True)
    with client.sessions() as db:
        stored = db.get(DepartmentRun, run_id)
        assert stored.status == "running"
        assert stored.recovery_input_json["mission_spec"]["id"]
        stored.worker_lease_token = "worker-lost-after-checkpoint"
        stored.worker_lease_expires_at_epoch = time.time() - 1
        db.commit()
        expected_sha256 = stored.recovery_input_sha256
        assert agent_dag.nodes(db, run_id)[0].status == "passed"

    foreign_tenant = client.post(
        f"/api/v1/departments/runs/{run_id}/recover",
        headers={"Authorization": f"Bearer {agent_auth(tenant='tenant:other')}"},
    )
    assert foreign_tenant.status_code == 404

    previous_engine = client.sessions.kw["bind"]
    restarted_engine = create_engine(str(previous_engine.url), connect_args={"check_same_thread": False})
    restarted_maker = sessionmaker(restarted_engine, expire_on_commit=False)

    def restarted_session():
        with restarted_maker() as db:
            yield db

    previous_engine.dispose()
    monkeypatch.setattr(main_module, "engine", restarted_engine)
    monkeypatch.setattr(main_module, "Session", restarted_maker)
    monkeypatch.setattr(agent_dag, "Session", restarted_maker)
    monkeypatch.setitem(main_module.app.dependency_overrides, db_dependency, restarted_session)
    try:
        with TestClient(main_module.app, headers={"Authorization": f"Bearer {agent_auth()}"}) as restarted:
            before = restarted.get(f"/api/v1/departments/runs/{run_id}").json()
            assert before["status"] == "running"
            assert before["nodes"][0]["status"] == "passed"
            recovered = restarted.post(f"/api/v1/departments/runs/{run_id}/recover")
            assert recovered.status_code == 202, recovered.text
            assert recovered.json()["status"] == "recovery_scheduled"
            assert recovered.json()["input_sha256"] == expected_sha256
            detail = restarted.get(f"/api/v1/departments/runs/{run_id}").json()
            assert detail["status"] == "completed"
            assert "recovery_input_json" not in detail and "worker_lease_token" not in detail
            assert any(entry.get("event_type") == "recovery_requested" for entry in detail["events"])
            records = {item["contract_type"]: item["contract"] for item in detail["platform_contracts"]}
            assert records["DecisionReceipt"]["claims_allowed"] is False
            with restarted_maker() as db:
                stored = db.get(DepartmentRun, run_id)
                assert stored.recovery_input_json is None and stored.recovery_input_sha256 is None
    finally:
        restarted_engine.dispose()


def test_roofline_plan_review_auto_recovers_expired_run_after_startup(client, monkeypatch, agent_auth):
    from app.db.models import DepartmentRun
    from fastapi.testclient import TestClient
    import app.main as main_module

    run_id = _leave_plan_review_interrupted(client, monkeypatch, checkpoint=True)
    with client.sessions() as db:
        stored = db.get(DepartmentRun, run_id)
        stored.worker_lease_token = "worker-lost-before-restart"
        stored.worker_lease_expires_at_epoch = time.time() - 1
        expected_sha256 = stored.recovery_input_sha256
        db.commit()

    monkeypatch.setenv("AGENTOS_PLAN_REVIEW_RECOVERY_INTERVAL_SECONDS", "1")
    with TestClient(main_module.app, headers={"Authorization": f"Bearer {agent_auth()}"}) as restarted:
        deadline = time.monotonic() + 4
        detail = restarted.get(f"/api/v1/departments/runs/{run_id}").json()
        while detail["status"] == "running" and time.monotonic() < deadline:
            time.sleep(0.1)
            detail = restarted.get(f"/api/v1/departments/runs/{run_id}").json()
        assert detail["status"] == "completed"
        recovered = next(event for event in detail["events"] if event.get("event_type") == "automatic_recovery_started")
        assert recovered["actor"] == "system:plan-review-recovery"
        assert recovered["origin"] == "startup_scanner"
        assert recovered["input_sha256"] == expected_sha256
        assert recovered["provider_calls"] == 0
        assert recovered["external_writes"] == 0
        records = {item["contract_type"]: item["contract"] for item in detail["platform_contracts"]}
        assert records["DecisionReceipt"]["claims_allowed"] is False
        assert records["DecisionReceipt"]["decision"] == "hold"
        with client.sessions() as db:
            stored = db.get(DepartmentRun, run_id)
            assert stored.recovery_input_json is None and stored.recovery_input_sha256 is None


def test_roofline_plan_review_recovery_rejects_live_lease_and_tampered_snapshot(client, monkeypatch):
    from app.db.models import DepartmentRun

    run_id = _leave_plan_review_interrupted(client, monkeypatch)
    with client.sessions() as db:
        stored = db.get(DepartmentRun, run_id)
        stored.worker_lease_token = "another-worker"
        stored.worker_lease_expires_at_epoch = time.time() + 60
        db.commit()
    active = client.post(f"/api/v1/departments/runs/{run_id}/recover")
    assert active.status_code == 409
    assert "currently holds" in active.text

    with client.sessions() as db:
        stored = db.get(DepartmentRun, run_id)
        stored.worker_lease_expires_at_epoch = time.time() - 1
        stored.recovery_input_json = {"tampered": True}
        db.commit()
    corrupted = client.post(f"/api/v1/departments/runs/{run_id}/recover")
    assert corrupted.status_code == 409
    assert "integrity check" in corrupted.text


def test_roofline_plan_review_cancellation_is_tenant_scoped_cooperative_and_non_authorizing(
    client, monkeypatch, agent_auth,
):
    from app.db.models import DepartmentRun
    from app.services import agent_dag

    run_id = _leave_plan_review_interrupted(client, monkeypatch, checkpoint=True)
    headers = {"Authorization": f"Bearer {agent_auth()}"}
    foreign = client.post(
        f"/api/v1/departments/runs/{run_id}/cancel",
        headers={"Authorization": f"Bearer {agent_auth(tenant='tenant:other')}"},
    )
    assert foreign.status_code == 404

    real_produce = agent_dag.produce
    requested = False

    def request_cancel_during_node(db, role, prior, **kwargs):
        nonlocal requested
        if role == "verify_plan_provenance" and not requested:
            response = client.post(f"/api/v1/departments/runs/{run_id}/cancel", headers=headers)
            assert response.status_code == 202, response.text
            requested = True
        return real_produce(db, role, prior, **kwargs)

    monkeypatch.setattr(agent_dag, "produce", request_cancel_during_node)
    with client.sessions() as db:
        stored = db.get(DepartmentRun, run_id)
        input_contract = stored.recovery_input_json
    agent_dag.advance(run_id, router_mode="local_replay", input_contract=input_contract)
    assert requested

    detail = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert detail["status"] == "cancelled"
    assert detail["cancellation_requested"] is True
    assert sum(entry.get("event_type") == "cancellation_requested" for entry in detail["events"]) == 1
    assert sum(entry.get("event_type") == "cancellation_observed" for entry in detail["events"]) == 1
    assert detail["nodes"][0]["status"] == "passed"
    assert detail["nodes"][1]["status"] == "passed"
    assert all(node["status"] == "skipped" for node in detail["nodes"][2:])
    contracts = {entry["contract_type"]: entry["contract"] for entry in detail["platform_contracts"]}
    assert contracts["ExperimentRun"]["status"] == "aborted"
    assert contracts["DecisionReceipt"]["decision"] == "hold"
    assert contracts["DecisionReceipt"]["gate_status"] == "incomplete"
    assert contracts["DecisionReceipt"]["claims_allowed"] is False
    assert contracts["DecisionReceipt"]["extensions"]["agentos"]["execution_authorized"] is False
    telemetry = client.get("/api/v1/departments/telemetry").json()
    assert telemetry["cancelled_runs"] == 1
    settled = client.get(f"/api/v1/departments/runs/{run_id}/stream").text
    assert "event: settled" in settled
    assert "data: cancelled" in settled

    repeated = client.post(f"/api/v1/departments/runs/{run_id}/cancel", headers=headers)
    assert repeated.status_code == 409
    assert "running" in repeated.text


def test_roofline_plan_review_persisted_cancel_request_is_visible_before_worker_acknowledges(
    client, monkeypatch, agent_auth,
):
    from app.db.models import DepartmentRun
    from app.services import agent_dag

    run_id = _leave_plan_review_interrupted(client, monkeypatch, checkpoint=True)
    headers = {"Authorization": f"Bearer {agent_auth()}"}
    requested = client.post(f"/api/v1/departments/runs/{run_id}/cancel", headers=headers)
    assert requested.status_code == 202
    detail = client.get(f"/api/v1/departments/runs/{run_id}", headers=headers).json()
    assert detail["status"] == "running"
    assert detail["cancellation_requested"] is True
    audit = next(event for event in detail["events"] if event.get("event_type") == "cancellation_requested")
    assert audit["requested_by_subject"]
    assert audit["requested_for_tenant"] == "tenant:test"
    assert audit["requested_at_epoch"] is not None

    with client.sessions() as db:
        input_contract = db.get(DepartmentRun, run_id).recovery_input_json
    agent_dag.advance(run_id, router_mode="local_replay", input_contract=input_contract)
    completed = client.get(f"/api/v1/departments/runs/{run_id}", headers=headers).json()
    assert completed["status"] == "cancelled"
    assert sum(event.get("event_type") == "cancellation_requested" for event in completed["events"]) == 1


def test_roofline_plan_review_cancellation_wins_race_with_completion(client, monkeypatch, agent_auth):
    from app.db.models import DepartmentRun
    from app.services import agent_dag

    run_id = _leave_plan_review_interrupted(client, monkeypatch, checkpoint=True)
    real_produce = agent_dag.produce
    requested = False

    def request_cancel_during_final_node(db, role, prior, **kwargs):
        nonlocal requested
        if role == "record_plan_verification" and not requested:
            response = client.post(
                f"/api/v1/departments/runs/{run_id}/cancel",
                headers={"Authorization": f"Bearer {agent_auth()}"},
            )
            assert response.status_code == 202, response.text
            requested = True
        return real_produce(db, role, prior, **kwargs)

    monkeypatch.setattr(agent_dag, "produce", request_cancel_during_final_node)
    with client.sessions() as db:
        input_contract = db.get(DepartmentRun, run_id).recovery_input_json
    agent_dag.advance(run_id, router_mode="local_replay", input_contract=input_contract)
    assert requested

    detail = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert detail["status"] == "cancelled"
    assert all(node["status"] == "passed" for node in detail["nodes"])
    contracts = {entry["contract_type"]: entry["contract"] for entry in detail["platform_contracts"]}
    assert contracts["ExperimentRun"]["status"] == "aborted"
    assert contracts["DecisionReceipt"]["decision"] == "hold"
    assert contracts["DecisionReceipt"]["claims_allowed"] is False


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
    assert run["nodes"][6]["status"] == "skipped"
    assert any(event.get("status") == "skipped" for event in run["events"])
    budget_contracts = {c["contract_type"]: c["contract"] for c in run["platform_contracts"]}
    execution_budgets = {item["resource"]: item for item in budget_contracts["ExecutionPlan"]["budgets"]}
    assert execution_budgets["verifier_steps"]["value"] == 4
    assert budget_contracts["ExperimentRun"]["status"] == "escalated"
    assert budget_contracts["DecisionReceipt"]["gate_status"] == "incomplete"

    too_large = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review", "input_contract": {"padding": "x" * (1024 * 1024)},
    })
    assert too_large.status_code == 413


def test_roofline_plan_review_fails_fast_on_deterministic_verifier_error(client):
    response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review",
        "input_contract": _roofline_plan_input(),
        "inject_failure_on_node": "verify_plan_bounds",
    })
    assert response.status_code == 201, response.text
    run = client.get(f"/api/v1/departments/runs/{response.json()['id']}").json()
    failed_node = next(node for node in run["nodes"] if node["role"] == "verify_plan_bounds")
    assert run["status"] == "halted"
    assert failed_node["status"] == "escalated"
    assert failed_node["retries"] == 0
    assert not any(event.get("status") == "retrying" and event.get("node_id") == failed_node["id"] for event in run["events"])
    contracts = {item["contract_type"]: item["contract"] for item in run["platform_contracts"]}
    assert contracts["ExperimentRun"]["status"] == "failed"
    assert contracts["DecisionReceipt"]["gate_status"] == "failed"
    assert contracts["DecisionReceipt"]["claims_allowed"] is False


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
    assert run["nodes"][1]["output_json"]["extraction"]["provider_calls"] == 1
    assert [event for event in run["events"] if event.get("event_type") == "provider_call_attempt"] == [{
        "event_type": "provider_call_attempt",
        "attempt": 1,
        "budget": 1,
        "budget_mode": "bounded_explicit_source_only",
    }]


def test_external_provider_run_halts_when_operator_budget_is_exhausted(client, monkeypatch):
    from app.services import agent_dag

    class ExhaustingRouter:
        def route_extraction(self, **kwargs):
            kwargs["before_provider_call"]()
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
    assert "budget exhausted" in run["nodes"][1]["gate_log"].lower()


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


def test_atlas_feedback_proposal_is_held_immutable_and_tenant_scoped(client, agent_auth, monkeypatch):
    payload = _roofline_plan_input()
    payload["task_evaluation_run"] = _operator_task_evaluation_run(
        payload, include_timing=True, report_origin="rooflineos_task_evaluator",
    )
    _attest_roofline_task_report(payload, monkeypatch)
    launched = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review",
        "input_contract": payload,
        "max_verifier_steps": 7,
    })
    assert launched.status_code == 201, launched.text
    run_id = launched.json()["id"]
    run = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert run["status"] == "completed"
    receipt = next(item["contract"] for item in run["platform_contracts"] if item["contract_type"] == "DecisionReceipt")
    assert receipt["decision"] == "hold" and receipt["claims_allowed"] is False

    path = f"/api/v1/platform/feedback/runs/{run_id}/proposals"
    read_only = agent_auth(roles=["operator"], scopes=["atlas:feedback:read"])
    assert client.post(path, headers={"Authorization": f"Bearer {read_only}"}).status_code == 403

    service_subject = "service:rooflineos-feedback-test"
    monkeypatch.setenv("PLATFORM_AUTH_SERVICE_POLICIES_JSON", json.dumps({
        service_subject: {
            "roles": ["agent_service"],
            "scopes": ["atlas:feedback:propose", "atlas:feedback:read"],
        },
    }))
    service_token = agent_auth(
        subject=service_subject,
        roles=["reviewer", "agent_service"],
        scopes=["atlas:feedback:propose", "atlas:feedback:read"],
    )
    headers = {"Authorization": f"Bearer {service_token}"}
    created = client.post(path, headers=headers)
    assert created.status_code == 201, created.text
    view = created.json()
    proposal = view["proposal"]
    assert proposal["status"] == "draft_awaiting_meaning_review"
    assert proposal["review_required"] is True and proposal["reviewed_by"] is None
    assert proposal["claims_allowed"] is False and proposal["atlas_promotion_authorized"] is False
    assert proposal["source"]["agentos_run_id"] == run_id
    assert proposal["source"]["contracts"]["DecisionReceipt"]["sha256"]
    assert proposal["source"]["source_refs"][0]["source_ref"]
    assert proposal["source"]["source_refs"][0]["source_sha256"]
    assert proposal["task_quality"]["evidence_class"] == "operator_supplied"
    import jsonschema
    proposal_schema = json.loads((Path(__file__).resolve().parents[3] / "contracts/platform/v1/atlas-feedback-proposal.schema.json").read_text())
    jsonschema.validate(proposal, proposal_schema)
    repeated = client.post(path, headers=headers)
    assert repeated.status_code == 201 and repeated.json() == view

    read_token = agent_auth(
        subject=service_subject,
        roles=["agent_service"],
        scopes=["atlas:feedback:read"],
    )
    read_headers = {"Authorization": f"Bearer {read_token}"}
    fetched = client.get(
        f"/api/v1/platform/feedback/proposals/{view['id']}", headers=read_headers,
    )
    assert fetched.status_code == 200 and fetched.json() == view

    curator = agent_auth(
        subject="user:atlas-feedback-curator", roles=["atlas_curator"],
        scopes=["atlas:feedback:review:read", "atlas:feedback:review:record"],
    )
    curator_headers = {"Authorization": f"Bearer {curator}"}
    queue = client.get("/api/v1/platform/feedback/proposals", headers=curator_headers)
    assert queue.status_code == 200, queue.text
    assert len(queue.json()) == 1
    assert queue.json()[0]["proposal"]["id"] == view["id"]
    assert queue.json()[0]["review"] is None
    review_url = f"/api/v1/platform/feedback/proposals/{view['id']}/reviews"
    stale = client.post(review_url, headers=curator_headers, json={
        "decision": "accept", "rationale": "Reviewed source evidence", "proposal_sha256": "0" * 64,
    })
    assert stale.status_code == 409
    reviewed = client.post(review_url, headers=curator_headers, json={
        "decision": "accept", "rationale": "Reviewed the pinned evidence and held receipt.",
        "proposal_sha256": view["proposal_sha256"],
    })
    assert reviewed.status_code == 201, reviewed.text
    assert reviewed.json()["review"]["reviewed_by"] == "user:atlas-feedback-curator"
    assert reviewed.json()["review"]["decision"] == "accept"
    assert reviewed.json()["review"]["claims_allowed"] is False
    assert reviewed.json()["review"]["atlas_promotion_authorized"] is False
    assert reviewed.json()["proposal"] == view
    repeated_review = client.post(review_url, headers=curator_headers, json={
        "decision": "reject", "rationale": "Attempt to replace immutable decision.",
        "proposal_sha256": view["proposal_sha256"],
    })
    assert repeated_review.status_code == 409
    reviewed_queue = client.get("/api/v1/platform/feedback/proposals", headers=curator_headers)
    assert reviewed_queue.status_code == 200
    assert reviewed_queue.json()[0]["review"]["decision"] == "accept"

    monkeypatch.setenv("PLATFORM_ENVIRONMENT", "production")
    monkeypatch.setenv("PLATFORM_AUTH_PUBLIC_ORIGIN", "https://atlas.example")
    monkeypatch.setenv("PLATFORM_AUTH_CSRF_SECRET", "test-secret-" + "x" * 40)
    session_token = agent_auth(
        subject="user:cookie-curator", roles=["atlas_curator"],
        scopes=["atlas:feedback:review:read", "atlas:feedback:review:record"],
    )
    client.cookies.set("atlas_curator_session", session_token)
    session_queue = client.get("/api/v1/platform/feedback/proposals")
    assert session_queue.status_code == 200, session_queue.text
    csrf_response = client.get("/api/v1/platform/feedback/session/csrf")
    assert csrf_response.status_code == 200, csrf_response.text
    origin_headers = {"Origin": "https://atlas.example"}
    no_csrf = client.post(review_url, json={
        "decision": "reject", "rationale": "Cookie writes require CSRF protection.",
        "proposal_sha256": view["proposal_sha256"],
    }, headers=origin_headers)
    assert no_csrf.status_code == 403
    wrong_origin = client.post(review_url, json={
        "decision": "reject", "rationale": "Wrong origin must fail.",
        "proposal_sha256": view["proposal_sha256"],
    }, headers={**origin_headers, "Origin": "https://attacker.example", "X-CSRF-Token": csrf_response.json()["csrf_token"]})
    assert wrong_origin.status_code == 403
    valid_cookie_auth = client.post(review_url, json={
        "decision": "reject", "rationale": "A valid cookie session reaches the immutable review guard.",
        "proposal_sha256": view["proposal_sha256"],
    }, headers={**origin_headers, "X-CSRF-Token": csrf_response.json()["csrf_token"]})
    assert valid_cookie_auth.status_code == 409
    from app.services.identity import require_principal
    from fastapi import HTTPException
    try:
        require_principal(
            f"Bearer {session_token}", "atlas:feedback:review:read",
            allowed_roles=("atlas_curator",),
        )
    except HTTPException as exc:
        assert exc.status_code == 503
    else:
        raise AssertionError("Production identity must remain disabled on routes without explicit opt-in")
    client.cookies.clear()
    monkeypatch.setenv("PLATFORM_ENVIRONMENT", "test")

    self_curator = agent_auth(
        subject=service_subject, roles=["atlas_curator"],
        scopes=["atlas:feedback:review:record"],
    )
    self_review = client.post(review_url, headers={"Authorization": f"Bearer {self_curator}"}, json={
        "decision": "reject", "rationale": "Submitter cannot review.",
        "proposal_sha256": view["proposal_sha256"],
    })
    assert self_review.status_code == 403

    no_review_scope = agent_auth(
        subject="user:curator-without-review", roles=["atlas_curator"], scopes=["atlas:feedback:read"],
    )
    assert client.get("/api/v1/platform/feedback/proposals", headers={
        "Authorization": f"Bearer {no_review_scope}",
    }).status_code == 403

    other_tenant = agent_auth(
        subject="user:other-curator", tenant="tenant:other",
        roles=["atlas_curator"], scopes=["atlas:feedback:read"],
    )
    hidden = client.get(
        f"/api/v1/platform/feedback/proposals/{view['id']}",
        headers={"Authorization": f"Bearer {other_tenant}"},
    )
    assert hidden.status_code == 404
    other_queue = agent_auth(
        subject="user:other-curator", tenant="tenant:other", roles=["atlas_curator"],
        scopes=["atlas:feedback:review:read"],
    )
    assert client.get("/api/v1/platform/feedback/proposals", headers={
        "Authorization": f"Bearer {other_queue}",
    }).json() == []

    from app.db.models import AtlasFeedbackProposalRecord
    with client.sessions() as db:
        row = db.get(AtlasFeedbackProposalRecord, view["id"])
        row.proposal_json = {**row.proposal_json, "claims_allowed": True}
        try:
            db.commit()
        except ValueError as exc:
            assert "append-only" in str(exc)
            db.rollback()
        else:
            raise AssertionError("ORM update unexpectedly changed an append-only Atlas proposal")
    from app.db.models import AtlasFeedbackReviewRecord
    with client.sessions() as db:
        row = db.query(AtlasFeedbackReviewRecord).filter_by(proposal_id=view["id"]).one()
        row.rationale = "mutated"
        try:
            db.commit()
        except ValueError as exc:
            assert "append-only" in str(exc)
            db.rollback()
        else:
            raise AssertionError("ORM update unexpectedly changed an append-only Atlas review")
