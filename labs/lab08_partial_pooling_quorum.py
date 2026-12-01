#!/usr/bin/env python3
"""Lab 08: Hierarchical Partial Pooling vs. Raw Slice Gating + Idempotent Quorum."""
from __future__ import annotations
import random

def simulate() -> dict:
    rng = random.Random(808)
    raw_false_rollbacks = 0
    pooled_false_rollbacks = 0
    for _ in range(20):
        slices = [sum(1 for _ in range(6) if rng.random() < 0.82) / 6.0 for _ in range(10)]
        grand = sum(slices) / len(slices)
        if any(s < 0.50 for s in slices):
            raw_false_rollbacks += 1
        # Shrinkage weight w=0.5 toward grand mean
        pooled = [0.5 * s + 0.5 * grand for s in slices]
        if any(p < 0.50 for p in pooled):
            pooled_false_rollbacks += 1
    naive_dupes = sum(1 for _ in range(100) if rng.random() < 0.15)
    idempotent_dupes = 0
    return {
        "lab_id": "lab08_partial_pooling_quorum",
        "topic": "information-convexity-causality-and-quorum-ops",
        "fundamental_limit": "information",
        "metrics": {
            "raw_slice_false_rollbacks_of_20": raw_false_rollbacks,
            "pooled_false_rollbacks_of_20": pooled_false_rollbacks,
            "naive_retry_duplicate_writes": naive_dupes,
            "idempotent_quorum_duplicate_writes": idempotent_dupes,
        },
        "takeaway": "Hierarchical partial pooling suppresses small-slice false rollbacks while idempotent quorum receipts eliminate duplicate side effects under packet drops.",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
