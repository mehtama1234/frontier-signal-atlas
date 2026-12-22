#!/usr/bin/env python3
"""AtlasOS Flagship Prototype (Collision Bet: causal-dag-and-partial-pooling-eval-engine).

Real standalone Causal DAG d-separation / collider-trap checker and Hierarchical
Empirical-Bayes Partial-Pooling Evaluator. Prevents teams from conditioning on
colliders (introducing spurious bias) or overfitting small eval slices.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from typing import Any


def detect_collider_traps(
    edges: list[tuple[str, str]],
    treatment: str,
    outcome: str,
    conditioned: list[str],
) -> dict[str, Any]:
    """Identify colliders (X -> Z <- Y) and check whether conditioning opens a biased path."""
    parents: dict[str, set[str]] = defaultdict(set)
    children: dict[str, set[str]] = defaultdict(set)
    nodes: set[str] = set()
    for u, v in edges:
        parents[v].add(u)
        children[u].add(v)
        nodes.add(u)
        nodes.add(v)

    # Ancestors helper
    def ancestors(n: str) -> set[str]:
        seen: set[str] = set()
        stack = list(parents[n])
        while stack:
            cur = stack.pop()
            if cur not in seen:
                seen.add(cur)
                stack.extend(parents[cur])
        return seen

    colliders = sorted(n for n in nodes if len(parents[n]) >= 2)
    cond_set = set(conditioned)
    traps = []
    for c in colliders:
        # Conditioning on a collider or any of its descendants opens the collider path
        desc_conditioned = [z for z in cond_set if z == c or c in ancestors(z)]
        if desc_conditioned:
            traps.append(
                {
                    "collider": c,
                    "parents": sorted(parents[c]),
                    "triggered_by_conditioning_on": sorted(desc_conditioned),
                    "warning": f"Conditioning on {desc_conditioned} opens a non-causal path through collider '{c}'.",
                }
            )
    return {
        "treatment": treatment,
        "outcome": outcome,
        "conditioned": sorted(cond_set),
        "all_colliders": colliders,
        "collider_traps_triggered": traps,
        "safe_to_condition": len(traps) == 0,
    }


def partial_pooling_shrinkage(
    slices: list[dict[str, Any]],
) -> dict[str, Any]:
    """James-Stein / Empirical-Bayes partial pooling across binomial evaluation slices.

    Each slice: {"name": str, "successes": int, "trials": int}
    Shrinks noisy small-n slices toward the grand mean weighted by within-slice variance.
    """
    total_k = sum(s["successes"] for s in slices)
    total_n = sum(s["trials"] for s in slices)
    grand_mean = total_k / max(1, total_n)

    raw_rates = [s["successes"] / max(1, s["trials"]) for s in slices]
    # Between-slice variance estimate (Method of Moments)
    avg_within_var = sum(
        (grand_mean * (1.0 - grand_mean)) / max(1, s["trials"]) for s in slices
    ) / max(1, len(slices))
    observed_var = sum((r - grand_mean) ** 2 for r in raw_rates) / max(1, len(slices))
    tau2 = max(1e-6, observed_var - avg_within_var)

    pooled_rows = []
    raw_spread = max(raw_rates) - min(raw_rates) if raw_rates else 0.0
    pooled_rates = []
    for s, raw in zip(slices, raw_rates):
        n = max(1, s["trials"])
        within_var = (grand_mean * (1.0 - grand_mean)) / n
        weight_data = tau2 / (tau2 + within_var)
        pooled = weight_data * raw + (1.0 - weight_data) * grand_mean
        se = math.sqrt(max(1e-9, (tau2 * within_var) / (tau2 + within_var)))
        pooled_rates.append(pooled)
        pooled_rows.append(
            {
                "slice": s["name"],
                "trials": n,
                "raw_rate": round(raw, 4),
                "pooled_rate": round(pooled, 4),
                "shrinkage_weight": round(1.0 - weight_data, 4),
                "posterior_se": round(se, 4),
            }
        )

    pooled_spread = max(pooled_rates) - min(pooled_rates) if pooled_rates else 0.0
    return {
        "grand_mean": round(grand_mean, 4),
        "estimated_between_slice_var": round(tau2, 6),
        "raw_spread": round(raw_spread, 4),
        "pooled_spread": round(pooled_spread, 4),
        "variance_reduction_pct": round((1.0 - pooled_spread / max(1e-9, raw_spread)) * 100.0, 2),
        "slices": pooled_rows,
    }


def run_demo() -> dict[str, Any]:
    # Classic AI eval collider trap: ModelSkill -> SelectedForReview <- TaskDifficulty
    edges = [
        ("ModelSkill", "SelectedForReview"),
        ("TaskDifficulty", "SelectedForReview"),
        ("ModelSkill", "PassRate"),
        ("TaskDifficulty", "PassRate"),
    ]
    dag_check = detect_collider_traps(edges, "ModelSkill", "PassRate", ["SelectedForReview"])
    slices = [
        {"name": "math_hard", "successes": 4, "trials": 5},
        {"name": "code_unit", "successes": 84, "trials": 100},
        {"name": "tool_safety", "successes": 1, "trials": 3},
        {"name": "long_context", "successes": 37, "trials": 50},
        {"name": "multilingual", "successes": 6, "trials": 8},
    ]
    pooling = partial_pooling_shrinkage(slices)
    return {
        "prototype_id": "atlas_causal_dag_eval_engine",
        "north_star": "atlas-os",
        "bet_slug": "causal-dag-and-partial-pooling-eval-engine",
        "fundamental_limit": "information",
        "dag_check": dag_check,
        "partial_pooling": pooling,
        "status": "PASS" if (not dag_check["safe_to_condition"] and pooling["variance_reduction_pct"] > 10.0) else "FAIL",
        "takeaway": (
            f"Caught {len(dag_check['collider_traps_triggered'])} collider trap(s) and shrunk noisy small-n eval spread "
            f"from {pooling['raw_spread']:.3f} to {pooling['pooled_spread']:.3f} ({pooling['variance_reduction_pct']}% reduction)."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="AtlasOS Causal DAG & Partial-Pooling Eval Engine")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()
    res = run_demo()
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
