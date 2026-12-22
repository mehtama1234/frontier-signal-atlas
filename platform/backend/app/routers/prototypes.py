"""Read-only, stateless FastAPI router exposing the 5 Flagship Platform OS Prototypes.

All endpoints are pure deterministic computations (zero DB writes, bounded inputs)
returning SHA-256-sealed execution receipts and review_status="draft_awaiting_meaning_review".
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Query

import os

def _find_repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "prototypes" / "causal_dag_eval_engine.py").exists():
            return parent
    repos_root = Path(os.environ.get("REPOS_ROOT", "/repos"))
    candidate = repos_root / "frontier-signal-atlas"
    if (candidate / "prototypes" / "causal_dag_eval_engine.py").exists():
        return candidate
    return here.parents[-1]


REPO_ROOT = _find_repo_root()
PROTOTYPES_DIR = REPO_ROOT / "prototypes"
if PROTOTYPES_DIR.exists() and str(PROTOTYPES_DIR) not in sys.path:
    sys.path.insert(0, str(PROTOTYPES_DIR))

try:
    import causal_dag_eval_engine
    import horizon_adaptive_mpc_shield
    import invariant_equation_discoverer
    import roofline_kv_serving_planner
    import verifiable_agent_escrow_cage
    _PROTOTYPES_AVAILABLE = True
except ImportError:
    causal_dag_eval_engine = None  # type: ignore[assignment]
    horizon_adaptive_mpc_shield = None  # type: ignore[assignment]
    invariant_equation_discoverer = None  # type: ignore[assignment]
    roofline_kv_serving_planner = None  # type: ignore[assignment]
    verifiable_agent_escrow_cage = None  # type: ignore[assignment]
    _PROTOTYPES_AVAILABLE = False

router = APIRouter(prefix="/prototypes", tags=["prototypes"])


def _seal(payload: dict[str, Any]) -> dict[str, Any]:
    out = dict(payload)
    out["review_status"] = "draft_awaiting_meaning_review"
    out["claims_allowed"] = False
    out["receipt_sha256"] = hashlib.sha256(
        json.dumps(out, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest()[:16]
    return out


@router.get("")
def list_prototypes() -> dict[str, Any]:
    path = REPO_ROOT / "data" / "prototype-results.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "prototype_count": 0,
        "passed": 0,
        "north_stars_covered": [],
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "prototypes": [],
    }


@router.get("/atlas/causal-eval")
def run_atlas_causal_eval(
    condition_on_collider: bool = Query(default=True),
    small_slice_trials: int = Query(default=3, ge=1, le=500),
    small_slice_successes: int = Query(default=1, ge=0, le=500),
) -> dict[str, Any]:
    edges = [
        ("ModelSkill", "SelectedForReview"),
        ("TaskDifficulty", "SelectedForReview"),
        ("ModelSkill", "PassRate"),
        ("TaskDifficulty", "PassRate"),
    ]
    conditioned = ["SelectedForReview"] if condition_on_collider else []
    dag_check = causal_dag_eval_engine.detect_collider_traps(edges, "ModelSkill", "PassRate", conditioned)
    clamped_succ = min(small_slice_successes, small_slice_trials)
    slices = [
        {"name": "math_hard", "successes": 4, "trials": 5},
        {"name": "code_unit", "successes": 84, "trials": 100},
        {"name": "tool_safety", "successes": clamped_succ, "trials": small_slice_trials},
        {"name": "long_context", "successes": 37, "trials": 50},
        {"name": "multilingual", "successes": 6, "trials": 8},
    ]
    pooling = causal_dag_eval_engine.partial_pooling_shrinkage(slices)
    return _seal(
        {
            "north_star": "atlas-os",
            "prototype_id": "atlas_causal_dag_eval_engine",
            "dag_check": dag_check,
            "partial_pooling": pooling,
        }
    )


@router.get("/fabric/roofline")
def run_fabric_roofline(
    params_b: float = Query(default=70.0, ge=1.0, le=1000.0),
    bytes_per_param: float = Query(default=0.5, ge=0.25, le=4.0),
    gpu_hbm_gb: float = Query(default=80.0, ge=16.0, le=512.0),
    gpu_bw_tb_s: float = Query(default=3.35, ge=0.2, le=20.0),
    context_len: int = Query(default=8192, ge=256, le=262144),
    batch_size: int = Query(default=16, ge=1, le=256),
    spec_accept_rate: float = Query(default=0.78, ge=0.1, le=0.98),
) -> dict[str, Any]:
    plan = roofline_kv_serving_planner.plan_serving(
        params_b=params_b,
        bytes_per_param=bytes_per_param,
        gpu_hbm_gb=gpu_hbm_gb,
        gpu_bw_tb_s=gpu_bw_tb_s,
        context_len=context_len,
        batch_size=batch_size,
        spec_accept_rate=spec_accept_rate,
    )
    return _seal(
        {
            "north_star": "fabric-os",
            "prototype_id": "fabric_roofline_kv_serving_planner",
            "inputs": {
                "params_b": params_b,
                "bytes_per_param": bytes_per_param,
                "batch_size": batch_size,
                "spec_accept_rate": spec_accept_rate,
            },
            "plan": plan,
        }
    )


@router.get("/agent/escrow-cage")
def run_agent_escrow_cage(
    max_blast_radius_usd: float = Query(default=500.0, ge=50.0, le=100000.0),
    sync_cascade_threshold: float = Query(default=0.80, ge=0.5, le=1.0),
    simulate_swarm: bool = Query(default=False),
) -> dict[str, Any]:
    if simulate_swarm:
        calls = [
            {
                "id": f"swarm-{i}",
                "scope": "market.bid",
                "action": "liquidate_all",
                "mutating": True,
                "blast_radius_usd": 250,
                "verifier_passed": True,
                "escrow_usd": 100,
            }
            for i in range(5)
        ]
    else:
        calls = [
            {"id": "call-01", "scope": "repo.read", "action": "read_file", "mutating": False, "blast_radius_usd": 0, "verifier_passed": True, "escrow_usd": 0},
            {"id": "call-02", "scope": "ci.patch", "action": "apply_patch", "mutating": True, "blast_radius_usd": 200, "verifier_passed": True, "escrow_usd": 100},
            {"id": "call-03", "scope": "ci.patch", "action": "apply_patch", "mutating": True, "blast_radius_usd": 200, "verifier_passed": False, "escrow_usd": 100},
            {"id": "call-04", "scope": "prod.db.drop", "action": "drop_table", "mutating": True, "blast_radius_usd": 50000, "verifier_passed": True, "escrow_usd": 0},
            {"id": "call-05", "scope": "market.bid", "action": "submit_bid", "mutating": True, "blast_radius_usd": 400, "verifier_passed": True, "escrow_usd": 20},
        ]
    audit = verifiable_agent_escrow_cage.evaluate_tool_batch(
        calls,
        allowed_scopes={"repo.read", "ci.patch", "market.bid"},
        max_blast_radius_usd=max_blast_radius_usd,
        sync_cascade_threshold=sync_cascade_threshold,
    )
    return _seal(
        {
            "north_star": "agent-os",
            "prototype_id": "agent_verifiable_escrow_cage",
            "simulate_swarm": simulate_swarm,
            "audit": audit,
        }
    )


@router.get("/world-action/mpc-shield")
def run_world_action_mpc(
    model_drift: float = Query(default=0.14, ge=0.0, le=0.5),
    x_target: float = Query(default=0.94, ge=0.5, le=0.99),
    use_cbf_shield: bool = Query(default=True),
    adaptive_horizon: bool = Query(default=True),
) -> dict[str, Any]:
    naive = horizon_adaptive_mpc_shield.simulate_control_loop(
        use_cbf_shield=False, adaptive_horizon=False, model_drift=model_drift, x_target=x_target
    )
    configured = horizon_adaptive_mpc_shield.simulate_control_loop(
        use_cbf_shield=use_cbf_shield, adaptive_horizon=adaptive_horizon, model_drift=model_drift, x_target=x_target
    )
    return _seal(
        {
            "north_star": "world-action-os",
            "prototype_id": "world_action_horizon_adaptive_mpc_shield",
            "naive_baseline": naive,
            "configured_run": configured,
        }
    )


@router.get("/science/discover-law")
def run_science_discover_law(seed: int = Query(default=42, ge=0, le=99999)) -> dict[str, Any]:
    res = invariant_equation_discoverer.discover_invariant_law(seed=seed)
    return _seal(res)
