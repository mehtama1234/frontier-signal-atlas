#!/usr/bin/env python3
"""One-Command Course / Conference / Research Repo Bootstrapper for Signal-Desk OS.

Creates a standardized, zero-duplication repository wired to the canonical
Signal-Desk Engine (`mehtama1234/frontier-signal-atlas/.github/workflows/reusable-signal-desk.yml@main`),
fetches and SHA-256 pins initial syllabus/proceedings PDFs & pages from `--url`,
and generates the initial Card-Once `data/exports/BACKFILL-QUEUE.md`.

Usage:
    python3 /path/to/frontier-signal-atlas/engine/bootstrap_new_course.py \
      --name stanford-cs999-topic-concepts-research \
      --url https://example.edu/cs999/ \
      --type course
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent
DEFAULT_ORG_ROOT = ENGINE_DIR.parent.parent

GITIGNORE = """__pycache__/
*.pyc
.DS_Store
raw-material/lectures/*.pdf
node_modules/
.venv/
"""

CALLER_WORKFLOW = """name: Signal-Desk Autonomous Loop

on:
  schedule:
    - cron: "0 8 * * 1"
  push:
    branches: [main, master]
    paths: ["mml/**", "labs/**", "intake/**", "raw-material/**", "research/**", "signal-desk.json"]
  pull_request:
    paths: ["mml/**", "labs/**", "intake/**", "research/**"]
  workflow_dispatch:

permissions:
  contents: write

jobs:
  signal-desk:
    uses: mehtama1234/frontier-signal-atlas/.github/workflows/reusable-signal-desk.yml@main
    with:
      auto_commit: ${{ github.event_name == 'schedule' || github.event_name == 'workflow_dispatch' }}
"""

AGENTS_MD = """# Agent Working Standard: Plain-Language & First-Principles Research (MML)

All research notes, concept packets, and study briefs in this repository MUST follow the **Plain-Language & First-Principles Standard** (Research-Signals provenance + 5-Rung Why-Ladder + Mental-Model-Lab 3-Layer contract).

## 1. Evidence Pinning First
- Never rewrite, summarize, or claim results without pinning the exact `source` path or URL, its SHA-256 hash (`source_sha256`), and honest `inspection_scope` (`complete_source_read` or `selected_sections_read`).
- Never invent numbers, titles, or claims not supported by the inspected source.
- Keep `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` on every draft packet until a human completes Meaning Review (`Accept / Revise / Reject`).

## 2. The 5-Rung Why-Ladder (Down to the 6 Fundamental Limits)
Every packet must bottom out in one of: `information`, `waiting_or_movement`, `feedback_or_delay`, `sample_support`, `boundary_constraint`, or `incentive_or_proxy_gap`.
- `why_it_helps` MUST NOT use circular result-words (*more robust, more efficient, works better, better performance, higher accuracy, more scalable*).
- `disproof_test` MUST name an observable condition or test that would falsify the explanation.

## 3. MML 3-Layer Plain Language (Everyday Words First)
- **Layer 1:** Everyday puzzle + 4–6 declared `everyday_words` + plain answer (avg <= 26 words/sentence, zero technical jargon or marketing clichés).
- **Layer 2:** Familiar analogy + explicit `what_analogy_does_not_preserve` + unfamiliar transfer puzzle with `strong / partial / misconception` rubric.
- **Layer 3:** Formal `precise_terms` anchored to plain meanings + `evidence` boundaries.

---

## Signal-Desk OS — Thin Reusable Fleet Loop

This repository is wired to the canonical Signal-Desk Engine (`mehtama1234/frontier-signal-atlas/.github/workflows/reusable-signal-desk.yml@main`) via `signal-desk.json` and `.github/workflows/signal-desk.yml`.

To process the next bounded wave (4 topics) from `data/exports/BACKFILL-QUEUE.md`:
1. Write evidence-pinned `research/deep-surveys/<slug>.md` citing only verified local files.
2. Scaffold, fill, validate (`exit 0`, `draft_awaiting_meaning_review`, `claims_allowed: false`), and render `mml/<slug>.json` + `mml/<slug>.md`.
3. Add deterministic Zero-GPU lab `labs/labNN_<slug>.py` (`simulate() -> dict`) and run `python3 labs/run_all_labs.py`.
4. Run `build_repo_pack.py --target .` and `sync_drive_subfolder.py --target .` (from `frontier-signal-atlas/engine/` or the global `signal-desk-ops` skill) to sync native Google Docs into `Signal-Desk-NotebookLM/<repo>/`.
"""

RUN_ALL_LABS = """#!/usr/bin/env python3
\"\"\"Run all deterministic Zero-GPU verification labs and write data/exports/lab-verification-results.json.\"\"\"
from __future__ import annotations

import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABS_DIR = Path(__file__).resolve().parent
OUT_PATH = ROOT / "data" / "exports" / "lab-verification-results.json"


def main() -> int:
    results = []
    for p in sorted(LABS_DIR.glob("lab*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        res = mod.simulate()
        results.append(res)
        print(f"PASS {res['lab_id']}: {res['metrics']}")

    payload = {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "lab_count": len(results),
        "labs": results,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(f"Wrote {len(results)} lab results -> {OUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap a new course, conference, or research repo for Signal-Desk OS.")
    parser.add_argument("--name", required=True, help="Repository slug (e.g., upenn-cis6280-world-models-concepts-research)")
    parser.add_argument("--url", action="append", default=[], help="Course/conference URL(s) to watch & ingest (repeatable)")
    parser.add_argument("--type", dest="source_type", default="course", choices=["course", "conference", "repo", "notes"])
    parser.add_argument("--out-dir", default="", help="Optional target directory (default: <org_root>/<name>)")
    parser.add_argument("--skip-ingest", action="store_true", help="Skip live URL ingestion during bootstrap")
    args = parser.parse_args()

    target = Path(args.out_dir).resolve() if args.out_dir else (DEFAULT_ORG_ROOT / args.name)
    for sub in [
        "raw-material/extracted",
        "raw-material/resources/fetched",
        "research/deep-surveys",
        "analysis/why-ladder",
        "analysis/survey",
        "mml",
        "labs",
        "site",
        "data/exports",
        "data/state",
        ".github/workflows",
    ]:
        (target / sub).mkdir(parents=True, exist_ok=True)

    if not (target / ".gitignore").exists():
        (target / ".gitignore").write_text(GITIGNORE, encoding="utf-8")

    manifest_path = target / "signal-desk.json"
    if not manifest_path.exists():
        manifest = {
            "domain_id": args.name,
            "source_type": args.source_type,
            "drive_subfolder": args.name,
            "watch_urls": args.url,
            "include_roots": ["analysis", "raw-material", "research", "intake"],
            "ignore_dirs": [
                ".git", ".github", "node_modules", "__pycache__", ".venv", "venv",
                "mml", "tools", "labs", "data", "site", "kit", ".pytest_cache",
            ],
            "wave_size": 4,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    (target / ".github" / "workflows" / "signal-desk.yml").write_text(CALLER_WORKFLOW, encoding="utf-8")
    if not (target / "AGENTS.md").exists():
        (target / "AGENTS.md").write_text(AGENTS_MD, encoding="utf-8")
    if not (target / "labs" / "run_all_labs.py").exists():
        (target / "labs" / "run_all_labs.py").write_text(RUN_ALL_LABS, encoding="utf-8")
    if not (target / "README.md").exists():
        url_line = "\n".join(f"- {u}" for u in args.url) if args.url else "- *(local sources)*"
        (target / "README.md").write_text(
            f"# {args.name}\n\nFirst-principles research desk, Zero-GPU verification labs, and NotebookLM podcast packs.\n\n## Watched Sources\n{url_line}\n",
            encoding="utf-8",
        )

    if args.url and not args.skip_ingest:
        subprocess.run([sys.executable, str(ENGINE_DIR / "auto_ingest_urls.py"), "--target", str(target)], check=True)

    subprocess.run([sys.executable, str(ENGINE_DIR / "backfill_content.py"), "--target", str(target)], check=True)
    print(f"Bootstrapped {args.source_type} repo cleanly -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
