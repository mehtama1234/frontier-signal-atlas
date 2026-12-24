#!/usr/bin/env python3
"""Compile a unified, evidence-pinned fleet catalog across all mounted Signal-Desk OS repos.

Scans every sibling repository containing ``signal-desk.json`` (or falls back to
``frontier-signal-atlas`` alone when run in isolated CI) and normalizes:
  - ``mml/*.json``
  - ``analysis/why-ladder/*.json``
  - ``analysis/trends/*.json``
  - ``data/exports/lab-verification-results.json``
  - ``research/deep-surveys/*.md``

Never invents claims, numbers, or acceptance statuses; preserves exact
``source_sha256``, ``inspection_scope``, ``review_status``, and ``claims_allowed``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

FUNDAMENTAL_LIMITS = [
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def infer_category(repo_slug: str) -> str:
    s = repo_slug.lower()
    if s == "frontier-signal-atlas":
        return "Frontier Atlas"
    if any(k in s for k in ("finance", "financing", "game-theory", "neocloud")):
        return "Markets & Incentives"
    if any(k in s for k in ("robot", "control", "apmonitor", "aa203", "eigensteve")):
        return "Robotics & Control"
    if any(k in s for k in ("physics", "gravity", "topology", "geometry", "convex", "ee364a")):
        return "Physics & Optimization"
    if any(k in s for k in ("mackay", "information", "statistical", "rethinking", "rl-")):
        return "Inference & RL"
    if any(k in s for k in ("bio", "cell", "drug", "genome", "protein")):
        return "Biology & Drug Discovery"
    if any(k in s for k in ("distributed", "parallel", "cs149", "efficient", "jax", "scaling", "10714", "cs146s", "mlip", "ee290", "ai-for-systems", "harness")):
        return "Systems & Scaling"
    if any(k in s for k in ("llm", "reasoning", "architecture")):
        return "LLM Architecture & Reasoning"
    return "AI & World Models"


def humanize_repo_title(repo_slug: str, manifest: dict[str, Any]) -> str:
    title = manifest.get("title") or manifest.get("display_name")
    if isinstance(title, str) and title.strip():
        return title.strip()
    clean = repo_slug.replace("-concepts-research", "").replace("-", " ").strip()
    words = []
    acronyms = {
        "ai", "ml", "lm", "rl", "gpu", "mit", "cmu", "lmu", "ammi", "d2l",
        "jax", "mmai", "mlip", "cs146s", "cs149", "cs329a", "cs329h", "cs336",
        "ee290", "ee364a", "aa203", "cis6280", "64210", "65840", "65940",
        "68210", "6s184", "10714", "11768", "upenn",
    }
    for w in clean.split():
        lw = w.lower()
        if lw in acronyms:
            words.append(w.upper())
        else:
            words.append(w.capitalize())
    return " ".join(words)


def _str(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, str):
        return val.strip()
    if isinstance(val, (int, float, bool)):
        return str(val)
    if isinstance(val, list):
        return "; ".join(_str(x) for x in val if _str(x))
    if isinstance(val, dict):
        for key in ("text", "summary", "example", "claim", "scenario", "description", "statement"):
            if key in val and _str(val[key]):
                return _str(val[key])
        return json.dumps(val, ensure_ascii=False)
    return str(val)


def _str_list(val: Any) -> list[str]:
    if not isinstance(val, list):
        return []
    out: list[str] = []
    for item in val:
        if isinstance(item, str) and item.strip():
            out.append(item.strip())
        elif isinstance(item, dict):
            term = _str(item.get("term") or item.get("word") or item.get("name") or item.get("title"))
            meaning = _str(item.get("plain_meaning") or item.get("meaning") or item.get("definition") or item.get("anchor"))
            if term and meaning:
                out.append(f"{term}: {meaning}")
            elif term:
                out.append(term)
            elif meaning:
                out.append(meaning)
    return out


def normalize_packet(
    pkt: dict[str, Any],
    *,
    repo_slug: str,
    repo_title: str,
    category: str,
    kind: str,
    rel_path: str,
    file_stem: str,
) -> dict[str, Any] | None:
    wl = pkt.get("why_ladder")
    if not isinstance(wl, dict) or not wl:
        return None

    limit = _str(wl.get("fundamental_limit")).lower()
    if limit not in FUNDAMENTAL_LIMITS:
        limit = "boundary_constraint"

    mml = pkt.get("mml") if isinstance(pkt.get("mml"), dict) else {}
    l1 = mml.get("layer_1") if isinstance(mml.get("layer_1"), dict) else mml
    l2 = mml.get("layer_2") if isinstance(mml.get("layer_2"), dict) else mml
    l3 = mml.get("layer_3") if isinstance(mml.get("layer_3"), dict) else mml

    # Layer 1
    puzzle = _str(l1.get("question_and_purpose") or pkt.get("question_and_purpose"))
    everyday_words = _str_list(l1.get("everyday_words") or pkt.get("everyday_words"))
    plain_answer = _str(l1.get("layer_1_plain_answer") or pkt.get("layer_1_plain_answer"))
    answer_changing = _str(
        l1.get("answer_changing_condition")
        or pkt.get("answer_changing_condition")
        or (pkt.get("boundary") or {}).get("answer_changing_condition")
        if isinstance(pkt.get("boundary"), dict)
        else l1.get("answer_changing_condition") or pkt.get("answer_changing_condition")
    )

    # Layer 2
    fam = l2.get("familiar_situation") if "familiar_situation" in l2 else pkt.get("familiar_situation")
    if isinstance(fam, dict):
        analogy = _str(fam.get("example") or fam.get("analogy") or fam.get("situation") or fam)
        analogy_breaks = _str(
            fam.get("what_analogy_does_not_preserve")
            or l2.get("what_analogy_does_not_preserve")
            or pkt.get("what_analogy_does_not_preserve")
        )
    else:
        analogy = _str(fam)
        analogy_breaks = _str(l2.get("what_analogy_does_not_preserve") or pkt.get("what_analogy_does_not_preserve"))

    tr = l2.get("transfer") if isinstance(l2.get("transfer"), dict) else (pkt.get("transfer") if isinstance(pkt.get("transfer"), dict) else {})
    rb = (
        tr.get("rubric")
        if isinstance(tr.get("rubric"), dict)
        else (
            l2.get("rubric")
            if isinstance(l2.get("rubric"), dict)
            else (pkt.get("rubric") if isinstance(pkt.get("rubric"), dict) else {})
        )
    )

    # Layer 3
    precise_terms = _str_list(l3.get("precise_terms") or pkt.get("precise_terms"))
    course_anchors = _str_list(l3.get("course_anchors") or pkt.get("course_anchors"))
    ev = l3.get("evidence") if "evidence" in l3 else pkt.get("evidence")
    evidence_summary = _str(ev)

    # Provenance & review status
    prov = pkt.get("provenance") if isinstance(pkt.get("provenance"), dict) else {}
    rev = pkt.get("revision_data") if isinstance(pkt.get("revision_data"), dict) else {}
    ev_dict = ev if isinstance(ev, dict) else {}

    source_path = _str(
        pkt.get("source_path")
        or prov.get("source")
        or prov.get("source_path")
        or ev_dict.get("source")
        or ev_dict.get("source_path")
        or rel_path
    )
    source_sha256 = _str(
        pkt.get("source_sha256")
        or prov.get("sha256")
        or prov.get("source_sha256")
        or ev_dict.get("source_sha256")
        or ev_dict.get("sha256")
    )
    inspection_scope = _str(
        pkt.get("inspection_scope")
        or prov.get("inspection_scope")
        or ev_dict.get("inspection_scope")
        or "selected_sections_read"
    )
    review_status = _str(
        pkt.get("review_status")
        or rev.get("review_status")
        or "draft_awaiting_meaning_review"
    )
    claims_allowed = bool(
        pkt.get("claims_allowed")
        if "claims_allowed" in pkt
        else rev.get("claims_allowed", False)
    )

    # 3-Lens triangulation (for frontier trends)
    tl_raw = pkt.get("three_lenses")
    three_lenses = None
    if isinstance(tl_raw, dict) and tl_raw:
        three_lenses = {
            "academia_signal": _str(tl_raw.get("academia_signal")),
            "industrial_lab_signal": _str(tl_raw.get("industrial_lab_signal")),
            "industry_signal": _str(tl_raw.get("industry_signal")),
            "gap_diagnosis": _str(tl_raw.get("gap_diagnosis")),
        }

    return {
        "uid": f"{repo_slug}:{kind}:{file_stem}",
        "id": _str(pkt.get("id") or file_stem),
        "slug": file_stem,
        "repo": repo_slug,
        "repo_title": repo_title,
        "category": category,
        "title": _str(pkt.get("title") or file_stem.replace("-", " ").title()),
        "kind": kind,
        "fundamental_limit": limit,
        "review_status": review_status,
        "claims_allowed": claims_allowed,
        "source_path": source_path,
        "source_sha256": source_sha256,
        "inspection_scope": inspection_scope,
        "why_ladder": {
            "what_changed": _str(wl.get("what_changed")),
            "why_it_helps": _str(wl.get("why_it_helps")),
            "why_that_matters": _str(wl.get("why_that_matters")),
            "fundamental_limit": limit,
            "simple_picture": _str(wl.get("simple_picture")),
            "disproof_test": _str(wl.get("disproof_test")),
        },
        "layer_1": {
            "puzzle": puzzle,
            "everyday_words": everyday_words[:8],
            "plain_answer": plain_answer,
            "answer_changing_condition": answer_changing,
        },
        "layer_2": {
            "analogy": analogy,
            "analogy_breaks": analogy_breaks,
            "transfer_scenario": _str(tr.get("scenario") or tr.get("setting") or tr.get("prompt")),
            "transfer_question": _str(tr.get("question") or tr.get("task")),
            "rubric": {
                "strong": _str(rb.get("strong")),
                "partial": _str(rb.get("partial")),
                "misconception": _str(rb.get("misconception")),
            },
        },
        "layer_3": {
            "precise_terms": precise_terms[:10],
            "course_anchors": course_anchors[:8],
            "evidence_summary": evidence_summary[:600],
        },
        "three_lenses": three_lenses,
    }


def extract_survey_title(md_path: Path) -> str:
    try:
        for line in md_path.read_text(encoding="utf-8").splitlines()[:20]:
            s = line.strip()
            if s.startswith("# "):
                return s[2:].strip()
    except Exception:
        pass
    return md_path.stem.replace("-", " ").title()


def build_catalog(workspace_root: Path) -> dict[str, Any]:
    candidates: list[Path] = []
    if workspace_root.is_dir():
        for child in sorted(workspace_root.iterdir()):
            if child.is_dir() and ((child / "signal-desk.json").is_file() or (child / "analysis" / "trends").is_dir()):
                candidates.append(child)
    if not candidates:
        candidates = [ROOT]

    repos_out: list[dict[str, Any]] = []
    concepts_out: list[dict[str, Any]] = []
    labs_out: list[dict[str, Any]] = []
    limit_totals: dict[str, int] = {k: 0 for k in FUNDAMENTAL_LIMITS}

    for repo_dir in candidates:
        repo_slug = repo_dir.name
        manifest = load_json(repo_dir / "signal-desk.json") or {}
        repo_title = humanize_repo_title(repo_slug, manifest)
        category = infer_category(repo_slug)

        repo_concepts: list[dict[str, Any]] = []
        seen_slugs: set[str] = set()

        for kind, subdir in (
            ("trend", repo_dir / "analysis" / "trends"),
            ("mml", repo_dir / "mml"),
            ("why_ladder", repo_dir / "analysis" / "why-ladder"),
        ):
            if not subdir.is_dir():
                continue
            for jf in sorted(subdir.glob("*.json")):
                raw = load_json(jf)
                if not isinstance(raw, dict):
                    continue
                dedupe_key = f"{kind}:{jf.stem}"
                if dedupe_key in seen_slugs:
                    continue
                norm = normalize_packet(
                    raw,
                    repo_slug=repo_slug,
                    repo_title=repo_title,
                    category=category,
                    kind=kind,
                    rel_path=str(jf.relative_to(repo_dir)),
                    file_stem=jf.stem,
                )
                if norm:
                    seen_slugs.add(dedupe_key)
                    repo_concepts.append(norm)
                    limit_totals[norm["fundamental_limit"]] += 1

        # Labs
        repo_labs: list[dict[str, Any]] = []
        lab_file = repo_dir / "data" / "exports" / "lab-verification-results.json"
        if lab_file.is_file():
            lab_payload = load_json(lab_file) or {}
            for item in lab_payload.get("labs") or []:
                if not isinstance(item, dict):
                    continue
                lim = _str(item.get("fundamental_limit")).lower()
                if lim not in FUNDAMENTAL_LIMITS:
                    lim = "boundary_constraint"
                metrics = item.get("metrics") if isinstance(item.get("metrics"), dict) else {}
                clean_metrics: dict[str, Any] = {}
                for mk, mv in list(metrics.items())[:12]:
                    if isinstance(mv, (int, float, bool, str)):
                        clean_metrics[str(mk)] = mv
                lab_rec = {
                    "uid": f"{repo_slug}:{_str(item.get('lab_id') or item.get('id') or len(repo_labs))}",
                    "repo": repo_slug,
                    "repo_title": repo_title,
                    "category": category,
                    "lab_id": _str(item.get("lab_id") or item.get("id") or f"lab_{len(repo_labs)+1}"),
                    "topic": _str(item.get("topic") or item.get("title") or item.get("lab_id")),
                    "fundamental_limit": lim,
                    "metrics": clean_metrics,
                }
                repo_labs.append(lab_rec)
                labs_out.append(lab_rec)

        # Surveys
        surveys_dir = repo_dir / "research" / "deep-surveys"
        surveys: list[dict[str, str]] = []
        if surveys_dir.is_dir():
            for mf in sorted(surveys_dir.glob("*.md")):
                surveys.append({
                    "slug": mf.stem,
                    "title": extract_survey_title(mf),
                    "path": f"research/deep-surveys/{mf.name}",
                })

        repo_limit_counts = {k: 0 for k in FUNDAMENTAL_LIMITS}
        for c in repo_concepts:
            repo_limit_counts[c["fundamental_limit"]] += 1

        concepts_out.extend(repo_concepts)
        repos_out.append({
            "slug": repo_slug,
            "title": repo_title,
            "category": category,
            "domain_id": _str(manifest.get("domain_id") or repo_slug),
            "concept_count": len(repo_concepts),
            "trend_count": sum(1 for c in repo_concepts if c["kind"] == "trend"),
            "mml_count": sum(1 for c in repo_concepts if c["kind"] == "mml"),
            "why_ladder_count": sum(1 for c in repo_concepts if c["kind"] == "why_ladder"),
            "lab_count": len(repo_labs),
            "survey_count": len(surveys),
            "limits": repo_limit_counts,
            "surveys": surveys[:12],
        })

    payload = {
        "schema_version": "signal-desk-fleet-catalog/1",
        "generated_at": utc_now_iso(),
        "summary": {
            "repos": len(repos_out),
            "concepts": len(concepts_out),
            "trends": sum(1 for c in concepts_out if c["kind"] == "trend"),
            "mml_packets": sum(1 for c in concepts_out if c["kind"] == "mml"),
            "why_ladder_packets": sum(1 for c in concepts_out if c["kind"] == "why_ladder"),
            "labs": len(labs_out),
            "surveys": sum(r["survey_count"] for r in repos_out),
            "accepted_concepts": sum(1 for c in concepts_out if c["claims_allowed"]),
            "draft_concepts": sum(1 for c in concepts_out if not c["claims_allowed"]),
            "limit_totals": limit_totals,
        },
        "repos": repos_out,
        "concepts": concepts_out,
        "labs": labs_out,
    }
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Build unified Signal-Desk OS fleet catalog JSON.")
    parser.add_argument("--workspace-root", default=str(ROOT.parent), help="Directory containing Signal-Desk repos")
    parser.add_argument("--out", default=str(ROOT / "data" / "fleet-catalog.json"), help="Output catalog JSON path")
    parser.add_argument("--also-copy", action="append", default=[], help="Optional extra paths to copy the catalog to")
    args = parser.parse_args()

    payload = build_catalog(Path(args.workspace_root).resolve())
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(serialized, encoding="utf-8")

    for extra in args.also_copy:
        extra_path = Path(extra).resolve()
        extra_path.parent.mkdir(parents=True, exist_ok=True)
        extra_path.write_text(serialized, encoding="utf-8")

    print(json.dumps({
        "out": str(out_path),
        "bytes": len(serialized.encode("utf-8")),
        "sha256": digest,
        **payload["summary"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
