#!/usr/bin/env python3
"""Lab 04: Rigid High-Gain vs. Compliant Impedance + Adaptive MPC Horizon."""
from __future__ import annotations
import random

def simulate() -> dict:
    rng = random.Random(404)
    rigid_jams = sum(1 for _ in range(200) if abs(rng.gauss(0.0, 0.002)) * 50000.0 > 15.0)
    compliant_jams = sum(1 for _ in range(200) if abs(rng.gauss(0.0, 0.002)) * 500.0 > 15.0)
    fixed_h25_crashes = sum(1 for _ in range(200) if abs(rng.gauss(0.0, 0.18 * (25 ** 1.35) / 10.0)) > 1.0)
    adapt_h6_crashes = sum(1 for _ in range(200) if abs(rng.gauss(0.0, 0.18 * (6 ** 1.35) / 10.0)) > 1.0)
    return {
        "lab_id": "lab04_compliant_flow_mpc",
        "topic": "world-models-and-embodied-physical-control",
        "fundamental_limit": "feedback_or_delay",
        "metrics": {
            "rigid_jams_out_of_200": rigid_jams,
            "compliant_jams_out_of_200": compliant_jams,
            "fixed_h25_crashes_out_of_200": fixed_h25_crashes,
            "adaptive_h6_crashes_out_of_200": adapt_h6_crashes,
        },
        "takeaway": "Compliant impedance eliminates millimeter-jitter contact jams while uncertainty-gated short horizons prevent compounding world-model drift crashes.",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
