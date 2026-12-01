#!/usr/bin/env python3
"""Lab 05: Critical Slowing Down (Lag-1 Autocorrelation) Before Agent Herd Lock-In."""
from __future__ import annotations
import random

def _lag1_autocorr(xs: list[float]) -> float:
    n = len(xs) - 1
    mean = sum(xs) / len(xs)
    num = sum((xs[i] - mean) * (xs[i + 1] - mean) for i in range(n))
    den = sum((x - mean) ** 2 for x in xs) or 1e-9
    return round(num / den, 3)

def simulate() -> dict:
    rng = random.Random(505)
    def run_ar1(coupling: float) -> list[float]:
        x, out = 0.0, []
        for _ in range(300):
            x = coupling * x + rng.gauss(0.0, 0.25)
            out.append(x)
        return out

    low_c = run_ar1(0.25)
    near_crit = run_ar1(0.92)
    ac_low = _lag1_autocorr(low_c)
    ac_crit = _lag1_autocorr(near_crit)
    return {
        "lab_id": "lab05_coupled_agent_cascades",
        "topic": "strategic-agents-markets-and-collective-cascades",
        "fundamental_limit": "incentive_or_proxy_gap",
        "metrics": {
            "low_coupling_lag1_ac": ac_low,
            "near_critical_lag1_ac": ac_crit,
            "autocorrelation_rise": round(ac_crit - ac_low, 3),
        },
        "takeaway": "As cross-agent imitation coupling approaches the critical threshold, lag-1 autocorrelation climbs steeply, providing an early warning before macroscopic lock-in.",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
