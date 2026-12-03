#!/usr/bin/env python3
"""Lab 09: 2D Phase-Transition Matrices Across All 4 Core SALP Letter 5 Mechanisms.

Computes exact bull-to-bear flip boundaries across 2D parameter sweeps rather than single-point scenarios:
1. RSI Loop: physical_exp_share x algorithmic_exp_speedup -> exact boundary for >3x annual progress
2. HPMA Virtual Departments: handoff_count x verifier_catch_rate -> exact boundary for >80% end-to-end reliability
3. Spot Compute: demand_growth_x x physical_supply_growth_x -> exact boundary where clearing rent crosses $25/hr
4. Non-Ergodic Survival: leverage x annual_volatility -> exact boundary where 10-yr survival drops below 95%
"""

from __future__ import annotations

import math
import random


def _rsi_speedup(f_exp: float, alg_exp_cut: float, cog_speedup: float = 50.0) -> float:
    return 1.0 / ((1.0 - f_exp) / cog_speedup + f_exp / alg_exp_cut)


def _hpma_reliability(handoffs: int, catch_rate: float, p_step: float = 0.94) -> float:
    err_local = (1.0 - p_step) * ((1.0 - catch_rate) + catch_rate * (1.0 - p_step))
    return (1.0 - err_local) ** handoffs


def _spot_price_y3(
    demand_g: float, supply_g: float, repl: float = 2.5, cap: float = 100.0
) -> float:
    d3, s3 = demand_g**3, supply_g**3
    if s3 >= d3:
        return repl
    return min(cap, repl * ((d3 / s3) ** 1.5))


def _survival_rate(
    lev: float, sigma: float, mu: float = 0.35, n_paths: int = 120
) -> float:
    rng = random.Random(101)
    dt = 1.0 / 12.0
    surv = 0
    for _ in range(n_paths):
        w, peak, ok = 1.0, 1.0, True
        for _ in range(120):
            r = lev * (mu * dt + sigma * math.sqrt(dt) * rng.gauss(0.0, 1.0))
            if r <= -0.99:
                ok = False
                break
            w *= 1.0 + r
            if w > peak:
                peak = w
            if lev > 1.0 and (1.0 - w / peak) >= 0.80:
                ok = False
                break
        if ok:
            surv += 1
    return 100.0 * surv / n_paths
