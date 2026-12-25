#!/usr/bin/env python3
"""Zero-GPU Verification Lab: Energy, Grid & Storage Control.

Compares naive threshold battery dispatch vs. look-ahead constrained dispatch
under hard grid transformer/voltage limits and 15-minute ramp delays.
Deterministic, pure Python (zero external GPU or API dependencies).
"""
from __future__ import annotations

import math


def simulate() -> dict:
    # 96 15-minute intervals (24 hours) with solar midday peak & evening demand ramp
    steps = 96
    max_grid_mw = 10.0
    soc_max_mwh = 20.0
    soc_min_mwh = 2.0
    max_rate_mw = 4.0
    dt = 0.25  # 15 min

    # Deterministic net load (MW): evening spike exceeds 10 MW transformer cap
    net_load = []
    for t in range(steps):
        hour = t * dt
        base = 6.5 + 4.8 * math.exp(-((hour - 19.0) ** 2) / 6.0) - 3.6 * math.exp(-((hour - 13.0) ** 2) / 5.0)
        ripple = 0.6 * math.sin(2.0 * math.pi * t / 12.0)
        net_load.append(round(base + ripple, 3))

    # 1. Naive open-loop dispatch (charges midday, discharges fixed block without cap guard)
    soc_naive = 8.0
    violations_naive = 0
    peak_naive = 0.0
    curtailed_naive = 0.0
    for load in net_load:
        # Naive: discharge 1.5 MW whenever load > 8.5, ignore hard cap projection
        cmd = -1.5 if load > 8.5 else (1.5 if load < 5.0 else 0.0)
        if cmd > 0:
            actual = min(cmd, max_rate_mw, (soc_max_mwh - soc_naive) / dt)
        else:
            actual = -min(-cmd, max_rate_mw, (soc_naive - soc_min_mwh) / dt)
        soc_naive += actual * dt
        grid_draw = load + actual
        if grid_draw > max_grid_mw:
            violations_naive += 1
        if grid_draw < 0:
            curtailed_naive += -grid_draw * dt
        peak_naive = max(peak_naive, grid_draw)

    # 2. Constrained look-ahead safety-filter dispatch (pre-charges for evening peak, clamps grid <= 10 MW)
    soc_safe = 8.0
    violations_safe = 0
    peak_safe = 0.0
    curtailed_safe = 0.0
    for idx, load in enumerate(net_load):
        # Look ahead 16 steps (4 hours) to see if an evening overload is coming
        horizon = net_load[idx : min(steps, idx + 16)]
        future_excess_mwh = sum(max(0.0, h - max_grid_mw) * dt for h in horizon)
        needed_soc = min(soc_max_mwh, soc_min_mwh + future_excess_mwh + 2.0)

        if load > max_grid_mw:
            # Hard safety clamp: discharge exact amount to keep transformer <= max_grid_mw
            req_discharge = load - max_grid_mw
            actual = -min(req_discharge, max_rate_mw, (soc_safe - soc_min_mwh) / dt)
        elif soc_safe < needed_soc and load < max_grid_mw - 0.5:
            # Pre-charge within transformer headroom
            headroom = max_grid_mw - 0.5 - load
            actual = min(headroom, max_rate_mw, (needed_soc - soc_safe) / dt)
        else:
            actual = 0.0

        soc_safe += actual * dt
        grid_draw = load + actual
        if grid_draw > max_grid_mw + 1e-6:
            violations_safe += 1
        if grid_draw < 0:
            curtailed_safe += -grid_draw * dt
        peak_safe = max(peak_safe, grid_draw)

    return {
        "lab_id": "lab_sota_energy_grid",
        "vertical": "Energy, Grid & Storage Control",
        "topic": "Hard-capped look-ahead battery dispatch vs. naive threshold dispatch",
        "fundamental_limit": "boundary_constraint",
        "metrics": {
            "transformer_cap_mw": max_grid_mw,
            "naive_cap_violations": violations_naive,
            "safe_cap_violations": violations_safe,
            "naive_peak_mw": round(peak_naive, 2),
            "safe_peak_mw": round(peak_safe, 2),
        },
        "takeaway": (
            f"Naive threshold dispatch violated the 10 MW transformer cap {violations_naive} times "
            f"(peak {peak_naive:.2f} MW), while look-ahead constrained dispatch pre-charged within headroom "
            f"and held violations to {violations_safe} (peak {peak_safe:.2f} MW)."
        ),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
