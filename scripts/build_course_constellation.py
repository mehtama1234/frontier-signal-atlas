#!/usr/bin/env python3
"""Build deterministic cross-repo Course & Project Constellation manifest for Signal-Desk Studio (/courses).

Scans sibling course/research repositories under COURSE_REPOS_ROOT (defaults to parent of frontier-signal-atlas),
extracts all source-pinned 5-Rung Why-Ladder + 3-Layer MML packets (`analysis/why-ladder/*.json`) and Zero-GPU
lab counts, and writes `platform/frontend/src/data/course-constellation.json`.
"""
from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path
from typing import Any

ATLAS_ROOT = Path(__file__).resolve().parents[1]
REPOS_ROOT = Path(os.environ.get("COURSE_REPOS_ROOT", str(ATLAS_ROOT.parent)))
OUT_PATH = ATLAS_ROOT / "platform" / "frontend" / "src" / "data" / "course-constellation.json"

EXCLUDED_DIRS = {"frontier-signal-atlas", "signal-desk-ui", ".git", "node_modules"}

FUNDAMENTAL_LIMITS = [
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
]


def _humanize_repo(name: str) -> str:
    clean = name.replace("-concepts-research", "").replace("-", " ")
    parts = []
    for word in clean.split():
        upper_tokens = {"mit", "cmu", "lmu", "upenn", "ammi", "rl", "ai", "ml", "gpu", "jax", "os", "d2l", "mlsys"}
        if word.lower() in upper_tokens:
            parts.append(word.upper())
        elif word.lower().startswith(("cs", "ee", "aa", "cis", "6", "10", "11")) and any(c.isdigit() for c in word):
            parts.append(word.upper())
        else:
            parts.append(word.capitalize())
    return " ".join(parts)


def _extract_packet(repo_name: str, path: Path) -> dict[str, Any] | None:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(raw, dict):
        return None
    wl = raw.get("why_ladder") if isinstance(raw.get("why_ladder"), dict) else {}
    mml = raw.get("mml") if isinstance(raw.get("mml"), dict) else {}
    prov = raw.get("provenance") if isinstance(raw.get("provenance"), dict) else {}

    limit = str(wl.get("fundamental_limit") or "boundary_constraint").strip()
    if limit not in FUNDAMENTAL_LIMITS:
        limit = "boundary_constraint"

    transfer = mml.get("transfer") if isinstance(mml.get("transfer"), dict) else {}
    rubric = mml.get("rubric") if isinstance(mml.get("rubric"), dict) else {}
    precise_terms = mml.get("precise_terms") if isinstance(mml.get("precise_terms"), list) else []
    everyday_words = mml.get("everyday_words") if isinstance(mml.get("everyday_words"), list) else []

    return {
        "id": str(raw.get("id") or f"{repo_name}:{path.stem}"),
        "repo": repo_name,
        "repo_label": _humanize_repo(repo_name),
        "slug": path.stem,
        "title": str(raw.get("title") or path.stem.replace("-", " ").title()),
        "fundamental_limit": limit,
        "review_status": str(raw.get("review_status") or "draft_awaiting_meaning_review"),
        "claims_allowed": bool(raw.get("claims_allowed", False)),
        "provenance": {
            "source": str(prov.get("source") or f"{repo_name}/analysis/why-ladder/{path.name}"),
            "sha256": str(prov.get("sha256") or ""),
            "inspection_scope": str(prov.get("inspection_scope") or "selected_sections_read"),
        },
        "why_ladder": {
            "what_changed": str(wl.get("what_changed") or ""),
            "why_it_helps": str(wl.get("why_it_helps") or ""),
            "why_that_matters": str(wl.get("why_that_matters") or ""),
            "simple_picture": str(wl.get("simple_picture") or ""),
            "disproof_test": str(wl.get("disproof_test") or ""),
        },
        "mml": {
            "question_and_purpose": str(mml.get("question_and_purpose") or ""),
            "everyday_words": [str(w) for w in everyday_words[:8]],
            "layer_1_plain_answer": str(mml.get("layer_1_plain_answer") or ""),
            "answer_changing_condition": str(mml.get("answer_changing_condition") or ""),
            "familiar_situation": str(mml.get("familiar_situation") or ""),
            "what_analogy_does_not_preserve": str(mml.get("what_analogy_does_not_preserve") or ""),
            "transfer_scenario": str(transfer.get("scenario") or transfer.get("prompt") or ""),
            "transfer_question": str(transfer.get("question") or ""),
            "rubric": {
                "strong": str(rubric.get("strong") or ""),
                "partial": str(rubric.get("partial") or ""),
                "misconception": str(rubric.get("misconception") or ""),
            },
            "precise_terms": [
                {
                    "term": str(t.get("term") or ""),
                    "plain_meaning": str(t.get("plain_meaning") or t.get("meaning") or ""),
                }
                for t in precise_terms[:6]
                if isinstance(t, dict) and t.get("term")
            ],
        },
    }


def main() -> int:
    repos_summary: list[dict[str, Any]] = []
    all_packets: list[dict[str, Any]] = []
    limit_counts: Counter[str] = Counter()

    for entry in sorted(REPOS_ROOT.iterdir()):
        if not entry.is_dir() or entry.name in EXCLUDED_DIRS or entry.name.startswith("."):
            continue
        if not (entry / ".git").exists():
            continue
        wl_dir = entry / "analysis" / "why-ladder"
        packet_files = sorted(wl_dir.glob("*.json")) if wl_dir.is_dir() else []
        repo_packets: list[dict[str, Any]] = []
        for pf in packet_files:
            pkt = _extract_packet(entry.name, pf)
            if pkt is not None:
                repo_packets.append(pkt)
                all_packets.append(pkt)
                limit_counts[pkt["fundamental_limit"]] += 1

        labs_count = 0
        for lab_dir_name in ("labs", "experiments", "platform/experiments"):
            ld = entry / lab_dir_name
            if ld.is_dir():
                labs_count += len(list(ld.glob("*.py")))

        has_site = (entry / "site" / "index.html").is_file() or (entry / "docs" / "index.html").is_file()
        repos_summary.append({
            "name": entry.name,
            "label": _humanize_repo(entry.name),
            "packet_count": len(repo_packets),
            "labs_count": labs_count,
            "has_static_site": has_site,
            "limits": sorted({p["fundamental_limit"] for p in repo_packets}),
            "claims_allowed_count": sum(1 for p in repo_packets if p["claims_allowed"]),
        })

    payload = {
        "schema_version": "course-constellation.v1",
        "claims_allowed": False,
        "summary": {
            "total_repos": len(repos_summary),
            "repos_with_packets": sum(1 for r in repos_summary if r["packet_count"] > 0),
            "total_packets": len(all_packets),
            "total_labs": sum(r["labs_count"] for r in repos_summary),
            "limit_counts": {k: limit_counts.get(k, 0) for k in FUNDAMENTAL_LIMITS},
        },
        "repos": repos_summary,
        "packets": all_packets,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Wrote {OUT_PATH}: {payload['summary']['total_repos']} repos, "
        f"{payload['summary']['total_packets']} Why-Ladder MML packets, "
        f"{payload['summary']['total_labs']} Zero-GPU labs"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
