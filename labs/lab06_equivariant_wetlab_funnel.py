#!/usr/bin/env python3
"""Lab 06: Negative-Label Active Learning & Symmetry-Aware Sample Efficiency."""
from __future__ import annotations
import random

def simulate() -> dict:
    rng = random.Random(606)
    base_hits = round(sum(1 for _ in range(500) if rng.random() < 0.15) / 5.0, 1)
    active_hits = round(sum(sum(1 for _ in range(125) if rng.random() < p) for p in (0.20, 0.30, 0.38, 0.44)) / 5.0, 1)
    lift = round(active_hits / max(0.1, base_hits), 2)
    return {
        "lab_id": "lab06_equivariant_wetlab_funnel",
        "topic": "geometry-invariants-and-scientific-discovery",
        "fundamental_limit": "sample_support",
        "metrics": {
            "stability_only_hits_per_100": base_hits,
            "pass_fail_active_hits_per_100": active_hits,
            "physical_hit_lift": lift,
        },
        "takeaway": "Logging failed physical synthesis trials alongside symmetry priors lifts realized physical hits per 100 furnace runs by >2x.",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
