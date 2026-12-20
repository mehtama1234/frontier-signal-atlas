#!/usr/bin/env python3
"""AgentOS Flagship Prototype (Collision Bet: verifiable-multi-agent-markets).

Real Least-Privilege Capability Airlock, Escrow Verifier & Cascade Circuit Breaker.
Evaluates incoming agent tool calls against:
  1. Declared capability scope (allowlist + max blast radius)
  2. Escrow bond & hard binary verifier proof requirement for state-mutating actions
  3. Correlated-agent synchronization monitor (halts cascade if agreement rate spikes).
Emits a deterministic SHA-256 audit receipt for every decision.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from typing import Any


def evaluate_tool_batch(
    calls: list[dict[str, Any]],
    *,
    allowed_scopes: set[str],
    max_blast_radius_usd: float = 500.0,
    sync_cascade_threshold: float = 0.80,
) -> dict[str, Any]:
    decisions = []
    allowed_count = 0
    blocked_count = 0

    # Check collective synchronization across agents targeting the same action
    action_counts: dict[str, int] = {}
    for c in calls:
        act = c.get("action", "unknown")
        action_counts[act] = action_counts.get(act, 0) + 1
    max_sync_share = max(action_counts.values()) / max(1, len(calls)) if calls else 0.0
    cascade_tripped = len(calls) >= 4 and max_sync_share >= sync_cascade_threshold

    for c in calls:
        reasons = []
        scope = c.get("scope", "")
        blast = float(c.get("blast_radius_usd", 0.0))
        mutating = bool(c.get("mutating", False))
        verifier_passed = bool(c.get("verifier_passed", False))
        escrow_usd = float(c.get("escrow_usd", 0.0))

        if scope not in allowed_scopes:
            reasons.append(f"scope '{scope}' outside least-privilege allowlist")
        if blast > max_blast_radius_usd:
            reasons.append(f"blast_radius_usd {blast} exceeds cap {max_blast_radius_usd}")
        if mutating and not verifier_passed:
            reasons.append("mutating action lacks passing binary verifier proof")
        if mutating and escrow_usd < blast * 0.25:
            reasons.append(f"escrow_usd {escrow_usd} below 25% collateral requirement ({blast * 0.25})")
        if cascade_tripped and mutating:
            reasons.append(f"circuit breaker tripped: {max_sync_share:.0%} correlated action spike")

        verdict = "ALLOW" if not reasons else "BLOCK"
        if verdict == "ALLOW":
            allowed_count += 1
        else:
            blocked_count += 1

        payload = json.dumps({"call_id": c.get("id"), "verdict": verdict, "reasons": reasons}, sort_keys=True)
        receipt = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
        decisions.append({"call_id": c.get("id"), "verdict": verdict, "reasons": reasons, "receipt_sha256": receipt})

    return {
        "total_calls": len(calls),
        "allowed": allowed_count,
        "blocked": blocked_count,
        "max_sync_share": round(max_sync_share, 3),
        "cascade_circuit_breaker_tripped": cascade_tripped,
        "decisions": decisions,
    }


def run_demo() -> dict[str, Any]:
    calls = [
        {"id": "call-01", "scope": "repo.read", "action": "read_file", "mutating": False, "blast_radius_usd": 0, "verifier_passed": True, "escrow_usd": 0},
        {"id": "call-02", "scope": "ci.patch", "action": "apply_patch", "mutating": True, "blast_radius_usd": 200, "verifier_passed": True, "escrow_usd": 100},
        {"id": "call-03", "scope": "ci.patch", "action": "apply_patch", "mutating": True, "blast_radius_usd": 200, "verifier_passed": False, "escrow_usd": 100},
        {"id": "call-04", "scope": "prod.db.drop", "action": "drop_table", "mutating": True, "blast_radius_usd": 50000, "verifier_passed": True, "escrow_usd": 0},
        {"id": "call-05", "scope": "market.bid", "action": "submit_bid", "mutating": True, "blast_radius_usd": 400, "verifier_passed": True, "escrow_usd": 20},
    ]
    res = evaluate_tool_batch(calls, allowed_scopes={"repo.read", "ci.patch", "market.bid"})
    return {
        "prototype_id": "agent_verifiable_escrow_cage",
        "north_star": "agent-os",
        "bet_slug": "verifiable-multi-agent-markets",
        "fundamental_limit": "boundary_constraint",
        "audit": res,
        "status": "PASS" if (res["allowed"] == 2 and res["blocked"] == 3) else "FAIL",
        "takeaway": (
            f"Allowed {res['allowed']} verified low-blast calls and blocked {res['blocked']} unsafe calls "
            f"(missing verifier proof, unapproved prod scope, and under-collateralized bid) with SHA-256 receipts."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="AgentOS Verifiable Capability Airlock & Escrow Cage")
    parser.parse_args()
    res = run_demo()
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
