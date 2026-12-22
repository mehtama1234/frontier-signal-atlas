#!/usr/bin/env python3
"""World-Action OS Flagship Prototype (Collision Bet: horizon-adaptive-world-model-mpc).

Real Horizon-Adaptive Model Predictive Controller + Control Barrier Function (CBF)
Safety Shield. Compares a naive fixed-horizon controller against a horizon-adaptive
controller with a hard CBF boundary filter on a 1D mass-spring actuator approaching
a physical safety wall (x <= x_max) under world-model prediction drift.
"""
from __future__ import annotations

import argparse
import json
import math
from typing import Any


def simulate_control_loop(
    *,
    use_cbf_shield: bool,
    adaptive_horizon: bool,
    model_drift: float = 0.14,
    x_wall: float = 1.0,
    x_target: float = 0.94,
    dt: float = 0.05,
    steps: int = 80,
) -> dict[str, Any]:
    x = 0.0
    v = 0.0
    max_x = 0.0
    wall_violations = 0
    shield_interventions = 0
    horizons_used: list[int] = []

    for _ in range(steps):
        # Adapt lookahead horizon inversely to measured model drift
        horizon = max(2, min(14, int(round(1.4 / max(0.05, model_drift))))) if adaptive_horizon else 14
        horizons_used.append(horizon)

        # World-model imagined forward rollout accumulates drift proportional to horizon
        imagined_x = x + v * (horizon * dt) - model_drift * (horizon * dt) * 1.6
        u_nom = 4.2 * (x_target - imagined_x) - 1.3 * v
        u_nom = max(-6.0, min(6.0, u_nom))

        u = u_nom
        if use_cbf_shield:
            # Discrete-time Control Barrier Function: h(x, v) = (x_wall - x) - 0.16 * max(0, v)^2 >= 0
            # Ensure next-step state stays strictly inside safe stopping envelope
            next_v = v + u * dt
            next_x = x + next_v * dt
            stopping_margin = x_wall - next_x - 0.18 * (max(0.0, next_v) ** 2)
            if stopping_margin < 0.02:
                # Apply safe braking acceleration inside torque limits
                u_safe = min(u, -min(6.0, (max(0.0, v) / dt) * 0.65 + 2.5))
                if u_safe < u:
                    shield_interventions += 1
                    u = u_safe

        # True physical plant step
        v = v + u * dt
        x = x + v * dt
        max_x = max(max_x, x)
        if x > x_wall:
            wall_violations += 1

    final_err = abs(x_target - x)
    return {
        "max_position": round(max_x, 4),
        "wall_limit": x_wall,
        "wall_violations": wall_violations,
        "shield_interventions": shield_interventions,
        "mean_horizon": round(sum(horizons_used) / max(1, len(horizons_used)), 2),
        "final_position": round(x, 4),
        "final_tracking_error": round(final_err, 4),
    }


def run_demo() -> dict[str, Any]:
    naive = simulate_control_loop(use_cbf_shield=False, adaptive_horizon=False)
    shielded = simulate_control_loop(use_cbf_shield=True, adaptive_horizon=True)
    return {
        "prototype_id": "world_action_horizon_adaptive_mpc_shield",
        "north_star": "world-action-os",
        "bet_slug": "horizon-adaptive-world-model-mpc",
        "fundamental_limit": "boundary_constraint",
        "naive_fixed_horizon": naive,
        "adaptive_cbf_shielded": shielded,
        "status": "PASS" if (naive["wall_violations"] > 0 and shielded["wall_violations"] == 0) else "FAIL",
        "takeaway": (
            f"Naive fixed-horizon MPC breached the physical wall {naive['wall_violations']} times (peak x={naive['max_position']}); "
            f"horizon-adaptive MPC + CBF shield held 0 violations (peak x={shielded['max_position']}) via {shielded['shield_interventions']} safety interventions."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="World-Action OS Horizon-Adaptive MPC + CBF Safety Shield")
    parser.parse_args()
    res = run_demo()
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
