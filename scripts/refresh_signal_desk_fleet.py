#!/usr/bin/env python3
"""One-Command Signal-Desk OS End-to-End Fleet Refresh.

Runs the complete connected pipeline in order:
  1. Optional LinkedIn harvest across enabled authors in sources/linkedin-roster.json
     (pass --mine-linkedin when SCRAPECREATORS_API_KEY is available).
  2. Harvest all mounted *-concepts-research repos into data/course-graph.json.
  3. Rebuild unified fleet catalog (data/fleet-catalog.json).
  4. Rebuild unified Fleet Launcher dashboard (site/fleet.html + data/fleet-launcher.json).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORG_ROOT = ROOT.parent


def run_step(cmd: list[str], label: str) -> int:
    print(f"==> {label}")
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode != 0:
        print(f"FAIL ({res.returncode}): {label}")
    return res.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Refresh the entire Signal-Desk OS course fleet in one command.")
    parser.add_argument("--mine-linkedin", action="store_true", help="Also run ScrapeCreators LinkedIn harvest from sources/linkedin-roster.json")
    parser.add_argument("--max-pages", type=int, default=2, help="Max ScrapeCreators search pages per roster query")
    args = parser.parse_args()

    py = sys.executable
    if args.mine_linkedin:
        rc = run_step(
            [
                py,
                str(ROOT / "engine" / "mine_linkedin_scrapecreators.py"),
                "--roster",
                str(ROOT / "sources" / "linkedin-roster.json"),
                "--roster-root",
                str(ORG_ROOT),
                "--max-pages",
                str(args.max_pages),
            ],
            "ScrapeCreators LinkedIn Roster Harvest",
        )
        if rc != 0:
            return rc

    steps = [
        ([py, str(ROOT / "scripts" / "harvest_courses.py")], "Harvest Course Graph (data/course-graph.json)"),
        ([py, str(ROOT / "scripts" / "build_fleet_catalog.py"), "--workspace-root", str(ORG_ROOT)], "Build Unified Fleet Catalog"),
        ([py, str(ROOT / "scripts" / "build_fleet_launcher.py")], "Build Unified Fleet Launcher (site/fleet.html)"),
        ([py, str(ROOT / "scripts" / "build_unified_search_hub.py")], "Build Cross-Course Master Search Hub (site/search.html)"),
    ]
    for cmd, label in steps:
        rc = run_step(cmd, label)
        if rc != 0:
            return rc

    print("OK: Signal-Desk OS fleet refresh complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
