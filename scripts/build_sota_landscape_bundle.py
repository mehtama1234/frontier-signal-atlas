#!/usr/bin/env python3
"""Build platform/frontend/src/data/sota-landscape.json from data/taxonomy.json and analysis/trends/*.json."""
from __future__ import annotations

import json
import pathlib
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
TRENDS_DIR = ROOT / "analysis" / "trends"
OUT_PATH = ROOT / "platform" / "frontend" / "src" / "data" / "sota-landscape.json"


def main() -> None:
    taxonomy = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    trends_by_slug: dict[str, dict] = {}
    for p in sorted(TRENDS_DIR.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        trends_by_slug[d.get("slug", p.stem)] = d

    themes_out = []
    used_slugs: set[str] = set()
    maturity_counts: Counter[str] = Counter()
    limit_counts: Counter[str] = Counter()

    for theme in taxonomy.get("themes", []):
        subtopics = []
        for sub in theme.get("subthemes", []):
            slug = sub["slug"]
            t = trends_by_slug.get(slug, {})
            used_slugs.add(slug)
            three = t.get("three_lenses", {})
            wl = t.get("why_ladder", {})
            mml = t.get("mml", {})
            l1 = mml.get("layer_1", {})
            l2 = mml.get("layer_2", {})
            maturity = t.get("maturity") or sub.get("maturity", "emerging")
            limit = wl.get("fundamental_limit") or sub.get("fundamental_limit", "information")
            maturity_counts[maturity] += 1
            limit_counts[limit] += 1
            subtopics.append({
                "slug": slug,
                "title": t.get("title") or sub.get("title", slug),
                "maturity": maturity,
                "fundamental_limit": limit,
                "source_repo": t.get("source_repo") or sub.get("anchor_repo", ""),
                "source_path": t.get("source_path") or sub.get("anchor_path", ""),
                "source_sha256": t.get("source_sha256", ""),
                "review_status": t.get("review_status", "draft_awaiting_meaning_review"),
                "claims_allowed": bool(t.get("claims_allowed", False)),
                "research_problem": three.get("gap_diagnosis", ""),
                "solution_approaches": {
                    "academia": three.get("academia_signal", ""),
                    "industrial_lab": three.get("industrial_lab_signal", ""),
                    "industry": three.get("industry_signal", ""),
                },
                "why_ladder": {
                    "what_changed": wl.get("what_changed", ""),
                    "why_it_helps": wl.get("why_it_helps", ""),
                    "why_that_matters": wl.get("why_that_matters", ""),
                    "simple_picture": wl.get("simple_picture", ""),
                    "disproof_test": wl.get("disproof_test", ""),
                },
                "plain_summary": {
                    "question": l1.get("question_and_purpose", ""),
                    "plain_answer": l1.get("plain_answer", ""),
                    "everyday_words": l1.get("everyday_words", []),
                    "answer_changing_condition": l1.get("answer_changing_condition", ""),
                    "analogy": l2.get("familiar_situation", ""),
                    "what_analogy_does_not_preserve": l2.get("what_analogy_does_not_preserve", ""),
                },
            })
        themes_out.append({
            "id": theme["id"],
            "title": theme["title"],
            "plain_question": theme.get("plain_question", ""),
            "primary_limits": theme.get("primary_limits", []),
            "course_repos": theme.get("course_repos", []),
            "subtopics": subtopics,
        })

    # Include any trends not listed in taxonomy.json under their theme_id
    extra_by_theme: dict[str, list[dict]] = {}
    for slug, t in trends_by_slug.items():
        if slug in used_slugs:
            continue
        tid = t.get("theme_id", "other")
        three = t.get("three_lenses", {})
        wl = t.get("why_ladder", {})
        mml = t.get("mml", {})
        l1 = mml.get("layer_1", {})
        l2 = mml.get("layer_2", {})
        maturity = t.get("maturity", "emerging")
        limit = wl.get("fundamental_limit", "information")
        maturity_counts[maturity] += 1
        limit_counts[limit] += 1
        extra_by_theme.setdefault(tid, []).append({
            "slug": slug,
            "title": t.get("title", slug),
            "maturity": maturity,
            "fundamental_limit": limit,
            "source_repo": t.get("source_repo", ""),
            "source_path": t.get("source_path", ""),
            "source_sha256": t.get("source_sha256", ""),
            "review_status": t.get("review_status", "draft_awaiting_meaning_review"),
            "claims_allowed": bool(t.get("claims_allowed", False)),
            "research_problem": three.get("gap_diagnosis", ""),
            "solution_approaches": {
                "academia": three.get("academia_signal", ""),
                "industrial_lab": three.get("industrial_lab_signal", ""),
                "industry": three.get("industry_signal", ""),
            },
            "why_ladder": {
                "what_changed": wl.get("what_changed", ""),
                "why_it_helps": wl.get("why_it_helps", ""),
                "why_that_matters": wl.get("why_that_matters", ""),
                "simple_picture": wl.get("simple_picture", ""),
                "disproof_test": wl.get("disproof_test", ""),
            },
            "plain_summary": {
                "question": l1.get("question_and_purpose", ""),
                "plain_answer": l1.get("plain_answer", ""),
                "everyday_words": l1.get("everyday_words", []),
                "answer_changing_condition": l1.get("answer_changing_condition", ""),
                "analogy": l2.get("familiar_situation", ""),
                "what_analogy_does_not_preserve": l2.get("what_analogy_does_not_preserve", ""),
            },
        })
    for theme in themes_out:
        if theme["id"] in extra_by_theme:
            theme["subtopics"].extend(extra_by_theme.pop(theme["id"]))

    payload = {
        "schema_version": "sota-landscape.v1",
        "summary": {
            "total_themes": len(themes_out),
            "total_subtopics": sum(len(th["subtopics"]) for th in themes_out),
            "maturity_counts": dict(maturity_counts),
            "limit_counts": dict(limit_counts),
        },
        "themes": themes_out,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}: {payload['summary']['total_themes']} themes, {payload['summary']['total_subtopics']} subtopics")


if __name__ == "__main__":
    main()
