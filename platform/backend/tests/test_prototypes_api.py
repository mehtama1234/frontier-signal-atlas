"""Unit & contract tests for the FastAPI /api/v1/prototypes router handlers."""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def _load_prototypes_router():
    """Load routers/prototypes.py inside backend CI venv or standalone."""
    try:
        import fastapi  # noqa: F401
    except ModuleNotFoundError:
        fake_fa = types.ModuleType("fastapi")

        class _Router:
            def __init__(self, **_kw):
                self.routes = []

            def get(self, path, **_kw):
                def _dec(fn):
                    self.routes.append((path, fn))
                    return fn
                return _dec

        fake_fa.APIRouter = _Router
        fake_fa.Query = lambda default=None, **_kw: default
        sys.modules["fastapi"] = fake_fa

    # Provide lightweight stub for ..db.session.ROOT when running outside backend venv
    pkg_app = types.ModuleType("app")
    pkg_db = types.ModuleType("app.db")
    mod_session = types.ModuleType("app.db.session")
    mod_session.ROOT = ROOT
    pkg_routers = types.ModuleType("app.routers")
    sys.modules.setdefault("app", pkg_app)
    sys.modules.setdefault("app.db", pkg_db)
    sys.modules.setdefault("app.db.session", mod_session)
    sys.modules.setdefault("app.routers", pkg_routers)

    spec = importlib.util.spec_from_file_location(
        "app.routers.prototypes",
        ROOT / "platform" / "backend" / "app" / "routers" / "prototypes.py",
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_all_six_prototype_endpoints():
    mod = _load_prototypes_router()

    listing = mod.list_prototypes()
    assert listing["prototype_count"] == 7
    assert listing["passed"] == 7

    atlas = mod.run_atlas_causal_eval(condition_on_collider=True, small_slice_trials=3, small_slice_successes=1)
    assert atlas["claims_allowed"] is False
    assert atlas["dag_check"]["safe_to_condition"] is False
    assert len(atlas["receipt_sha256"]) == 16

    fabric = mod.run_fabric_roofline(params_b=70.0, bytes_per_param=0.5, gpu_hbm_gb=80.0, gpu_bw_tb_s=3.35, context_len=8192, batch_size=16, spec_accept_rate=0.78)
    assert fabric["plan"]["regime"] == "memory_bound"
    assert fabric["plan"]["throughput_tok_s"] > 500

    agent = mod.run_agent_escrow_cage(max_blast_radius_usd=500.0, sync_cascade_threshold=0.8, simulate_swarm=True)
    assert agent["audit"]["cascade_circuit_breaker_tripped"] is True
    assert agent["audit"]["blocked"] == 5

    wa = mod.run_world_action_mpc(model_drift=0.14, x_target=0.94, use_cbf_shield=True, adaptive_horizon=True)
    assert wa["naive_baseline"]["wall_violations"] > 0
    assert wa["configured_run"]["wall_violations"] == 0

    sci = mod.run_science_discover_law(seed=42)
    assert sci["selected_law"]["candidate"] == "sqrt(L / g)"
    assert sci["ood_error_reduction_factor"] > 100.0
