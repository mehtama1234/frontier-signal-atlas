#!/usr/bin/env python3
"""Lab 07: Deterministic Least-Privilege Tool Locks vs. Probabilistic Refusal Guards."""
from __future__ import annotations
import random

def simulate() -> dict:
    rng = random.Random(707)
    prompt_guard_bypass = sum(1 for _ in range(100) if rng.random() < 0.18)
    prompt_guard_fp = sum(1 for _ in range(100) if rng.random() < 0.16)
    hard_lock_bypass = 0
    causal_monitor_fp = sum(1 for _ in range(100) if rng.random() < 0.06)
    return {
        "lab_id": "lab07_tool_locks_vs_probes",
        "topic": "alignment-interpretability-and-tool-safety",
        "fundamental_limit": "boundary_constraint",
        "metrics": {
            "prompt_only_bypass_pct": prompt_guard_bypass,
            "hard_tool_lock_bypass_pct": hard_lock_bypass,
            "prompt_only_false_refusal_pct": prompt_guard_fp,
            "causal_monitor_false_refusal_pct": causal_monitor_fp,
        },
        "takeaway": "Deterministic least-privilege tool locks enforce 0% unauthorized execution regardless of prompt attacks, while activation monitors serve as secondary alerts.",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
