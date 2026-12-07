#!/usr/bin/env python3
"""Sync canonical Frontier Signal Atlas datasets into platform/frontend/src/data/
so Next.js Studio builds cleanly offline, in Docker Compose, and in GitHub Actions CI."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DATA = ROOT / "platform" / "frontend" / "src" / "data"


def main() -> int:
    FRONTEND_DATA.mkdir(parents=True, exist_ok=True)

    # 1. Visionary Map (5 Product North Stars + Papers + Bets + signal-desk-ui modules)
    vision_src = ROOT / "data" / "vision-map.json"
    if vision_src.exists():
        (FRONTEND_DATA / "vision-map.json").write_text(vision_src.read_text(encoding="utf-8"), encoding="utf-8")

    # 2. Zero-GPU Bet Benchmark Results (20/20 measured SVG bars + verdicts)
    bets_src = ROOT / "data" / "bet-results.json"
    if bets_src.exists():
        (FRONTEND_DATA / "bet-results.json").write_text(bets_src.read_text(encoding="utf-8"), encoding="utf-8")

    # 3. Course Academy (28 repos + 709 packets + 8 NotebookLM podcast companion kits)
    graph = json.loads((ROOT / "data" / "course-graph.json").read_text(encoding="utf-8"))
    nb_dir = ROOT / "data" / "exports" / "notebooklm"
    podcasts = []
    if nb_dir.exists():
        for pf in sorted(nb_dir.glob("*-podcast-prompt.txt")):
            slug = pf.name.replace("-podcast-prompt.txt", "")
            writeup_path = nb_dir / f"{slug}-clean-writeup.md"
            mml_path = ROOT / "mml" / f"{slug}.json"
            mml = json.loads(mml_path.read_text(encoding="utf-8")) if mml_path.exists() else {}
            podcasts.append(
                {
                    "slug": slug,
                    "title": mml.get("title") or slug.replace("-", " ").title(),
                    "fundamental_limit": (mml.get("why_ladder") or {}).get("fundamental_limit", "information"),
                    "prompt": pf.read_text(encoding="utf-8").strip(),
                    "writeup_md": writeup_path.read_text(encoding="utf-8").strip() if writeup_path.exists() else "",
                }
            )

    academy = {
        "repo_count": graph.get("repo_count", len(graph.get("repos", []))),
        "total_packets": graph.get("total_packets", len(graph.get("entries", []))),
        "repos": graph.get("repos", []),
        "entries": [
            {
                "repo": e["repo"],
                "title": e["title"],
                "fundamental_limit": e["fundamental_limit"],
                "question": e["question"],
                "packet_url": e["packet_url"],
            }
            for e in graph.get("entries", [])
        ],
        "podcasts": podcasts,
    }
    (FRONTEND_DATA / "course-academy.json").write_text(
        json.dumps(academy, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(
        f"sync_studio_data: synced vision-map.json, bet-results.json, and course-academy.json "
        f"({academy['repo_count']} repos, {academy['total_packets']} packets, {len(podcasts)} podcast kits) -> {FRONTEND_DATA}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
