#!/usr/bin/env python3
"""Lab 01: Goodhart Proxy Collapse vs. Verifier-Gated Search & Memory."""
from __future__ import annotations
import math, random

def simulate() -> dict:
    rng = random.Random(101)
    # Compare best-of-N under noisy proxy reward vs hard verifier across N in {1, 8, 32, 64}
    def best_of_n(n: int, proxy_noise: float) -> float:
        wins = 0.0
        for _ in range(400):
            cands = [(rng.gauss(0.0, 1.0), rng.gauss(0.0, proxy_noise)) for _ in range(n)]
            # Pick highest proxy score (true + noise)
            chosen_true = max(cands, key=lambda x: x[0] + x[1])[0]
            wins += chosen_true
        return round(wins / 400.0, 3)

    proxy_n64 = best_of_n(64, proxy_noise=1.8)
    verifier_n64 = best_of_n(64, proxy_noise=0.0)
    return {
        "lab_id": "lab01_verifiable_reasoning_flywheels",
        "topic": "verifiable-reasoning-and-data-flywheels",
        "fundamental_limit": "incentive_or_proxy_gap",
        "metrics": {
            "best_of_64_noisy_proxy_true_score": proxy_n64,
            "best_of_64_hard_verifier_true_score": verifier_n64,
            "verifier_advantage_ratio": round(verifier_n64 / max(0.01, proxy_n64), 2),
        },
        "takeaway": "At N=64 guesses, a noisy proxy judge caps true quality far below a hard binary verifier because search exploits grader noise.",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
