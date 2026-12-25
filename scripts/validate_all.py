#!/usr/bin/env python3
"""Run the full Frontier Signal Desk v2 validation and build pipeline."""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, check=True)


def main() -> int:
    try:
        run(["python3", "scripts/trend_gate.py", "validate-all"])
        run(["python3", "scripts/trend_gate.py", "render-all"])
        run(["python3", "scripts/signal_cli.py", "validate"])
        run(["python3", "scripts/review_ledger.py", "validate"])
        run(["python3", "scripts/bet_gate.py", "validate-all"])
        run(["python3", "scripts/bet_gate.py", "render-all"])
        run(["python3", "experiments/run_bets.py"])
        run(["python3", "scripts/paper_gate.py", "validate-all"])
        run(["python3", "scripts/paper_gate.py", "render-all"])
        run(["python3", "scripts/build_vision_map.py"])
        run(["python3", "scripts/build_whitepapers.py"])
        run(["python3", "scripts/build_decks.py"])
        run(["python3", "scripts/whitepaper_gate.py"])
        run(["python3", "scripts/audit_canonical_md.py"])
        run(["python3", "prototypes/run_all_prototypes.py"])
        run(["python3", "scripts/sync_studio_data.py"])
        run(["python3", "scripts/ingest_signals.py"])
        run(["python3", "scripts/build_site.py"])
        run(["python3", "scripts/validate_site.py"])
        run(["python3", "scripts/build_conference_kit.py", "--verify-only"])
        run(["python3", "scripts/build_master_curriculum.py", "--verify-only"])
        run(["python3", "scripts/review_all_artifacts.py"])
        run(["python3", "scripts/audit_canonical_markdown.py", "--strict"])
    except subprocess.CalledProcessError as exc:
        return exc.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
