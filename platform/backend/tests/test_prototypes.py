"""Pytest suite verifying all 7 standalone Frontier Signal Atlas Platform OS Prototypes."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "prototypes"))

import causal_dag_eval_engine
import horizon_adaptive_mpc_shield
import invariant_equation_discoverer
import roofline_kv_serving_planner
import run_all_prototypes
import verifiable_agent_escrow_cage


def test_atlas_collider_and_pooling():
    res = causal_dag_eval_engine.run_demo()
    assert res["status"] == "PASS"
    assert res["dag_check"]["safe_to_condition"] is False
    assert res["partial_pooling"]["variance_reduction_pct"] > 50.0

    # Conditioning on nothing must be safe
    safe = causal_dag_eval_engine.detect_collider_traps(
        [("A", "C"), ("B", "C")], "A", "B", []
    )
    assert safe["safe_to_condition"] is True


def test_fabric_roofline_int4_vs_fp16():
    res = roofline_kv_serving_planner.run_demo()
    assert res["status"] == "PASS"
    assert res["int4_latency_speedup"] > 3.0
    assert res["batched_throughput_gain"] > 20.0
    assert res["int4_batch1"]["regime"] == "memory_bound"


def test_agent_escrow_cage_and_cascade_breaker():
    res = verifiable_agent_escrow_cage.run_demo()
    assert res["status"] == "PASS"
    assert res["audit"]["allowed"] == 2
    assert res["audit"]["blocked"] == 3

    # Trigger cascade circuit breaker with 4 correlated mutating actions
    swarm = [
        {"id": f"s-{i}", "scope": "market.bid", "action": "sell_all", "mutating": True, "blast_radius_usd": 100, "verifier_passed": True, "escrow_usd": 50}
        for i in range(4)
    ]
    out = verifiable_agent_escrow_cage.evaluate_tool_batch(swarm, allowed_scopes={"market.bid"})
    assert out["cascade_circuit_breaker_tripped"] is True
    assert out["blocked"] == 4


def test_world_action_mpc_cbf_shield_zero_violations():
    res = horizon_adaptive_mpc_shield.run_demo()
    assert res["status"] == "PASS"
    assert res["naive_fixed_horizon"]["wall_violations"] > 0
    assert res["adaptive_cbf_shielded"]["wall_violations"] == 0
    assert res["adaptive_cbf_shielded"]["shield_interventions"] > 0


def test_science_invariant_equation_discoverer():
    res = invariant_equation_discoverer.discover_invariant_law()
    assert res["status"] == "PASS"
    assert res["selected_law"]["candidate"] == "sqrt(L / g)"
    assert abs(res["selected_law"]["fitted_coeff"] - res["true_constant_2pi"]) < 0.05
    assert res["ood_error_reduction_factor"] > 100.0


def test_run_all_prototypes_receipts():
    payload = run_all_prototypes.run_all()
    assert payload["prototype_count"] == 7
    assert payload["passed"] == 7
    assert len(payload["north_stars_covered"]) == 5
    assert payload["claims_allowed"] is False
    for p in payload["prototypes"]:
        assert len(p["receipt_sha256"]) == 16
