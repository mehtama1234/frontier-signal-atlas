#!/usr/bin/env python3
"""Build deterministic cross-repo Course & Project Constellation manifest for Signal-Desk Studio (/studio).

Scans sibling course/research repositories under COURSE_REPOS_ROOT (defaults to parent of frontier-signal-atlas),
merges deep_survey_md and verified_labs from studio-knowledge.json when available, computes a deterministic
plain-language audit on each packet, and writes `platform/frontend/src/data/course-constellation.json`.
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from pathlib import Path
from typing import Any

ATLAS_ROOT = Path(__file__).resolve().parents[1]
REPOS_ROOT = Path(os.environ.get("COURSE_REPOS_ROOT", str(ATLAS_ROOT.parent)))
STUDIO_KNOWLEDGE_PATH = ATLAS_ROOT / "platform" / "frontend" / "src" / "data" / "studio-knowledge.json"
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

BANNED_CLICHES = [
    "revolutionary",
    "paradigm shift",
    "state-of-the-art",
    "holistic",
    "unlocks",
    "seamless",
    "game-changer",
    "synergy",
]

CIRCULAR_WHY_WORDS = [
    "more robust",
    "more efficient",
    "works better",
    "better performance",
    "higher accuracy",
    "more scalable",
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


def _audit_plain_language(layer1_text: str, why_it_helps: str, sha256: str, disproof_test: str) -> dict[str, Any]:
    l1_low = layer1_text.lower()
    cliches = [w for w in BANNED_CLICHES if re.search(rf"\b{re.escape(w)}\b", l1_low)]
    why_low = why_it_helps.lower()
    circular = [w for w in CIRCULAR_WHY_WORDS if w in why_low]
    sentences = [s.strip() for s in re.split(r"[.!?]+", layer1_text) if s.strip()]
    word_counts = [len(s.split()) for s in sentences] or [0]
    avg_words = round(sum(word_counts) / len(word_counts), 1)
    return {
        "cliche_count": len(cliches),
        "circular_why_count": len(circular),
        "avg_sentence_words": avg_words,
        "has_sha256": len(sha256.strip()) >= 32,
        "has_disproof_test": len(disproof_test.strip()) >= 12,
    }


def _load_studio_knowledge_enrichment() -> tuple[dict[tuple[str, str], str], dict[str, list[dict[str, Any]]]]:
    deep_by_key: dict[tuple[str, str], str] = {}
    labs_by_repo: dict[str, list[dict[str, Any]]] = {}
    if not STUDIO_KNOWLEDGE_PATH.is_file():
        return deep_by_key, labs_by_repo
    try:
        sk = json.loads(STUDIO_KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return deep_by_key, labs_by_repo
    for course in sk.get("courses", []):
        repo = str(course.get("repo") or "")
        if not repo:
            continue
        if isinstance(course.get("verified_labs"), list):
            labs_by_repo[repo] = [
                {
                    "lab_id": str(lab.get("lab_id") or ""),
                    "passed": bool(lab.get("passed", False)),
                    "takeaway": str(lab.get("takeaway") or ""),
                }
                for lab in course["verified_labs"]
                if isinstance(lab, dict) and lab.get("lab_id")
            ]
        for pkt in course.get("packets", []):
            slug = str(pkt.get("slug") or "")
            deep = str(pkt.get("deep_survey_md") or "").strip()
            if slug and deep:
                deep_by_key[(repo, slug)] = deep
    return deep_by_key, labs_by_repo


def _extract_packet(
    repo_name: str,
    path: Path,
    deep_by_key: dict[tuple[str, str], str],
    labs_by_repo: dict[str, list[dict[str, Any]]],
) -> dict[str, Any] | None:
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

    question_and_purpose = str(mml.get("question_and_purpose") or "")
    layer_1_plain_answer = str(mml.get("layer_1_plain_answer") or "")
    answer_changing_condition = str(mml.get("answer_changing_condition") or "")
    why_it_helps = str(wl.get("why_it_helps") or "")
    disproof_test = str(wl.get("disproof_test") or "")
    sha256 = str(prov.get("sha256") or "")

    audit = _audit_plain_language(
        " ".join([question_and_purpose, layer_1_plain_answer, answer_changing_condition]),
        why_it_helps,
        sha256,
        disproof_test,
    )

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
            "sha256": sha256,
            "inspection_scope": str(prov.get("inspection_scope") or "selected_sections_read"),
        },
        "plain_language_audit": audit,
        "deep_survey_md": deep_by_key.get((repo_name, path.stem), ""),
        "verified_labs": labs_by_repo.get(repo_name, [])[:4],
        "why_ladder": {
            "what_changed": str(wl.get("what_changed") or ""),
            "why_it_helps": why_it_helps,
            "why_that_matters": str(wl.get("why_that_matters") or ""),
            "simple_picture": str(wl.get("simple_picture") or ""),
            "disproof_test": disproof_test,
        },
        "mml": {
            "question_and_purpose": question_and_purpose,
            "everyday_words": [str(w) for w in everyday_words[:8]],
            "layer_1_plain_answer": layer_1_plain_answer,
            "answer_changing_condition": answer_changing_condition,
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
    deep_by_key, labs_by_repo = _load_studio_knowledge_enrichment()
    repos_summary: list[dict[str, Any]] = []
    all_packets: list[dict[str, Any]] = []
    limit_counts: Counter[str] = Counter()

    for entry in sorted(REPOS_ROOT.iterdir()):
        if not entry.is_dir() or entry.name in EXCLUDED_DIRS or entry.name.startswith("."):
            continue
        if not (entry / ".git").exists():
            continue
        seen_slugs: set[str] = set()
        packet_files: list[Path] = []
        for candidate_dir in (entry / "analysis" / "why-ladder", entry / "mml"):
            if candidate_dir.is_dir():
                for pf in sorted(candidate_dir.glob("*.json")):
                    if pf.stem not in seen_slugs:
                        seen_slugs.add(pf.stem)
                        packet_files.append(pf)
        repo_packets: list[dict[str, Any]] = []
        for pf in packet_files:
            pkt = _extract_packet(entry.name, pf, deep_by_key, labs_by_repo)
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
        "schema_version": "course-constellation.v2",
        "claims_allowed": False,
        "summary": {
            "total_repos": len(repos_summary),
            "repos_with_packets": sum(1 for r in repos_summary if r["packet_count"] > 0),
            "total_packets": len(all_packets),
            "total_labs": sum(r["labs_count"] for r in repos_summary),
            "deep_surveys_count": sum(1 for p in all_packets if p["deep_survey_md"]),
            "zero_cliche_packets": sum(1 for p in all_packets if p["plain_language_audit"]["cliche_count"] == 0),
            "zero_circular_why_packets": sum(1 for p in all_packets if p["plain_language_audit"]["circular_why_count"] == 0),
            "limit_counts": {k: limit_counts.get(k, 0) for k in FUNDAMENTAL_LIMITS},
        },
        "repos": repos_summary,
        "packets": all_packets,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Wrote {OUT_PATH}: {payload['summary']['total_repos']} repos, "
        f"{payload['summary']['total_packets']} Why-Ladder MML packets "
        f"({payload['summary']['deep_surveys_count']} with deep writeups, "
        f"{payload['summary']['zero_cliche_packets']}/{payload['summary']['total_packets']} zero Layer-1 clichés, "
        f"{payload['summary']['zero_circular_why_packets']}/{payload['summary']['total_packets']} zero circular why-words), "
        f"{payload['summary']['total_labs']} Zero-GPU labs"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
