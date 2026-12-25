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

    # 3. Course Academy (course repos and packets from data/course-graph.json + NotebookLM podcast companion kits)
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

    # 4. SOTA Landscape Taxonomy (20 Topics -> 92 Subtopics -> Research Problems, 3-Lens Solution Approaches, Open Gaps & Disproof Tests)
    tax_path = ROOT / "data" / "taxonomy.json"
    trends_dir = ROOT / "analysis" / "trends"
    sota_themes = []
    total_subtopics = 0
    if tax_path.exists():
        tax = json.loads(tax_path.read_text(encoding="utf-8"))
        for th in tax.get("themes", []):
            subs = []
            for sub in th.get("subthemes", []):
                tpath = trends_dir / f"{sub['slug']}.json"
                if not tpath.exists():
                    continue
                t = json.loads(tpath.read_text(encoding="utf-8"))
                tl = t.get("three_lenses", {})
                wl = t.get("why_ladder", {})
                l1 = t.get("mml", {}).get("layer_1", {})
                subs.append(
                    {
                        "slug": t["slug"],
                        "title": t["title"],
                        "maturity": t.get("maturity", "emerging"),
                        "fundamental_limit": wl.get("fundamental_limit", "information"),
                        "research_problem": l1.get("question_and_purpose", ""),
                        "plain_answer": l1.get("layer_1_plain_answer", ""),
                        "what_changed": wl.get("what_changed", ""),
                        "solution_academia": tl.get("academia_signal", ""),
                        "solution_lab": tl.get("industrial_lab_signal", ""),
                        "solution_industry": tl.get("industry_signal", ""),
                        "open_gap": tl.get("gap_diagnosis", ""),
                        "disproof_test": wl.get("disproof_test", ""),
                        "source_repo": t.get("source_repo", ""),
                        "source_sha256": str(t.get("source_sha256", ""))[:12],
                    }
                )
                total_subtopics += 1
            sota_themes.append(
                {
                    "id": th["id"],
                    "title": th["title"],
                    "plain_question": th.get("plain_question", ""),
                    "subtopics": subs,
                }
            )
    (FRONTEND_DATA / "sota-taxonomy.json").write_text(
        json.dumps(
            {
                "theme_count": len(sota_themes),
                "subtopic_count": total_subtopics,
                "themes": sota_themes,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )
        + "\n",
        encoding="utf-8",
    )

    # 5. First-Principles Whitepapers, Conference Decks, Zero-GPU Pillar Labs & Startup/Patent Landscape
    for rel_src, dst_name in [
        ("data/whitepapers.json", "whitepapers.json"),
        ("data/decks.json", "decks.json"),
        ("data/prototype-results.json", "prototype-results.json"),
        ("data/exports/lab-verification-results.json", "lab-verification-results.json"),
        ("data/fleet-launcher.json", "fleet-launcher.json"),
        ("data/unified-knowledge-index.json", "unified-knowledge-index.json"),
        ("data/startup-patent-landscape.json", "startup-patent-landscape.json"),
    ]:
        src = ROOT / rel_src
        if src.exists():
            (FRONTEND_DATA / dst_name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

    print(
        f"sync_studio_data: synced vision-map.json, bet-results.json, whitepapers.json, decks.json, course-academy.json "
        f"({academy['repo_count']} repos, {academy['total_packets']} packets), sota-taxonomy.json "
        f"({len(sota_themes)} topics, {total_subtopics} subtopics), and optional startup-patent-landscape.json -> {FRONTEND_DATA}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
