#!/usr/bin/env python3
"""Run all 8 deterministic Zero-GPU verification labs and write data/exports/lab-verification-results.json."""
from __future__ import annotations

import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABS_DIR = Path(__file__).resolve().parent
if str(LABS_DIR) not in sys.path:
    sys.path.insert(0, str(LABS_DIR))

MODULES = [
    "lab01_verifiable_reasoning_flywheels",
    "lab02_memory_bandwidth_roofline",
    "lab03_vericoding_authority_gates",
    "lab04_compliant_flow_mpc",
    "lab05_coupled_agent_cascades",
    "lab06_equivariant_wetlab_funnel",
    "lab07_tool_locks_vs_probes",
    "lab08_partial_pooling_quorum",
]


def main() -> int:
    results = []
    for mod_name in MODULES:
        mod = importlib.import_module(mod_name)
        res = mod.simulate()
        for req in ("lab_id", "topic", "fundamental_limit", "metrics", "takeaway"):
            assert req in res and res[req], f"{mod_name} missing {req}"
        results.append(res)
        print(f"PASS {res['lab_id']} [{res['fundamental_limit']}]: {res['metrics']}")

    out_path = ROOT / "data" / "exports" / "lab-verification-results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "labs_passed": len(results),
        "labs_total": len(MODULES),
        "labs": results,
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"run_all_labs: {len(results)}/{len(MODULES)} PASS -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
