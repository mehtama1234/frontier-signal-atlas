#!/usr/bin/env python3
"""Sync canonical Visionary Map, Zero-GPU Bet Benchmarks, and NotebookLM Podcast Kits
into platform/frontend/src/data/ for Signal-Desk Studio."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DATA = ROOT / "platform" / "frontend" / "src" / "data"


def main() -> int:
    FRONTEND_DATA.mkdir(parents=True, exist_ok=True)

    vision_src = ROOT / "data" / "vision-map.json"
    if vision_src.exists():
        (FRONTEND_DATA / "vision-map.json").write_text(vision_src.read_text(encoding="utf-8"), encoding="utf-8")

    bets_src = ROOT / "data" / "bet-results.json"
    if bets_src.exists():
        (FRONTEND_DATA / "bet-results.json").write_text(bets_src.read_text(encoding="utf-8"), encoding="utf-8")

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
    (FRONTEND_DATA / "podcast-kits.json").write_text(
        json.dumps({"count": len(podcasts), "podcasts": podcasts}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"sync_studio_data: synced vision-map.json, bet-results.json, and podcast-kits.json ({len(podcasts)} kits) -> {FRONTEND_DATA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
