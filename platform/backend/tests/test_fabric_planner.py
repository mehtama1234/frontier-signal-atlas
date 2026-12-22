import hashlib
import json

import pytest


def _dominates(a: dict, b: dict) -> bool:
    no_worse = (
        a["total_ms"] <= b["total_ms"]
        and a["tokens_per_sec"] >= b["tokens_per_sec"]
        and a["kv_gb_per_step"] <= b["kv_gb_per_step"]
    )
    strictly_better = (
        a["total_ms"] < b["total_ms"]
        or a["tokens_per_sec"] > b["tokens_per_sec"]
        or a["kv_gb_per_step"] < b["kv_gb_per_step"]
    )
    return no_worse and strictly_better


def test_fabric_plan_sla_filtering_and_fallback(client):
    url = "/api/v1/fabric/plan"

    # Generous SLA: should pass and select fastest SLA-meeting config
    ok = client.post(
        url,
        json={
            "seq_len": 2048,
            "batch_size": 8,
            "output_tokens": 128,
            "ttft_sla_ms": 3000.0,
            "tpot_sla_ms": 50.0,
            "rl_rollout_fraction": 0.25,
            "reward_noise": 0.0,
        },
    )
    assert ok.status_code == 200
    data = ok.json()
    assert data["total_candidates_evaluated"] == 72
    assert data["sla_met"] is True
    assert data["recommended"]["sla_met"] is True
    assert data["sla_passing_count"] > 0
    assert data["recommended"]["ttft_ms"] <= 3000.0
    assert data["recommended"]["tpot_ms"] <= 50.0
    assert data["recommended"]["precision"] in ("bf16", "fp8")
    assert data["recommended"]["kv_compression"] in ("mha", "gqa", "mla")
    assert data["recommended"]["draft_model"] in ("none", "0.5B", "1.5B")

    # Selective SLA: filters out slower configs while keeping faster ones
    selective = client.post(
        url,
        json={
            "seq_len": 2048,
            "batch_size": 8,
            "output_tokens": 128,
            "ttft_sla_ms": 2500.0,
            "tpot_sla_ms": 15.0,
            "rl_rollout_fraction": 0.25,
            "reward_noise": 0.0,
        },
    )
    assert selective.status_code == 200
    sel_data = selective.json()
    assert sel_data["sla_met"] is True
    assert 0 < sel_data["sla_passing_count"] < sel_data["total_candidates_evaluated"]
    assert sel_data["recommended"]["ttft_ms"] <= 2500.0
    assert sel_data["recommended"]["tpot_ms"] <= 15.0

    # Impossible SLA: should fail SLA and fall back to fastest overall config
    tight = client.post(
        url,
        json={
            "seq_len": 2048,
            "batch_size": 8,
            "output_tokens": 128,
            "ttft_sla_ms": 0.01,
            "tpot_sla_ms": 0.01,
            "rl_rollout_fraction": 0.25,
            "reward_noise": 0.0,
        },
    )
    assert tight.status_code == 200
    tight_data = tight.json()
    assert tight_data["sla_met"] is False
    assert tight_data["recommended"]["sla_met"] is False
    assert tight_data["sla_passing_count"] == 0
    assert tight_data["recommended"]["total_ms"] == min(
        c["total_ms"] for c in tight_data["pareto_frontier"]
    )


def test_fabric_plan_pareto_non_dominance(client):
    url = "/api/v1/fabric/plan"
    for batch_size in (8, 512):
        res = client.post(
            url,
            json={
                "seq_len": 2048,
                "batch_size": batch_size,
                "output_tokens": 128,
                "ttft_sla_ms": 1000.0,
                "tpot_sla_ms": 100.0,
            },
        ).json()
        frontier = res["pareto_frontier"]
        assert len(frontier) >= 1
        # Sorted by total_ms ascending
        totals = [c["total_ms"] for c in frontier]
        assert totals == sorted(totals)
        # No point on the frontier dominates any other point on the frontier
        for i, a in enumerate(frontier):
            for j, b in enumerate(frontier):
                if i != j:
                    assert not _dominates(a, b)


def test_fabric_plan_agent_os_context_is_estimate_not_enforced_budget(client):
    url = "/api/v1/fabric/plan"
    clean = client.post(url, json={"reward_noise": 0.0}).json()
    noisy = client.post(url, json={"reward_noise": 0.5}).json()

    assert clean["kl_safe_max_d"] > 0
    assert noisy["kl_safe_max_d"] < clean["kl_safe_max_d"]

    context = clean["agent_os_planning_context"]
    assert clean["telemetry_mode"] == "simulated_physics_kernel"
    assert clean["claims_allowed"] is False
    assert context["purpose"] == "rl_rollout_planning_only"
    assert context["enforceable"] is False
    assert context["throughput_tokens_per_second_estimate"] == clean["recommended"]["tokens_per_sec"]
    assert context["rollout_throughput_tokens_per_second_estimate"] == round(
        clean["recommended"]["tokens_per_sec"] * clean["request"]["rl_rollout_fraction"], 4
    )
    assert set(context["not_a_budget_for"]) == {"provider_tokens", "provider_calls", "wall_time", "spend"}
    assert context["recommended_draft_model"] in ("none", "0.5B", "1.5B")
    assert context["recommended_draft_model"] == clean["recommended"]["draft_model"]
    assert "agent_os_budget" not in clean

    # Validation checks
    assert client.post(url, json={"batch_size": 0}).status_code == 422
    assert client.post(url, json={"ttft_sla_ms": 0}).status_code == 422
    assert client.post(url, json={"rl_rollout_fraction": 1.5}).status_code == 422


def test_fabric_agent_budget_is_explicit_policy_and_hash_pinned(client, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "fabric_agent_budget_hmac_secret", "test-fabric-agent-budget-secret-longer")
    response = client.post("/api/v1/fabric/plan", json={
        "agent_os_budget_policy": {
            "workflow_ref": "research-paper-to-mml",
            "router_mode": "openai_compat",
            "max_provider_calls_per_run": 1,
            "provider_request_timeout_seconds": 2,
            "max_run_wall_time_seconds": 17,
        },
    })
    assert response.status_code == 200
    result = response.json()
    assert result["agent_os_planning_context"]["enforceable"] is False
    offer = result["agent_os_budget"]
    contract = offer["contract"]
    canonical_contract = json.dumps(contract, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    canonical_request = json.dumps(contract["plan_request"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    assert hashlib.sha256(canonical_contract.encode()).hexdigest() == offer["sha256"]
    assert offer["signature"].startswith("hmac-sha256=")
    assert hashlib.sha256(canonical_request.encode()).hexdigest() == contract["plan_request_sha256"]
    assert contract["provider_calls"]["value"] == 1
    assert contract["provider_calls"]["provenance"] == "operator_supplied_policy"
    assert contract["request_limits"]["request_timeout_seconds"] == 2
    assert contract["run_wall_time"]["value"] == 17
    assert contract["run_wall_time"]["provenance"] == "operator_supplied_policy"
    assert contract["derived_from_simulation"] is False
    assert set(contract["unbounded_resources"]) == {"provider_tokens", "total_run_wall_time", "spend"}
    default_offer = client.post("/api/v1/fabric/plan", json={
        "agent_os_budget_policy": {
            "workflow_ref": "research-paper-to-mml",
            "router_mode": "openai_compat",
            "max_provider_calls_per_run": 1,
        },
    }).json()["agent_os_budget"]["contract"]
    assert default_offer["run_wall_time"]["value"] == 120
    assert default_offer["run_wall_time"]["provenance"] == "workflow_policy_default"


def test_fabric_budget_offer_fails_closed_without_signing_secret(client, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "fabric_agent_budget_hmac_secret", None)
    response = client.post("/api/v1/fabric/plan", json={
        "agent_os_budget_policy": {
            "workflow_ref": "research-paper-to-mml",
            "router_mode": "openai_compat",
            "max_provider_calls_per_run": 1,
        },
    })
    assert response.status_code == 503
    monkeypatch.setattr(settings, "fabric_agent_budget_hmac_secret", "short")
    response = client.post("/api/v1/fabric/plan", json={
        "agent_os_budget_policy": {
            "workflow_ref": "research-paper-to-mml",
            "router_mode": "openai_compat",
            "max_provider_calls_per_run": 1,
        },
    })
    assert response.status_code == 503


def test_plan_review_contract_and_agentos_handoff(client):
    missing = client.post(
        "/api/v1/fabric/plan-review-contract",
        json={"theme_id": "missing:theme"},
    )
    assert missing.status_code == 404

    themes = client.get("/api/v1/atlas/themes").json()
    valid_theme_id = None
    for theme in themes:
        bundle_resp = client.get(f"/api/v1/atlas/contracts/evidence-bundles/{theme['id']}")
        if bundle_resp.status_code == 200:
            valid_theme_id = theme["id"]
            break
    assert valid_theme_id is not None

    contract_resp = client.post(
        "/api/v1/fabric/plan-review-contract",
        json={
            "theme_id": valid_theme_id,
            "batch_size": 16,
            "seq_len": 4096,
            "kv_compression": "mla",
            "precision": "fp8",
            "disaggregate": True,
            "eagle3_enabled": True,
            "output_tokens": 128,
            "ttft_sla_ms": 3000.0,
            "tpot_sla_ms": 50.0,
        },
    )
    assert contract_resp.status_code == 200, contract_resp.text
    contract = contract_resp.json()
    assert contract["mission_spec"]["workload"]["profile"]["kv_compression"] == "mla"
    assert contract["plan_bundle"]["selected_candidate_id"] is None
    assert contract["plan_bundle"]["approval_required"] is True
    assert contract["plan_bundle"]["extensions"]["rooflineos"]["claims_allowed"] is False
    assert contract["plan_bundle"]["extensions"]["rooflineos"]["telemetry_mode"] == "simulated_physics_kernel"

    launch_resp = client.post(
        "/api/v1/departments/runs",
        json={
            "blueprint_id": "roofline-plan-review",
            "input_contract": contract,
        },
    )
    assert launch_resp.status_code == 201, launch_resp.text
    run = client.get(f"/api/v1/departments/runs/{launch_resp.json()['id']}").json()
    assert run["status"] == "completed", [n for n in run["nodes"] if n["status"] != "passed"]
    assert run["nodes"][0]["output_json"]["plan_bundle"]["id"] == contract["plan_bundle"]["id"]

    tight_contract = client.post(
        "/api/v1/fabric/plan-review-contract",
        json={
            "theme_id": valid_theme_id,
            "batch_size": 8,
            "seq_len": 2048,
            "kv_compression": "gqa",
            "precision": "bf16",
            "disaggregate": True,
            "eagle3_enabled": True,
            "output_tokens": 128,
            "ttft_sla_ms": 50.0,
            "tpot_sla_ms": 50.0,
        },
    ).json()
    tight_launch = client.post(
        "/api/v1/departments/runs",
        json={"blueprint_id": "roofline-plan-review", "input_contract": tight_contract},
    )
    assert tight_launch.status_code == 201, tight_launch.text
    tight_run = client.get(f"/api/v1/departments/runs/{tight_launch.json()['id']}").json()
    assert tight_run["status"] == "completed", [n for n in tight_run["nodes"] if n["status"] != "passed"]
