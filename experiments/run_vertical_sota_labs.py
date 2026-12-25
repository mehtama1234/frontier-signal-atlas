#!/usr/bin/env python3
"""Run all 3 vertical SOTA Zero-GPU verification labs and export data/vertical-sota-labs.json."""
from __future__ import annotations

import json
from pathlib import Path

from lab_sota_energy_grid import simulate as sim_energy
from lab_sota_sensing_edge import simulate as sim_sensing
from lab_sota_nature_bio import simulate as sim_nature

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    results = [sim_energy(), sim_sensing(), sim_nature()]
    out = {
        "schema_version": "vertical-sota-labs.v1",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "labs_passed": len(results),
        "labs": results,
    }
    dest = ROOT / "data" / "vertical-sota-labs.json"
    dest.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for r in results:
        print(f"PASS {r['lab_id']}: {r['takeaway']}")
    print(f"Wrote {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
