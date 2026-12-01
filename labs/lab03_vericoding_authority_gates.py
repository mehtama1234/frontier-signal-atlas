#!/usr/bin/env python3
"""Lab 03: Automated Authority Maps & Property Oracles vs. Manual Diff Review."""
from __future__ import annotations
import random

def simulate() -> dict:
    rng = random.Random(303)
    # 100 agent PRs, 25 contain subtle boundary/invariant violations
    defects = 25
    human_only_caught = sum(1 for _ in range(defects) if rng.random() < 0.64)
    gate_plus_human_caught = sum(1 for _ in range(defects) if (rng.random() < 0.84 or rng.random() < 0.64))
    return {
        "lab_id": "lab03_vericoding_authority_gates",
        "topic": "ai-native-software-factories-and-vericoding",
        "fundamental_limit": "boundary_constraint",
        "metrics": {
            "injected_defects": defects,
            "human_only_escaped": defects - human_only_caught,
            "gate_plus_human_escaped": defects - gate_plus_human_caught,
            "escape_reduction_pct": round((gate_plus_human_caught - human_only_caught) / max(1, defects - human_only_caught) * 100.0, 1),
        },
        "takeaway": "Machine-checked authority maps and property oracles intercept boundary defects before human review, sharply cutting escaped regressions.",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
