#!/usr/bin/env python3
"""Compile deterministic Frontier Landscape manifest (20 topics -> 95 subtopics -> research problems -> solution approaches).

Reads `data/taxonomy.json` and all `analysis/trends/*.json` packets and writes
`platform/frontend/src/data/frontier-landscape.json` for Signal-Desk Studio's `/landscape` view.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ATLAS_ROOT = Path(__file__).resolve().parents[1]
TAXONOMY_PATH = ATLAS_ROOT / "data" / "taxonomy.json"
TRENDS_DIR = ATLAS_ROOT / "analysis" / "trends"
OUT_PATH = ATLAS_ROOT / "platform" / "frontend" / "src" / "data" / "frontier-landscape.json"

BANNED_CLICHES = [
    "revolutionary", "paradigm shift", "state-of-the-art", "holistic",
    "unlocks", "seamless", "game-changer", "synergy",
]
CIRCULAR_WHY_WORDS = [
    "more robust", "more efficient", "works better",
    "better performance", "higher accuracy", "more scalable",
]


def _load_trends_by_slug() -> dict[str, dict[str, Any]]:
    by_slug: dict[str, dict[str, Any]] = {}
    for p in sorted(TRENDS_DIR.glob("*.json")):
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(raw, dict):
            slug = str(raw.get("slug") or p.stem)
            by_slug[slug] = raw
    return by_slug


def _audit(text: str, why_it_helps: str, sha256: str, disproof: str) -> dict[str, Any]:
    low = text.lower()
    cliches = [w for w in BANNED_CLICHES if re.search(rf"\b{re.escape(w)}\b", low)]
    wlow = why_it_helps.lower()
    circular = [w for w in CIRCULAR_WHY_WORDS if w in wlow]
    sents = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    avg_words = round(sum(len(s.split()) for s in sents) / max(1, len(sents)), 1)
    return {
        "cliche_count": len(cliches),
        "circular_why_count": len(circular),
        "avg_sentence_words": avg_words,
        "has_sha256": len(sha256.strip()) >= 32,
        "has_disproof_test": len(disproof.strip()) >= 12,
    }


def main() -> int:
    taxonomy = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    trends_by_slug = _load_trends_by_slug()

    topics_out: list[dict[str, Any]] = []
    seen_slugs: set[str] = set()
    limit_counts: Counter[str] = Counter()
    maturity_counts: Counter[str] = Counter()
    total_subtopics = 0

    for theme in taxonomy.get("themes", []):
        theme_id = str(theme.get("id") or "")
        theme_title = str(theme.get("title") or theme_id)
        subtopics_out: list[dict[str, Any]] = []

        # Collect subthemes from taxonomy + any trends matching this theme_id
        candidate_slugs: list[tuple[str, dict[str, Any]]] = []
        for sub in theme.get("subthemes", []):
            slug = str(sub.get("slug") or "")
            if slug and slug not in seen_slugs:
                seen_slugs.add(slug)
                candidate_slugs.append((slug, sub))
        for slug, tr in trends_by_slug.items():
            if str(tr.get("theme_id") or "") == theme_id and slug not in seen_slugs:
                seen_slugs.add(slug)
                candidate_slugs.append((slug, {}))

        for slug, sub_meta in candidate_slugs:
            tr = trends_by_slug.get(slug, {})
            wl = tr.get("why_ladder") if isinstance(tr.get("why_ladder"), dict) else {}
            mml = tr.get("mml") if isinstance(tr.get("mml"), dict) else {}
            l1 = mml.get("layer_1") if isinstance(mml.get("layer_1"), dict) else mml
            lenses = tr.get("three_lenses") if isinstance(tr.get("three_lenses"), dict) else {}

            title = str(tr.get("title") or sub_meta.get("title") or slug.replace("-", " ").title())
            maturity = str(tr.get("maturity") or sub_meta.get("maturity") or "emerging")
            limit = str(wl.get("fundamental_limit") or sub_meta.get("fundamental_limit") or "boundary_constraint")
            anchor_repo = str(tr.get("source_repo") or sub_meta.get("anchor_repo") or "")
            anchor_path = str(tr.get("source_path") or sub_meta.get("anchor_path") or "")
            sha256 = str(tr.get("source_sha256") or "")

            research_problem = str(l1.get("question_and_purpose") or tr.get("question_and_purpose") or "").strip()
            plain_answer = str(l1.get("layer_1_plain_answer") or tr.get("layer_1_plain_answer") or "").strip()
            answer_changing = str(l1.get("answer_changing_condition") or tr.get("answer_changing_condition") or "").strip()
            solution_approach = str(wl.get("what_changed") or "").strip()
            mechanism = str(wl.get("why_it_helps") or "").strip()
            why_matters = str(wl.get("why_that_matters") or "").strip()
            simple_picture = str(wl.get("simple_picture") or "").strip()
            disproof_test = str(wl.get("disproof_test") or "").strip()

            subtopics_out.append({
                "slug": slug,
                "topic_id": theme_id,
                "topic_title": theme_title,
                "title": title,
                "maturity": maturity,
                "fundamental_limit": limit,
                "anchor_repo": anchor_repo,
                "anchor_path": anchor_path,
                "source_sha256": sha256,
                "review_status": str(tr.get("review_status") or "draft_awaiting_meaning_review"),
                "claims_allowed": bool(tr.get("claims_allowed", False)),
                "research_problem": research_problem,
                "plain_answer": plain_answer,
                "solution_approach": solution_approach,
                "mechanism": mechanism,
                "why_matters": why_matters,
                "simple_picture": simple_picture,
                "disproof_test": disproof_test,
                "answer_changing_condition": answer_changing,
                "three_lenses": {
                    "academia_signal": str(lenses.get("academia_signal") or ""),
                    "industrial_lab_signal": str(lenses.get("industrial_lab_signal") or ""),
                    "industry_signal": str(lenses.get("industry_signal") or ""),
                    "gap_diagnosis": str(lenses.get("gap_diagnosis") or ""),
                },
                "plain_language_audit": _audit(
                    " ".join([research_problem, plain_answer]),
                    mechanism,
                    sha256,
                    disproof_test,
                ),
            })
            limit_counts[limit] += 1
            maturity_counts[maturity] += 1
            total_subtopics += 1

        topics_out.append({
            "id": theme_id,
            "title": theme_title,
            "subtopic_count": len(subtopics_out),
            "limits": sorted({s["fundamental_limit"] for s in subtopics_out}),
            "subtopics": subtopics_out,
        })

    payload = {
        "schema_version": "frontier-landscape.v1",
        "claims_allowed": False,
        "summary": {
            "total_topics": len(topics_out),
            "total_subtopics": total_subtopics,
            "limit_counts": dict(limit_counts),
            "maturity_counts": dict(maturity_counts),
        },
        "topics": topics_out,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}: {len(topics_out)} topics, {total_subtopics} subtopics")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
