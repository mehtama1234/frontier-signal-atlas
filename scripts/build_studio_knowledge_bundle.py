#!/usr/bin/env python3
"""Build platform/frontend/src/data/studio-knowledge.json from all 10 course repos + paper findings."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ORG_ROOT = ROOT.parent
OUT = ROOT / "platform" / "frontend" / "src" / "data" / "studio-knowledge.json"

COURSE_CATALOG = [
    ("mit-game-theory-concepts-research", "MIT 14.12 Game Theory", "Strategic Agents, Auctions & Markets"),
    ("rl-first-principles", "RL First Principles", "Bellman Backups, Control & DeepSeek-R1"),
    ("stanford-cs329a-self-improving-ai-agents-concepts-research", "Stanford CS329A", "Self-Improving AI Agents & Verifiers"),
    ("stanford-aa203-optimal-learning-control-concepts-research", "Stanford AA203", "Optimal & Learning-Based Control"),
    ("stanford-course-concepts-research", "Stanford CS224R / CME295 / CME296", "Transformers, Diffusion & Deep RL"),
    ("ammi-geometric-deep-learning-2022", "AMMI Geometric Deep Learning", "Symmetry, Equivariance & Graphs"),
    ("eigensteve-concepts-research", "Eigensteve Data-Driven Dynamics", "SINDy, Koopman & Kalman Control"),
    ("lmu-physics-course-concepts-research", "LMU Statistical Physics", "Phase Transitions, Ising & Kuramoto"),
    ("gravity-light-course-concepts-research", "Gravity & Light", "Curvature, Geodesics & Invariants"),
    ("topology-geometry-course-concepts-research", "Topology & Geometry", "Fixed Points, Winding & Obstructions"),
    ("princeton-warren-powell-sda-concepts-research", "Princeton Sequential Decision Analytics", "Universal Modeling, 4 Policy Classes & Optimal Learning"),
    ("umar-jamil-distributed-training-concepts-research", "Distributed Training from First Principles", "MLA, 5D Parallelism, Zero Bubble & MoE"),
]


def normalize_packet(repo: str, path: Path, raw: dict[str, Any]) -> dict[str, Any] | None:
    title = str(raw.get("title", "")).strip()
    if not title:
        return None
    wl = raw.get("why_ladder", {}) if isinstance(raw.get("why_ladder"), dict) else {}
    limit = str(wl.get("fundamental_limit") or raw.get("fundamental_limit") or "").strip()
    if not limit:
        return None

    # Support both canonical top-level MML schema and nested mml.layer_1/2/3 schema
    mml = raw.get("mml", {}) if isinstance(raw.get("mml"), dict) else {}
    l1 = mml.get("layer_1", {}) if isinstance(mml.get("layer_1"), dict) else {}
    l2 = mml.get("layer_2", {}) if isinstance(mml.get("layer_2"), dict) else {}
    l3 = mml.get("layer_3", {}) if isinstance(mml.get("layer_3"), dict) else {}

    question = str(raw.get("question_and_purpose") or l1.get("question_and_purpose") or "").strip()
    plain_answer = str(raw.get("layer_1_plain_answer") or l1.get("layer_1_plain_answer") or "").strip()
    flip_cond = str(raw.get("answer_changing_condition") or l1.get("answer_changing_condition") or "").strip()
    ew = raw.get("everyday_words") or l1.get("everyday_words") or []

    fam = raw.get("familiar_situation") if isinstance(raw.get("familiar_situation"), dict) else {}
    analogy = str(fam.get("example") or l2.get("familiar_situation") or "").strip()
    analogy_break = str(fam.get("what_analogy_does_not_preserve") or l2.get("what_analogy_does_not_preserve") or "").strip()

    tr = raw.get("transfer") if isinstance(raw.get("transfer"), dict) else (l2.get("transfer") if isinstance(l2.get("transfer"), dict) else {})
    tr_prompt = str(tr.get("prompt") or (f"{tr.get('scenario', '')} {tr.get('question', '')}").strip()).strip()
    rb = raw.get("rubric") if isinstance(raw.get("rubric"), dict) else (tr.get("rubric") if isinstance(tr.get("rubric"), dict) else {})

    terms_raw = raw.get("precise_terms") or l3.get("precise_terms") or []
    precise_terms = []
    if isinstance(terms_raw, list):
        for item in terms_raw[:6]:
            if isinstance(item, dict):
                precise_terms.append({
                    "term": str(item.get("term") or item.get("name") or ""),
                    "plain_anchor": str(item.get("plain_anchor") or item.get("plain_meaning") or item.get("meaning") or ""),
                    "role": str(item.get("role") or item.get("definition") or ""),
                })

    rev = raw.get("revision_data") if isinstance(raw.get("revision_data"), dict) else {}
    review_status = str(rev.get("review_status") or raw.get("review_status") or "draft_awaiting_meaning_review")
    claims_allowed = bool(rev.get("claims_allowed") if "claims_allowed" in rev else raw.get("claims_allowed", False))
    sha = str(raw.get("source_sha256") or raw.get("provenance", {}).get("sha256", "") if isinstance(raw.get("provenance"), dict) else raw.get("source_sha256", ""))
    src = str(raw.get("source") or (raw.get("provenance", {}).get("source", "") if isinstance(raw.get("provenance"), dict) else ""))

    if not question or not plain_answer:
        return None

    return {
        "id": str(raw.get("id", f"{repo}:{path.stem}")),
        "slug": path.stem,
        "repo": repo,
        "rel_path": str(path.relative_to(ORG_ROOT / repo)),
        "title": title,
        "fundamental_limit": limit,
        "review_status": review_status,
        "claims_allowed": claims_allowed,
        "source": src,
        "source_sha256": sha[:16] if sha else "",
        "layer_1": {
            "question_and_purpose": question,
            "everyday_words": [str(w) for w in ew[:6]],
            "plain_answer": plain_answer,
            "answer_changing_condition": flip_cond or str(raw.get("boundary", "")),
        },
        "layer_2": {
            "analogy": analogy,
            "what_analogy_does_not_preserve": analogy_break,
            "transfer_prompt": tr_prompt,
            "rubric": {
                "strong": str(rb.get("strong", "")),
                "partial": str(rb.get("partial", "")),
                "misconception": str(rb.get("misconception", "")),
            },
        },
        "layer_3": {
            "what_changed": str(wl.get("what_changed", "")),
            "why_it_helps": str(wl.get("why_it_helps", "")),
            "why_that_matters": str(wl.get("why_that_matters", "")),
            "simple_picture": str(wl.get("simple_picture", "")),
            "disproof_test": str(wl.get("disproof_test", "")),
            "precise_terms": precise_terms,
        },
    }


def pretty_repo_title(repo_name: str) -> tuple[str, str]:
    cleaned = repo_name.removesuffix("-concepts-research").replace("-", " ")
    words = [w.upper() if w in {"mit", "cmu", "lmu", "rl", "ai", "ml", "gpu", "jax", "d2l", "ammi", "upenn", "mlsys", "nvlabs", "nvidia", "salp"} or (len(w) <= 6 and any(ch.isdigit() for ch in w)) else w.capitalize() for w in cleaned.split()]
    return " ".join(words), "First-Principles Signal-Desk Course & Concept Repo"


def main() -> int:
    graph = json.loads((ROOT / "data" / "course-graph.json").read_text(encoding="utf-8"))
    graph_counts = {r["repo"]: r["packets_harvested"] for r in graph.get("repos", [])}
    papers = json.loads((ROOT / "data" / "paper-findings.json").read_text(encoding="utf-8"))["papers"]

    catalog: list[tuple[str, str, str]] = list(COURSE_CATALOG)
    known_repos = {r for r, _, _ in catalog}
    skip_repos = {"frontier-signal-atlas", "signal-desk-ui", "first-principles-signal-os", "agent-os-platform", "world-models-os"}
    for child in sorted(ORG_ROOT.iterdir()):
        if not child.is_dir() or child.name in known_repos or child.name in skip_repos or child.name.startswith("."):
            continue
        if any((child / sub).is_dir() for sub in ("mml", "analysis/mml", "analysis/why-ladder")):
            title, sub = pretty_repo_title(child.name)
            catalog.append((child.name, title, sub))

    courses = []
    all_featured_packets = []
    extra_corpus: list[dict[str, str]] = []
    existing_corpus_ids = {str(e.get("id", "")) for e in graph.get("entries", [])}

    for repo_name, short_title, subtitle in catalog:
        repo_dir = ORG_ROOT / repo_name
        if not repo_dir.exists():
            continue

        # Prefer canonical mml/*.json pillars first, then analysis/mml/*.json and analysis/why-ladder/*.json
        candidates: list[Path] = []
        for pat in ["mml/*.json", "analysis/mml/*.json", "analysis/why-ladder/*.json"]:
            for p in sorted(repo_dir.glob(pat)):
                if p.name.endswith(".packet.json") or p.name.startswith("_"):
                    continue
                candidates.append(p)

        seen_slugs: set[str] = set()
        packets = []
        total_valid_in_repo = 0
        for p in candidates:
            if p.stem in seen_slugs:
                continue
            try:
                raw = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(raw, dict):
                continue
            norm = normalize_packet(repo_name, p, raw)
            if norm:
                total_valid_in_repo += 1
                seen_slugs.add(p.stem)
                if norm["id"] not in existing_corpus_ids:
                    existing_corpus_ids.add(norm["id"])
                    extra_corpus.append({
                        "id": norm["id"],
                        "repo": repo_name,
                        "title": norm["title"],
                        "fundamental_limit": norm["fundamental_limit"],
                        "packet_url": f"https://github.com/mehtama1234/{repo_name}/blob/main/{norm['rel_path']}",
                    })
                if len(packets) < (10 if repo_name in known_repos else 4):
                    survey_file = repo_dir / "research" / "deep-surveys" / f"{p.stem}.md"
                    if survey_file.is_file():
                        norm["deep_survey_md"] = survey_file.read_text(encoding="utf-8")[:6000]
                    else:
                        norm["deep_survey_md"] = ""
                    packets.append(norm)

        if not packets:
            continue

        limit_counts = Counter(pkt["fundamental_limit"] for pkt in packets)

        # Optional lab verification results + Drive NotebookLM sync state
        labs_data = []
        lab_res_path = repo_dir / "data" / "exports" / "lab-verification-results.json"
        if lab_res_path.is_file():
            try:
                labs_data = json.loads(lab_res_path.read_text(encoding="utf-8")).get("labs", [])
            except Exception:
                labs_data = []

        drive_url = ""
        drive_state_path = repo_dir / "data" / "state" / "gdrive_sync_state.json"
        if drive_state_path.is_file():
            try:
                ds = json.loads(drive_state_path.read_text(encoding="utf-8"))
                fid = ds.get("subfolder_id") or ds.get("folder_id") or ""
                if fid:
                    drive_url = f"https://drive.google.com/drive/folders/{fid}"
            except Exception:
                pass

        podcast_prompts: dict[str, str] = {}
        nb_dir = repo_dir / "data" / "exports" / "notebooklm"
        if nb_dir.is_dir():
            for pf in sorted(nb_dir.glob("*-podcast-prompt.txt")):
                slug = pf.name.removesuffix("-podcast-prompt.txt")
                podcast_prompts[slug] = pf.read_text(encoding="utf-8").strip()

        courses.append({
            "repo": repo_name,
            "title": short_title,
            "subtitle": subtitle,
            "repo_url": f"https://github.com/mehtama1234/{repo_name}",
            "total_harvested_packets": max(graph_counts.get(repo_name, 0), total_valid_in_repo),
            "featured_count": len(packets),
            "limit_counts": dict(limit_counts),
            "drive_folder_url": drive_url,
            "podcast_prompts": podcast_prompts,
            "verified_labs": [
                {
                    "lab_id": lb.get("lab_id", ""),
                    "topic": lb.get("topic", ""),
                    "fundamental_limit": lb.get("fundamental_limit", ""),
                    "passed": bool(lb.get("passed", True)),
                    "takeaway": str(lb.get("takeaway", "")),
                }
                for lb in labs_data
            ],
            "packets": packets,
        })
        all_featured_packets.extend(packets)

    # Build 4-column Constellation graph edges
    course_to_limit: list[dict[str, Any]] = []
    for c in courses:
        for lim, cnt in c["limit_counts"].items():
            course_to_limit.append({"from": c["repo"], "to": lim, "weight": cnt})

    limit_to_paper = [{"from": p["fundamental_limit"], "to": p["id"]} for p in papers]
    paper_to_north_star = [{"from": p["id"], "to": p["north_star_owner"]} for p in papers]

    corpus_index = [
        {
            "id": str(e.get("id", "")),
            "repo": str(e.get("repo", "")),
            "title": str(e.get("title", "")),
            "fundamental_limit": str(e.get("fundamental_limit", "")),
            "packet_url": str(e.get("packet_url", "")),
        }
        for e in graph.get("entries", [])
    ] + extra_corpus

    bundle = {
        "version": "1.2",
        "total_course_repos": len(courses),
        "total_harvested_packets": len(corpus_index),
        "total_featured_packets": len(all_featured_packets),
        "total_papers": len(papers),
        "courses": courses,
        "corpus_index": corpus_index,
        "constellation": {
            "course_to_limit": course_to_limit,
            "limit_to_paper": limit_to_paper,
            "paper_to_north_star": paper_to_north_star,
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"built studio-knowledge.json: {len(courses)} courses, {len(all_featured_packets)} featured 3-layer packets, "
        f"{len(corpus_index)} corpus index entries, {len(papers)} papers -> {OUT.relative_to(ROOT)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
