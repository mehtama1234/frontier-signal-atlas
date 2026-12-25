#!/usr/bin/env python3
"""Reusable Cross-Course Signal Desk Fleet Studio Compiler.

Scans sibling course repositories (mml/*.json, analysis/why-ladder/*.json),
frontier-signal-atlas trends (analysis/trends/*.json), and world-models-os
platform metadata, then emits a self-contained, zero-dependency editorial
HTML/CSS/JS app at site/fleet-studio.html using @mehtama1234/signal-desk-ui's
exact palette and typography.

Strictly evidence-pinned: reads ONLY real local files and preserves exact
review_status and claims_allowed provenance without inventing numbers or titles.
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
from collections import Counter
from datetime import datetime, timezone
from typing import Any

FUNDAMENTAL_LIMITS = [
    {
        "id": "information",
        "label": "Information",
        "short": "Information",
        "color": "#456657",
        "plain": "What cannot be measured, observed, or distinguished from the data available.",
    },
    {
        "id": "boundary_constraint",
        "label": "Boundary Constraint",
        "short": "Boundary",
        "color": "#c8522a",
        "plain": "Hard physical, geometric, memory, energy, or topological ceilings you cannot cross.",
    },
    {
        "id": "waiting_or_movement",
        "label": "Waiting / Movement",
        "short": "Waiting / Move",
        "color": "#8f5b34",
        "plain": "Latency, bandwidth, data movement, or synchronization bottlenecks between parts.",
    },
    {
        "id": "feedback_or_delay",
        "label": "Feedback / Delay",
        "short": "Feedback / Delay",
        "color": "#5b6e58",
        "plain": "Closed-loop drift, compounding errors, or delayed consequences that destabilize action.",
    },
    {
        "id": "sample_support",
        "label": "Sample Support",
        "short": "Sample Support",
        "color": "#7b5244",
        "plain": "Too few examples, missing coverage, or finite-sample variance in unseen regimes.",
    },
    {
        "id": "incentive_or_proxy_gap",
        "label": "Incentive / Proxy Gap",
        "short": "Proxy / Incentive",
        "color": "#a84426",
        "plain": "Misaligned scores, reward hacking, or strategic actors exploiting an imperfect proxy.",
    },
]

LIMIT_IDS = {item["id"] for item in FUNDAMENTAL_LIMITS}

DISCIPLINE_RULES = [
    ("Frontier Synthesis", ["frontier-signal-atlas"]),
    (
        "Robotics & Control",
        [
            "nvidia-rl-for-real",
            "stanford-aa203",
            "mit-64210",
            "mit-68210",
            "apmonitor",
            "eigensteve",
        ],
    ),
    (
        "World Models & Vision",
        [
            "upenn-cis6280",
            "world-models-os",
            "mit-6s184",
            "mit-mmai",
        ],
    ),
    (
        "RL & Self-Improving Agents",
        [
            "rl-first-principles",
            "stanford-cs329a",
            "stanford-cs329h",
            "cmu-11768",
        ],
    ),
    (
        "AI Systems & Scaling",
        [
            "jax-ml-scaling-book",
            "berkeley-ee290",
            "cmu-10714",
            "cmu-mlip",
            "mit-65840",
            "mit-65940",
            "stanford-cs149",
            "stanford-cs336",
            "stanford-cs146s",
            "d2l-dive-into-deep-learning",
            "gpu-compute-financing",
        ],
    ),
    (
        "Theory, Math & Physics",
        [
            "ammi-geometric-deep-learning",
            "david-mackay",
            "stanford-ee364a",
            "statistical-rethinking",
            "gravity-light",
            "lmu-physics",
            "topology-geometry",
            "mit-game-theory",
            "ai-safety-mechanistic-interp",
            "stanford-course-concepts",
            "salp-letter",
        ],
    ),
]


def classify_discipline(repo_name: str) -> str:
    low = repo_name.lower()
    for disc, prefixes in DISCIPLINE_RULES:
        for p in prefixes:
            if p in low:
                return disc
    return "Other Courses"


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
        # Prefer common human-readable subkeys
        for k in ("example", "prompt", "scenario", "question", "text", "summary", "description"):
            if k in val and isinstance(val[k], str):
                return val[k].strip()
        return "; ".join(f"{k}: {_str(v)}" for k, v in val.items() if _str(v))
    return str(val).strip()


def read_repo_title(repo_dir: pathlib.Path) -> str:
    sd_path = repo_dir / "signal-desk.json"
    if sd_path.is_file():
        try:
            sd = json.loads(sd_path.read_text(encoding="utf-8"))
            if isinstance(sd, dict):
                for key in ("title", "repo_title", "display_name", "name"):
                    if isinstance(sd.get(key), str) and sd[key].strip():
                        return sd[key].strip()
        except Exception:
            pass
    readme_path = repo_dir / "README.md"
    if readme_path.is_file():
        try:
            for line in readme_path.read_text(encoding="utf-8", errors="ignore").splitlines()[:15]:
                if line.startswith("# "):
                    return line[2:].strip().replace("`", "")
        except Exception:
            pass
    return repo_dir.name


def read_repo_tagline(repo_dir: pathlib.Path) -> str:
    readme_path = repo_dir / "README.md"
    if not readme_path.is_file():
        return ""
    try:
        for line in readme_path.read_text(encoding="utf-8", errors="ignore").splitlines()[:25]:
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("![") or s.startswith("[!["):
                continue
            if s.startswith("> "):
                return s[2:].strip()
            if len(s) > 25:
                return s[:220]
    except Exception:
        pass
    return ""


def normalize_precise_terms(raw: Any) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    if not isinstance(raw, list):
        return out
    for item in raw:
        if isinstance(item, dict):
            term = _str(item.get("term") or item.get("name"))
            anchor = _str(
                item.get("plain_anchor")
                or item.get("plain_meaning")
                or item.get("meaning")
                or item.get("anchor")
                or item.get("role")
            )
            if term:
                out.append({"term": term, "anchor": anchor})
        elif isinstance(item, str) and item.strip():
            out.append({"term": item.strip(), "anchor": ""})
    return out


def normalize_everyday_words(raw: Any) -> list[str]:
    if not isinstance(raw, list):
        return []
    out = []
    for item in raw:
        if isinstance(item, str) and item.strip():
            out.append(item.strip())
        elif isinstance(item, dict):
            w = _str(item.get("word") or item.get("term"))
            if w:
                out.append(w)
    return out


def normalize_packet(
    obj: dict[str, Any],
    repo_name: str,
    repo_title: str,
    category: str,
    file_path: pathlib.Path,
    atlas_root: pathlib.Path,
) -> dict[str, Any] | None:
    if not isinstance(obj, dict):
        return None
    if "why_ladder" not in obj and "mml" not in obj and "layer_1_plain_answer" not in obj:
        return None

    wl = obj.get("why_ladder") if isinstance(obj.get("why_ladder"), dict) else {}
    fundamental_limit = _str(wl.get("fundamental_limit") or obj.get("fundamental_limit"))
    if fundamental_limit not in LIMIT_IDS:
        return None

    slug = _str(obj.get("slug")) or file_path.stem
    pkt_id = _str(obj.get("id")) or f"{repo_name}:{slug}"
    title = _str(obj.get("title")) or slug.replace("-", " ").title()

    contract = obj.get("contract") if isinstance(obj.get("contract"), dict) else {}
    rev = obj.get("revision_data") if isinstance(obj.get("revision_data"), dict) else {}
    review_status = (
        _str(obj.get("review_status"))
        or _str(contract.get("review_status"))
        or _str(rev.get("review_status"))
        or _str(rev.get("status"))
        or "draft_awaiting_meaning_review"
    )
    claims_allowed = obj.get("claims_allowed")
    if claims_allowed is None:
        claims_allowed = contract.get("claims_allowed")
    if claims_allowed is None:
        claims_allowed = rev.get("claims_allowed")
    claims_allowed = bool(claims_allowed) if claims_allowed is not None else False

    # Extract MML layers across the 3 schema variants
    mml = obj.get("mml") if isinstance(obj.get("mml"), dict) else {}
    l1_src = mml.get("layer_1") if isinstance(mml.get("layer_1"), dict) else (mml if mml else obj)
    l2_src = mml.get("layer_2") if isinstance(mml.get("layer_2"), dict) else (mml if mml else obj)
    l3_src = mml.get("layer_3") if isinstance(mml.get("layer_3"), dict) else (mml if mml else obj)

    everyday_words = normalize_everyday_words(
        l1_src.get("everyday_words") or obj.get("everyday_words")
    )
    question_and_purpose = _str(
        l1_src.get("question_and_purpose") or obj.get("question_and_purpose")
    )
    plain_answer = _str(
        l1_src.get("layer_1_plain_answer")
        or l1_src.get("plain_answer")
        or obj.get("layer_1_plain_answer")
    )
    answer_changing_condition = _str(
        l1_src.get("answer_changing_condition")
        or obj.get("answer_changing_condition")
        or obj.get("boundary")
    )

    fam_raw = l2_src.get("familiar_situation") or obj.get("familiar_situation")
    if isinstance(fam_raw, dict):
        familiar_situation = _str(fam_raw.get("example") or fam_raw)
        not_preserved = _str(
            fam_raw.get("what_analogy_does_not_preserve")
            or l2_src.get("what_analogy_does_not_preserve")
            or obj.get("what_analogy_does_not_preserve")
        )
    else:
        familiar_situation = _str(fam_raw)
        not_preserved = _str(
            l2_src.get("what_analogy_does_not_preserve")
            or obj.get("what_analogy_does_not_preserve")
        )

    transfer_raw = l2_src.get("transfer") or obj.get("transfer")
    rubric_raw = l2_src.get("rubric") or obj.get("rubric")
    if isinstance(transfer_raw, dict) and not rubric_raw and isinstance(transfer_raw.get("rubric"), dict):
        rubric_raw = transfer_raw.get("rubric")
    transfer_prompt = _str(transfer_raw)
    rubric = {}
    if isinstance(rubric_raw, dict):
        for rk in ("strong", "partial", "misconception"):
            if rk in rubric_raw:
                rubric[rk] = _str(rubric_raw[rk])

    precise_terms = normalize_precise_terms(
        l3_src.get("precise_terms") or obj.get("precise_terms")
    )

    # Provenance / evidence
    prov = obj.get("provenance") if isinstance(obj.get("provenance"), dict) else {}
    ev = l3_src.get("evidence") if isinstance(l3_src.get("evidence"), dict) else (
        obj.get("evidence") if isinstance(obj.get("evidence"), dict) else {}
    )
    source_path = (
        _str(obj.get("source_path"))
        or _str(prov.get("source"))
        or _str(prov.get("source_path"))
        or _str(ev.get("source"))
        or _str(ev.get("source_path"))
    )
    source_sha256 = (
        _str(obj.get("source_sha256"))
        or _str(prov.get("sha256"))
        or _str(prov.get("source_sha256"))
        or _str(ev.get("source_sha256"))
        or _str(ev.get("sha256"))
    )
    inspection_scope = (
        _str(obj.get("inspection_scope"))
        or _str(prov.get("inspection_scope"))
        or _str(ev.get("inspection_scope"))
    )
    evidence_boundaries = _str(
        ev.get("evidence_boundaries")
        or l3_src.get("scope_limits")
        or ev.get("what_proof_does_not_establish")
    )

    # Optional 3-lens triangulation (Frontier Trends)
    three_lenses = None
    tl_raw = obj.get("three_lenses")
    if isinstance(tl_raw, dict):
        three_lenses = {
            "academia_signal": _str(tl_raw.get("academia_signal")),
            "industrial_lab_signal": _str(tl_raw.get("industrial_lab_signal")),
            "industry_signal": _str(tl_raw.get("industry_signal")),
            "gap_diagnosis": _str(tl_raw.get("gap_diagnosis")),
        }

    # Link to local trend HTML if it exists, otherwise GitHub repo link
    local_href = ""
    if repo_name == "frontier-signal-atlas" and category == "trend":
        candidate = atlas_root / "site" / "trends" / f"{slug}.html"
        if candidate.is_file():
            local_href = f"trends/{slug}.html"
    github_url = f"https://github.com/mehtama1234/{repo_name}"

    return {
        "uid": f"{repo_name}::{category}::{slug}",
        "id": pkt_id,
        "slug": slug,
        "repo": repo_name,
        "repo_title": repo_title,
        "discipline": classify_discipline(repo_name),
        "category": category,
        "maturity": _str(obj.get("maturity")),
        "title": title,
        "fundamental_limit": fundamental_limit,
        "review_status": review_status,
        "claims_allowed": claims_allowed,
        "source_path": source_path,
        "source_sha256": source_sha256,
        "inspection_scope": inspection_scope,
        "local_href": local_href,
        "github_url": github_url,
        "why_ladder": {
            "what_changed": _str(wl.get("what_changed")),
            "why_it_helps": _str(wl.get("why_it_helps")),
            "why_that_matters": _str(wl.get("why_that_matters")),
            "fundamental_limit": fundamental_limit,
            "simple_picture": _str(wl.get("simple_picture")),
            "disproof_test": _str(wl.get("disproof_test")),
        },
        "layer_1": {
            "question_and_purpose": question_and_purpose,
            "everyday_words": everyday_words,
            "plain_answer": plain_answer,
            "answer_changing_condition": answer_changing_condition,
        },
        "layer_2": {
            "familiar_situation": familiar_situation,
            "what_analogy_does_not_preserve": not_preserved,
            "transfer_prompt": transfer_prompt,
            "rubric": rubric,
        },
        "layer_3": {
            "precise_terms": precise_terms,
            "evidence_boundaries": evidence_boundaries,
        },
        "three_lenses": three_lenses,
    }


def scan_world_models_os(repo_dir: pathlib.Path) -> dict[str, Any] | None:
    if not repo_dir.is_dir():
        return None
    papers_count = 0
    ledger = repo_dir / "papers" / "findings-ledger.json"
    if ledger.is_file():
        try:
            data = json.loads(ledger.read_text(encoding="utf-8"))
            if isinstance(data, list):
                papers_count = len(data)
            elif isinstance(data, dict):
                papers_count = len(data.get("papers") or data.get("entries") or data.get("signals") or data)
        except Exception:
            pass
    labs_count = len(list((repo_dir / "labs").glob("lab*.py"))) if (repo_dir / "labs").is_dir() else 0
    return {
        "repo": "world-models-os",
        "title": read_repo_title(repo_dir),
        "tagline": read_repo_tagline(repo_dir),
        "discipline": "World Models & Vision",
        "is_platform": True,
        "packet_count": 0,
        "mml_count": 0,
        "why_ladder_count": 0,
        "trend_count": 0,
        "papers_pinned": papers_count,
        "labs_count": labs_count,
        "dominant_limit": "feedback_or_delay",
        "limit_counts": {},
        "claims_allowed_count": 0,
        "draft_count": 0,
        "github_url": "https://github.com/mehtama1234/world-models-os",
    }


def scan_fleet(workspace: pathlib.Path, atlas_root: pathlib.Path) -> dict[str, Any]:
    packets: list[dict[str, Any]] = []
    repos_meta: list[dict[str, Any]] = []
    seen_uids: set[str] = set()

    for repo_dir in sorted(workspace.iterdir()):
        if not repo_dir.is_dir() or repo_dir.name.startswith("."):
            continue
        repo_name = repo_dir.name

        if repo_name == "world-models-os":
            wm_card = scan_world_models_os(repo_dir)
            if wm_card:
                repos_meta.append(wm_card)
            continue

        repo_title = read_repo_title(repo_dir)
        repo_packets: list[dict[str, Any]] = []

        scan_specs = [
            (repo_dir / "mml", "mml"),
            (repo_dir / "analysis" / "why-ladder", "why_ladder"),
            (repo_dir / "analysis" / "trends", "trend"),
        ]
        for folder, cat in scan_specs:
            if not folder.is_dir():
                continue
            for jf in sorted(folder.glob("*.json")):
                try:
                    raw = json.loads(jf.read_text(encoding="utf-8"))
                except Exception:
                    continue
                pkt = normalize_packet(raw, repo_name, repo_title, cat, jf, atlas_root)
                if pkt and pkt["uid"] not in seen_uids:
                    seen_uids.add(pkt["uid"])
                    repo_packets.append(pkt)
                    packets.append(pkt)

        if not repo_packets:
            continue

        limit_counts = Counter(p["fundamental_limit"] for p in repo_packets)
        dominant_limit = limit_counts.most_common(1)[0][0]
        mml_c = sum(1 for p in repo_packets if p["category"] == "mml")
        wl_c = sum(1 for p in repo_packets if p["category"] == "why_ladder")
        tr_c = sum(1 for p in repo_packets if p["category"] == "trend")
        claims_ok = sum(1 for p in repo_packets if p["claims_allowed"])
        draft_c = sum(1 for p in repo_packets if not p["claims_allowed"])

        repos_meta.append(
            {
                "repo": repo_name,
                "title": repo_title,
                "tagline": read_repo_tagline(repo_dir),
                "discipline": classify_discipline(repo_name),
                "is_platform": False,
                "packet_count": len(repo_packets),
                "mml_count": mml_c,
                "why_ladder_count": wl_c,
                "trend_count": tr_c,
                "papers_pinned": 0,
                "labs_count": 0,
                "dominant_limit": dominant_limit,
                "limit_counts": dict(limit_counts),
                "claims_allowed_count": claims_ok,
                "draft_count": draft_c,
                "github_url": f"https://github.com/mehtama1234/{repo_name}",
            }
        )

    # Sort repos: platform & featured first? Better: Frontier Synthesis, WorldOS platform, then by packet_count desc
    def repo_sort_key(r: dict[str, Any]) -> tuple[int, int, str]:
        if r["repo"] == "frontier-signal-atlas":
            return (0, -r["packet_count"], r["repo"])
        if r["repo"] == "world-models-os":
            return (1, 0, r["repo"])
        if r["repo"] in ("nvidia-rl-for-real-concepts-research", "upenn-cis6280-world-models-concepts-research"):
            return (2, -r["packet_count"], r["repo"])
        return (3, -r["packet_count"], r["repo"])

    repos_meta.sort(key=repo_sort_key)

    limit_totals = Counter(p["fundamental_limit"] for p in packets)
    cat_totals = Counter(p["category"] for p in packets)
    review_totals = Counter(p["review_status"] for p in packets)
    claims_allowed_total = sum(1 for p in packets if p["claims_allowed"])
    draft_total = len(packets) - claims_allowed_total

    # Cross-discipline x limit matrix
    disciplines = sorted({p["discipline"] for p in packets})
    matrix: dict[str, dict[str, int]] = {}
    for d in disciplines:
        matrix[d] = {lim["id"]: 0 for lim in FUNDAMENTAL_LIMITS}
    for p in packets:
        matrix[p["discipline"]][p["fundamental_limit"]] += 1

    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "limits": FUNDAMENTAL_LIMITS,
        "summary": {
            "total_repos": len(repos_meta),
            "packet_repos": sum(1 for r in repos_meta if r["packet_count"] > 0),
            "total_packets": len(packets),
            "mml_packets": cat_totals.get("mml", 0),
            "why_ladder_packets": cat_totals.get("why_ladder", 0),
            "trend_packets": cat_totals.get("trend", 0),
            "limit_totals": {lim["id"]: limit_totals.get(lim["id"], 0) for lim in FUNDAMENTAL_LIMITS},
            "review_totals": dict(review_totals),
            "claims_allowed_total": claims_allowed_total,
            "draft_total": draft_total,
        },
        "disciplines": disciplines,
        "matrix": matrix,
        "repos": repos_meta,
        "packets": packets,
    }


def render_html(fleet: dict[str, Any]) -> str:
    import sys

    scripts_dir = str(pathlib.Path(__file__).resolve().parents[1] / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from plain_text_rewriter import rewrite_json_strings

    clean_fleet = rewrite_json_strings(fleet)
    # Escape </script> safely inside embedded JSON
    payload_json = json.dumps(clean_fleet, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    s = clean_fleet["summary"]
    generated_at = html.escape(clean_fleet["generated_at"])

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Signal Desk Fleet Studio · Six Fundamental Limits &amp; Cross-Course Atlas</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Source+Sans+3:wght@400;500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700;1,8..60,400&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --ink: #1d1815;
      --paper: #f7f4ee;
      --surface: #fbf7f0;
      --sand: #ece4d5;
      --rust: #c8522a;
      --rust-dark: #94391a;
      --green: #456657;
      --rule: #c9c0b1;
      --muted: #635c53;
      --espresso: #28201b;
      --peach-soft: #f5e6d3;
      --hold-wash: #f4e1d8;
      --shadow-float: 0 12px 32px -8px rgba(29, 24, 21, 0.24);
      --font-serif: "Source Serif 4", Georgia, "Times New Roman", serif;
      --font-sans: "Source Sans 3", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      --font-cond: "Barlow Condensed", "Arial Narrow", sans-serif;
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html {{ overflow-x: clip; scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 16px;
      line-height: 1.55;
      overflow-x: clip;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: var(--rust); text-decoration-thickness: 1px; text-underline-offset: 2px; }}
    a:hover {{ color: var(--rust-dark); }}
    button {{ font-family: inherit; cursor: pointer; }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.86em;
      background: var(--sand);
      padding: 0.1em 0.35em;
      border-radius: 3px;
    }}

    /* Topbar */
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 40;
      background: rgba(247, 244, 238, 0.96);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--rule);
    }}
    .topbar-inner {{
      max-width: 1360px;
      margin: 0 auto;
      padding: 12px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .brand-group {{
      display: flex;
      align-items: baseline;
      gap: 14px;
      flex-wrap: wrap;
    }}
    .back-link {{
      font-family: var(--font-cond);
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      font-size: 0.88rem;
      color: var(--muted);
      text-decoration: none;
    }}
    .back-link:hover {{ color: var(--rust); }}
    .brand {{
      font-family: var(--font-serif);
      font-weight: 700;
      font-size: 1.15rem;
      color: var(--ink);
      text-decoration: none;
      letter-spacing: -0.01em;
    }}
    .topbar-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .cmd-btn {{
      display: inline-flex;
      align-items: center;
      gap: 10px;
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
      padding: 6px 12px;
      color: var(--muted);
      font-size: 0.9rem;
      transition: border-color 0.15s, color 0.15s;
    }}
    .cmd-btn:hover {{ border-color: var(--ink); color: var(--ink); }}
    .kbd {{
      font-family: var(--font-cond);
      font-weight: 700;
      font-size: 0.78rem;
      letter-spacing: 0.04em;
      background: var(--sand);
      color: var(--ink);
      padding: 2px 6px;
      border-radius: 4px;
      border: 1px solid var(--rule);
    }}
    .action-btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
      padding: 6px 12px;
      color: var(--ink);
      font-size: 0.88rem;
      font-weight: 600;
    }}
    .action-btn:hover {{ background: var(--sand); border-color: var(--ink); }}
    .action-btn.primary {{
      background: var(--espresso);
      color: var(--paper);
      border-color: var(--espresso);
    }}
    .action-btn.primary:hover {{ background: var(--ink); }}
    .count-pill {{
      background: var(--rust);
      color: #fff;
      font-family: var(--font-cond);
      font-weight: 700;
      font-size: 0.78rem;
      padding: 1px 6px;
      border-radius: 999px;
      min-width: 20px;
      text-align: center;
    }}

    /* Layout container */
    .wrap {{
      max-width: 1360px;
      margin: 0 auto;
      padding: 0 20px;
    }}

    /* Hero */
    .hero {{
      border-bottom: 2px solid var(--ink);
      background: linear-gradient(180deg, var(--surface) 0%, var(--paper) 100%);
      padding: 36px 0 28px;
    }}
    .eyebrow {{
      font-family: var(--font-cond);
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      font-size: 0.85rem;
      color: var(--rust);
      margin: 0 0 8px;
    }}
    .hero h1 {{
      font-family: var(--font-serif);
      font-size: clamp(2rem, 3.6vw, 3.1rem);
      line-height: 1.1;
      letter-spacing: -0.02em;
      margin: 0 0 12px;
      max-width: 24ch;
    }}
    .hero .lede {{
      font-family: var(--font-serif);
      font-size: 1.12rem;
      color: var(--muted);
      max-width: 72ch;
      margin: 0 0 24px;
    }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 12px;
    }}
    .kpi {{
      background: var(--surface);
      border: 1px solid var(--rule);
      border-top: 3px solid var(--ink);
      padding: 12px 14px;
      border-radius: 4px;
    }}
    .kpi.rust {{ border-top-color: var(--rust); }}
    .kpi.green {{ border-top-color: var(--green); }}
    .kpi-num {{
      font-family: var(--font-cond);
      font-size: 2rem;
      font-weight: 700;
      line-height: 1;
      color: var(--ink);
      display: block;
    }}
    .kpi-label {{
      font-size: 0.84rem;
      color: var(--muted);
      margin-top: 4px;
      display: block;
    }}

    /* Provenance Gate Banner */
    .gate-banner {{
      margin: 20px 0 0;
      background: var(--hold-wash);
      border: 1px solid #d7b2a4;
      border-left: 4px solid var(--rust);
      padding: 12px 16px;
      border-radius: 4px;
      font-size: 0.92rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .gate-banner strong {{ color: var(--rust-dark); }}

    /* Section Headings */
    section.block {{
      padding: 36px 0 24px;
      border-bottom: 1px solid var(--rule);
    }}
    .section-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      gap: 16px;
      flex-wrap: wrap;
      margin-bottom: 18px;
    }}
    .section-head h2 {{
      font-family: var(--font-serif);
      font-size: 1.65rem;
      margin: 0;
      line-height: 1.2;
    }}
    .section-sub {{
      color: var(--muted);
      margin: 4px 0 0;
      font-size: 0.96rem;
      max-width: 72ch;
    }}

    /* Six Limits SVG Bar & Cards */
    .svg-bar-wrap {{
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
      padding: 14px 16px;
      margin-bottom: 16px;
    }}
    .svg-bar-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      margin-bottom: 10px;
      font-size: 0.85rem;
      color: var(--muted);
      flex-wrap: wrap;
    }}
    .svg-bar {{
      width: 100%;
      height: 34px;
      display: block;
      border-radius: 4px;
      overflow: hidden;
    }}
    .svg-seg {{
      cursor: pointer;
      transition: opacity 0.15s;
    }}
    .svg-seg:hover {{ opacity: 0.85; }}

    .limits-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 12px;
      margin-bottom: 20px;
    }}
    .limit-card {{
      text-align: left;
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
      padding: 14px;
      transition: border-color 0.15s, background 0.15s, transform 0.12s;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .limit-card:hover {{
      border-color: var(--ink);
      transform: translateY(-1px);
    }}
    .limit-card.active {{
      background: var(--peach-soft);
      border-color: var(--rust);
      box-shadow: inset 0 0 0 1px var(--rust);
    }}
    .limit-card-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }}
    .limit-dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      display: inline-block;
      flex-shrink: 0;
    }}
    .limit-name {{
      font-family: var(--font-cond);
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      font-size: 0.95rem;
      color: var(--ink);
      display: flex;
      align-items: center;
      gap: 7px;
    }}
    .limit-num {{
      font-family: var(--font-cond);
      font-weight: 700;
      font-size: 1.35rem;
      color: var(--ink);
    }}
    .limit-plain {{
      font-size: 0.84rem;
      color: var(--muted);
      line-height: 1.4;
      margin: 0;
    }}
    .limit-share {{
      font-family: var(--font-cond);
      font-size: 0.8rem;
      color: var(--muted);
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}

    /* Cross-Discipline Limit Matrix */
    .matrix-scroll {{
      overflow-x: auto;
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
    }}
    table.limit-matrix {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.88rem;
      min-width: 640px;
    }}
    table.limit-matrix th, table.limit-matrix td {{
      padding: 9px 12px;
      border-bottom: 1px solid var(--rule);
      text-align: left;
    }}
    table.limit-matrix th {{
      background: var(--sand);
      font-family: var(--font-cond);
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      font-size: 0.82rem;
      color: var(--ink);
    }}
    table.limit-matrix td.num {{
      text-align: center;
      font-family: var(--font-cond);
      font-weight: 700;
      font-size: 0.96rem;
    }}
    .heat-cell {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 34px;
      padding: 2px 8px;
      border-radius: 4px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--ink);
      font-family: var(--font-cond);
      font-weight: 700;
      font-size: 0.92rem;
    }}
    .heat-cell:hover {{ border-color: var(--ink); }}

    /* Filter Toolbar & Brief Cards */
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
      padding: 12px 14px;
      margin-bottom: 16px;
    }}
    .search-inline {{
      flex: 1 1 240px;
      min-width: 0;
      padding: 8px 12px;
      border: 1px solid var(--rule);
      border-radius: 5px;
      background: var(--paper);
      color: var(--ink);
      font-size: 0.94rem;
    }}
    .search-inline:focus {{ outline: 2px solid var(--ink); border-color: var(--ink); }}
    .select-ctl {{
      padding: 8px 10px;
      border: 1px solid var(--rule);
      border-radius: 5px;
      background: var(--paper);
      color: var(--ink);
      font-size: 0.88rem;
      max-width: 100%;
    }}
    .pill-row {{
      display: flex;
      gap: 6px;
      flex-wrap: wrap;
    }}
    .pill {{
      background: var(--paper);
      border: 1px solid var(--rule);
      color: var(--ink);
      padding: 5px 11px;
      border-radius: 999px;
      font-size: 0.84rem;
      font-weight: 600;
    }}
    .pill.active {{
      background: var(--espresso);
      color: var(--paper);
      border-color: var(--espresso);
    }}
    .results-meta {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 12px;
      font-size: 0.88rem;
      color: var(--muted);
    }}

    .cards-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(min(100%, 330px), 1fr));
      gap: 14px;
    }}
    .brief-card {{
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 9px;
      transition: border-color 0.15s, box-shadow 0.15s;
    }}
    .brief-card:hover {{
      border-color: var(--ink);
      box-shadow: 0 4px 14px -6px rgba(29, 24, 21, 0.16);
    }}
    .card-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 8px;
    }}
    .repo-eyebrow {{
      font-family: var(--font-cond);
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      font-size: 0.78rem;
      color: var(--muted);
      word-break: break-word;
    }}
    .brief-card h3 {{
      font-family: var(--font-serif);
      font-size: 1.08rem;
      line-height: 1.28;
      margin: 0;
      color: var(--ink);
    }}
    .brief-excerpt {{
      font-size: 0.9rem;
      color: var(--muted);
      margin: 0;
      display: -webkit-box;
      -webkit-line-clamp: 3;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }}
    .chips {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: auto;
      padding-top: 6px;
    }}
    .chip {{
      font-family: var(--font-cond);
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      font-size: 0.75rem;
      padding: 2px 7px;
      border-radius: 3px;
      border: 1px solid var(--rule);
      background: var(--paper);
      color: var(--ink);
    }}
    .chip.limit {{ color: #fff; border-color: transparent; }}
    .chip.draft {{ background: var(--hold-wash); color: var(--rust-dark); border-color: #d7b2a4; }}
    .chip.green {{ background: #e3ede8; color: var(--green); border-color: #b7cec2; }}
    .card-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--sand);
    }}
    .inspect-btn {{
      background: none;
      border: none;
      padding: 0;
      color: var(--rust);
      font-weight: 700;
      font-size: 0.88rem;
    }}
    .inspect-btn:hover {{ color: var(--rust-dark); text-decoration: underline; }}
    .pin-btn {{
      background: var(--paper);
      border: 1px solid var(--rule);
      border-radius: 4px;
      padding: 3px 8px;
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--ink);
    }}
    .pin-btn.pinned {{
      background: var(--green);
      color: #fff;
      border-color: var(--green);
    }}

    .load-more-wrap {{
      text-align: center;
      margin-top: 18px;
    }}

    /* Portfolio Grid */
    .portfolio-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(min(100%, 310px), 1fr));
      gap: 14px;
    }}
    .repo-card {{
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .repo-card.platform {{
      border: 2px solid var(--green);
      background: linear-gradient(180deg, #f3f7f5 0%, var(--surface) 100%);
    }}
    .repo-card h3 {{
      font-family: var(--font-serif);
      font-size: 1.05rem;
      margin: 0;
      line-height: 1.25;
    }}
    .repo-slug {{
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.76rem;
      color: var(--muted);
      word-break: break-all;
    }}
    .sparkbar {{
      width: 100%;
      height: 8px;
      border-radius: 4px;
      overflow: hidden;
      display: block;
      background: var(--sand);
    }}
    .repo-actions {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-top: auto;
      padding-top: 8px;
      border-top: 1px solid var(--sand);
      font-size: 0.84rem;
    }}

    /* Overlays: Drawer & Command Palette */
    .scrim {{
      position: fixed;
      inset: 0;
      background: rgba(29, 24, 21, 0.56);
      z-index: 80;
      display: none;
    }}
    .scrim.open {{ display: block; }}

    .drawer {{
      position: fixed;
      top: 0;
      right: 0;
      bottom: 0;
      width: min(760px, 100vw);
      background: var(--paper);
      border-left: 2px solid var(--ink);
      z-index: 90;
      transform: translateX(102%);
      transition: transform 0.2s ease;
      display: flex;
      flex-direction: column;
      box-shadow: var(--shadow-float);
    }}
    .drawer.open {{ transform: translateX(0); }}
    .drawer-head {{
      padding: 16px 20px;
      background: var(--surface);
      border-bottom: 1px solid var(--rule);
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
    }}
    .drawer-body {{
      padding: 20px;
      overflow-y: auto;
      flex: 1;
    }}
    .drawer h2 {{
      font-family: var(--font-serif);
      font-size: 1.45rem;
      margin: 4px 0 0;
      line-height: 1.22;
    }}
    .close-btn {{
      background: var(--sand);
      border: 1px solid var(--rule);
      border-radius: 5px;
      padding: 5px 10px;
      font-weight: 700;
      color: var(--ink);
      flex-shrink: 0;
    }}
    .drawer-section {{
      background: var(--surface);
      border: 1px solid var(--rule);
      border-radius: 6px;
      padding: 16px;
      margin-bottom: 16px;
    }}
    .drawer-section h3 {{
      font-family: var(--font-cond);
      font-size: 0.95rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--rust);
      margin: 0 0 12px;
      border-bottom: 1px solid var(--sand);
      padding-bottom: 6px;
    }}
    .rung {{
      display: grid;
      grid-template-columns: 28px 1fr;
      gap: 10px;
      margin-bottom: 11px;
    }}
    .rung:last-child {{ margin-bottom: 0; }}
    .rung-num {{
      width: 26px;
      height: 26px;
      border-radius: 50%;
      background: var(--espresso);
      color: var(--paper);
      font-family: var(--font-cond);
      font-weight: 700;
      font-size: 0.85rem;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      margin-top: 2px;
    }}
    .rung-label {{
      font-family: var(--font-cond);
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      font-size: 0.82rem;
      color: var(--muted);
    }}
    .rung p {{ margin: 2px 0 0; font-size: 0.95rem; }}
    .word-chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 12px; }}
    .word-chip {{
      background: var(--peach-soft);
      border: 1px solid #d9b896;
      color: var(--ink);
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 0.84rem;
      font-weight: 600;
    }}
    .term-row {{
      padding: 7px 0;
      border-bottom: 1px dashed var(--rule);
      font-size: 0.92rem;
    }}
    .term-row:last-child {{ border-bottom: none; }}
    .lens-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 10px;
    }}
    .lens-box {{
      background: var(--paper);
      border: 1px solid var(--rule);
      border-radius: 5px;
      padding: 10px 12px;
      font-size: 0.88rem;
    }}
    .lens-box strong {{
      display: block;
      font-family: var(--font-cond);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      font-size: 0.8rem;
      color: var(--green);
      margin-bottom: 4px;
    }}

    /* Command Palette (Cmd+K) */
    .cmd-modal {{
      position: fixed;
      top: 8vh;
      left: 50%;
      transform: translateX(-50%);
      width: min(740px, calc(100vw - 24px));
      max-height: 82vh;
      background: var(--paper);
      border: 2px solid var(--ink);
      border-radius: 8px;
      z-index: 100;
      display: none;
      flex-direction: column;
      box-shadow: var(--shadow-float);
      overflow: hidden;
    }}
    .cmd-modal.open {{ display: flex; }}
    .cmd-input-wrap {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 14px 16px;
      background: var(--surface);
      border-bottom: 1px solid var(--rule);
    }}
    .cmd-input {{
      flex: 1;
      border: none;
      background: transparent;
      font-size: 1.05rem;
      font-family: var(--font-sans);
      color: var(--ink);
      outline: none;
    }}
    .cmd-meta {{
      padding: 7px 16px;
      background: var(--sand);
      font-size: 0.8rem;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      border-bottom: 1px solid var(--rule);
    }}
    .cmd-results {{
      overflow-y: auto;
      padding: 8px;
    }}
    .cmd-item {{
      width: 100%;
      text-align: left;
      background: transparent;
      border: 1px solid transparent;
      border-radius: 5px;
      padding: 10px 12px;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
    }}
    .cmd-item:hover, .cmd-item.selected {{
      background: var(--peach-soft);
      border-color: var(--rust);
    }}
    .cmd-item-title {{
      font-family: var(--font-serif);
      font-weight: 600;
      font-size: 0.98rem;
      color: var(--ink);
      display: block;
    }}
    .cmd-item-sub {{
      font-size: 0.8rem;
      color: var(--muted);
      display: block;
      margin-top: 2px;
    }}

    /* Footer */
    footer.site-footer {{
      padding: 28px 0 44px;
      color: var(--muted);
      font-size: 0.86rem;
      display: flex;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}

    @media (max-width: 640px) {{
      .topbar-inner {{ padding: 10px 14px; }}
      .wrap {{ padding: 0 14px; }}
      .hero {{ padding: 24px 0 20px; }}
      .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}

    @media print {{
      .topbar, .toolbar, .cmd-modal, .scrim, .load-more-wrap, .pin-btn, .action-btn {{ display: none !important; }}
      body {{ background: #fff; color: #000; font-size: 11pt; }}
      .brief-card, .repo-card, .limit-card, .kpi {{ break-inside: avoid; border-color: #999; background: #fff; }}
      .drawer.open {{ position: static; width: 100%; transform: none; border: none; box-shadow: none; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand-group">
        <a class="back-link" href="index.html">← Frontier Signal Desk v2</a>
        <a class="brand" href="fleet-studio.html">Signal Desk Fleet Studio</a>
      </div>
      <div class="topbar-actions">
        <button class="cmd-btn" id="openCmdBtn" type="button" aria-label="Search fleet briefs">
          <span>Search {s["total_packets"]} briefs, words, terms…</span>
          <span class="kbd">⌘K</span>
        </button>
        <button class="action-btn" id="openQueueBtn" type="button">
          <span>Study Queue</span>
          <span class="count-pill" id="queueCountPill">0</span>
        </button>
        <button class="action-btn" id="printBtn" type="button">Print</button>
      </div>
    </div>
  </header>

  <section class="hero">
    <div class="wrap">
      <p class="eyebrow">Cross-Course First-Principles Atlas · Compiled {generated_at}</p>
      <h1>Six Fundamental Limits &amp; Cross-Course Fleet Studio</h1>
      <p class="lede">Every verified 5-Rung Why-Ladder brief, 3-Layer MML packet, and 3-Lens Frontier Trend across the connected course fleet—unified under the six physical, informational, and incentive limits that govern robotics, world models, RL, control, distributed systems, and physics.</p>
      <div class="kpi-grid">
        <div class="kpi">
          <span class="kpi-num">3 Lenses</span>
          <span class="kpi-label">Academia · Research Labs · Industry</span>
        </div>
        <div class="kpi rust">
          <span class="kpi-num">Laptop</span>
          <span class="kpi-label">Interactive Experiments &amp; Disproof Tests</span>
        </div>
        <div class="kpi green">
          <span class="kpi-num">6</span>
          <span class="kpi-label">Fundamental Limits Mapped</span>
        </div>
        <div class="kpi">
          <span class="kpi-num">Draft Gate</span>
          <span class="kpi-label">DRAFT_ONLY · claims_allowed: false</span>
        </div>
      </div>
      <div class="gate-banner">
        <div><strong>Evidence &amp; Meaning-Review Gate:</strong> Draft briefs carry <code>review_status: draft_awaiting_meaning_review</code> and <code>claims_allowed: false</code> until human Meaning Review completes.</div>
        <a href="workbench.html">Open Meaning-Review Workbench →</a>
      </div>
    </div>
  </section>

  <main class="wrap">
    <!-- Section 1: Six Fundamental Limits & Cross-Course Matrix -->
    <section class="block" id="six-limits">
      <div class="section-head">
        <div>
          <p class="eyebrow">01 · SixLimits + LimitMap</p>
          <h2>Interactive Six Fundamental Limits Cross-Course Matrix</h2>
          <p class="section-sub">Click any fundamental limit card, SVG bar segment, or discipline-by-limit cell to filter the entire fleet and see how the same bottleneck recurs across courses.</p>
        </div>
        <button class="action-btn" id="resetFiltersBtn" type="button">Reset All Filters</button>
      </div>

      <div class="svg-bar-wrap">
        <div class="svg-bar-head">
          <span><strong>Fleet Distribution by Fundamental Limit</strong> (click a segment to filter)</span>
          <span id="activeFilterLabel">Showing all {s["total_packets"]} briefs</span>
        </div>
        <svg class="svg-bar" id="limitSvgBar" viewBox="0 0 1000 34" preserveAspectRatio="none" role="img" aria-label="Proportional distribution of briefs across the six fundamental limits"></svg>
      </div>

      <div class="limits-grid" id="limitsGrid"></div>

      <div class="matrix-scroll">
        <table class="limit-matrix" id="limitMatrixTable"></table>
      </div>
    </section>

    <!-- Section 2: Cross-Course Brief Explorer -->
    <section class="block" id="explorer">
      <div class="section-head">
        <div>
          <p class="eyebrow">02 · Cross-Course Brief Explorer</p>
          <h2>Inspect 5-Rung Why-Ladders &amp; 3-Layer MML Briefs</h2>
          <p class="section-sub">Filter by limit, discipline, repo, or category—or press <code>⌘K</code> / <code>Ctrl+K</code> for sub-20 ms fleet-wide search across titles, everyday words, and formal terms.</p>
        </div>
      </div>

      <div class="toolbar">
        <input class="search-inline" id="inlineSearch" type="search" placeholder="Instant filter by title, everyday word, formal term, or repo…" aria-label="Filter briefs" />
        <select class="select-ctl" id="disciplineSelect" aria-label="Filter by discipline">
          <option value="all">All disciplines</option>
        </select>
        <select class="select-ctl" id="repoSelect" aria-label="Filter by repository">
          <option value="all">All repositories</option>
        </select>
        <div class="pill-row" id="categoryPills">
          <button class="pill active" data-cat="all" type="button">All</button>
          <button class="pill" data-cat="course" type="button">Course Briefs</button>
          <button class="pill" data-cat="trend" type="button">Frontier Trends</button>
        </div>
      </div>

      <div class="results-meta">
        <span id="resultsCountText"></span>
        <span id="searchTimingText"></span>
      </div>

      <div class="cards-grid" id="briefsGrid"></div>
      <div class="load-more-wrap">
        <button class="action-btn primary" id="loadMoreBtn" type="button" style="display:none;">Show More Briefs</button>
      </div>
    </section>

    <!-- Section 3: Course & Project Portfolio Grid -->
    <section class="block" id="portfolio">
      <div class="section-head">
        <div>
          <p class="eyebrow">03 · Connected Fleet Portfolio</p>
          <h2>Course Repositories &amp; Live Platforms</h2>
          <p class="section-sub">Every connected repository with real scanned packet counts, dominant fundamental limit, 6-limit distribution sparkbar, and provenance status.</p>
        </div>
      </div>
      <div class="portfolio-grid" id="portfolioGrid"></div>
    </section>

    <footer class="site-footer">
      <div><strong>Signal Desk Fleet Studio</strong> · Generated by <code>engine/build_fleet_studio.py</code> · {generated_at}</div>
      <div><a href="index.html">Frontier Signal Desk v2</a> · <a href="workbench.html">Meaning-Review Workbench</a> · <a href="https://github.com/mehtama1234/world-models-os" target="_blank" rel="noopener">WorldOS Platform</a></div>
    </footer>
  </main>

  <!-- Scrim -->
  <div class="scrim" id="scrim"></div>

  <!-- Inspector Drawer (5-Rung Why-Ladder + 3-Layer MML) -->
  <aside class="drawer" id="inspectorDrawer" aria-label="Brief Inspector">
    <div class="drawer-head">
      <div id="drawerHeadContent"></div>
      <button class="close-btn" id="closeInspectorBtn" type="button">Close ✕</button>
    </div>
    <div class="drawer-body" id="drawerBody"></div>
  </aside>

  <!-- Study Queue Drawer -->
  <aside class="drawer" id="queueDrawer" aria-label="Personal Study Queue">
    <div class="drawer-head">
      <div>
        <p class="eyebrow" style="margin:0;">Personal Study Queue · localStorage</p>
        <h2>Pinned Cross-Course Briefs</h2>
      </div>
      <button class="close-btn" id="closeQueueBtn" type="button">Close ✕</button>
    </div>
    <div class="drawer-body" id="queueBody"></div>
  </aside>

  <!-- Cmd+K Instant Search Modal -->
  <div class="cmd-modal" id="cmdModal" role="dialog" aria-modal="true" aria-label="Fleet-wide instant search">
    <div class="cmd-input-wrap">
      <input class="cmd-input" id="cmdInput" type="text" placeholder="Search all {s["total_packets"]} briefs, everyday words, formal terms, repos…" autocomplete="off" />
      <span class="kbd">ESC</span>
    </div>
    <div class="cmd-meta">
      <span id="cmdStatus">Type to search across the entire fleet</span>
      <span>↑↓ navigate · ↵ inspect</span>
    </div>
    <div class="cmd-results" id="cmdResults"></div>
  </div>

  <script id="fleet-data" type="application/json">{payload_json}</script>
  <script>
    (function () {{
      const FLEET = JSON.parse(document.getElementById("fleet-data").textContent);
      const LIMITS = FLEET.limits;
      const LIMIT_MAP = Object.fromEntries(LIMITS.map((l) => [l.id, l]));
      const PACKETS = FLEET.packets;
      const REPOS = FLEET.repos;
      const PACKET_BY_UID = Object.fromEntries(PACKETS.map((p) => [p.uid, p]));

      // Pre-build lowercase search haystack for <20ms search
      const SEARCH_INDEX = PACKETS.map((p) => {{
        const words = (p.layer_1.everyday_words || []).join(" ");
        const terms = (p.layer_3.precise_terms || []).map((t) => t.term + " " + t.anchor).join(" ");
        const hay = [
          p.title,
          p.repo,
          p.repo_title,
          p.discipline,
          p.fundamental_limit,
          LIMIT_MAP[p.fundamental_limit]?.label || "",
          words,
          terms,
          p.layer_1.question_and_purpose,
          p.layer_1.plain_answer,
          p.why_ladder.what_changed,
          p.why_ladder.simple_picture
        ].join(" ").toLowerCase();
        return {{ p, hay }};
      }});

      // LocalStorage Study Queue & Mastery
      const STORAGE_KEY = "signalDeskFleetQueue_v1";
      let studyState = {{ pinned: [], reviewed: [] }};
      try {{
        const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
        if (saved && Array.isArray(saved.pinned) && Array.isArray(saved.reviewed)) {{
          studyState = saved;
        }}
      }} catch (_) {{}}

      function saveStudy() {{
        try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(studyState)); }} catch (_) {{}}
        document.getElementById("queueCountPill").textContent = String(studyState.pinned.length);
      }}

      function isPinned(uid) {{ return studyState.pinned.includes(uid); }}
      function isReviewed(uid) {{ return studyState.reviewed.includes(uid); }}

      function togglePin(uid) {{
        if (isPinned(uid)) {{
          studyState.pinned = studyState.pinned.filter((x) => x !== uid);
        }} else {{
          studyState.pinned = [uid, ...studyState.pinned];
        }}
        saveStudy();
        renderBriefs();
        if (activeInspectUid === uid) openInspector(uid);
        if (queueDrawer.classList.contains("open")) renderQueueDrawer();
      }}

      function toggleReviewed(uid) {{
        if (isReviewed(uid)) {{
          studyState.reviewed = studyState.reviewed.filter((x) => x !== uid);
        }} else {{
          studyState.reviewed = [uid, ...studyState.reviewed];
        }}
        saveStudy();
        renderBriefs();
        if (activeInspectUid === uid) openInspector(uid);
        if (queueDrawer.classList.contains("open")) renderQueueDrawer();
      }}

      // Filter state
      const state = {{
        limit: "all",
        discipline: "all",
        repo: "all",
        category: "all",
        query: "",
        visibleCount: 36,
      }};
      let activeInspectUid = null;

      function esc(str) {{
        return String(str || "")
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;");
      }}

      // Populate dropdowns
      const discSel = document.getElementById("disciplineSelect");
      FLEET.disciplines.forEach((d) => {{
        const opt = document.createElement("option");
        opt.value = d;
        opt.textContent = d;
        discSel.appendChild(opt);
      }});
      const repoSel = document.getElementById("repoSelect");
      REPOS.filter((r) => r.packet_count > 0).forEach((r) => {{
        const opt = document.createElement("option");
        opt.value = r.repo;
        opt.textContent = `${{r.repo}} (${{r.packet_count}})`;
        repoSel.appendChild(opt);
      }});

      // Render SVG Distribution Bar
      function renderSvgBar() {{
        const svg = document.getElementById("limitSvgBar");
        const total = FLEET.summary.total_packets || 1;
        let x = 0;
        const parts = [];
        LIMITS.forEach((lim) => {{
          const count = FLEET.summary.limit_totals[lim.id] || 0;
          const w = (count / total) * 1000;
          const opacity = state.limit === "all" || state.limit === lim.id ? "1" : "0.28";
          parts.push(
            `<rect class="svg-seg" data-limit="${{lim.id}}" x="${{x.toFixed(2)}}" y="0" width="${{w.toFixed(2)}}" height="34" fill="${{lim.color}}" opacity="${{opacity}}"><title>${{lim.label}}: ${{count}} briefs (${{((count / total) * 100).toFixed(1)}}%)</title></rect>`
          );
          if (w > 65) {{
            parts.push(
              `<text x="${{(x + w / 2).toFixed(2)}}" y="21" text-anchor="middle" fill="#fbf7f0" font-family="Barlow Condensed, sans-serif" font-size="13" font-weight="700" pointer-events="none">${{lim.short.toUpperCase()}} · ${{count}}</text>`
            );
          }}
          x += w;
        }});
        svg.innerHTML = parts.join("");
        svg.querySelectorAll(".svg-seg").forEach((el) => {{
          el.addEventListener("click", () => {{
            const id = el.getAttribute("data-limit");
            state.limit = state.limit === id ? "all" : id;
            state.visibleCount = 36;
            syncAll();
          }});
        }});
      }}

      // Render Six Limits Cards
      function renderLimitsGrid() {{
        const grid = document.getElementById("limitsGrid");
        const total = FLEET.summary.total_packets || 1;
        grid.innerHTML = LIMITS.map((lim) => {{
          const count = FLEET.summary.limit_totals[lim.id] || 0;
          const pct = ((count / total) * 100).toFixed(1);
          const active = state.limit === lim.id ? " active" : "";
          return `<button type="button" class="limit-card${{active}}" data-limit="${{lim.id}}">
            <div class="limit-card-top">
              <span class="limit-name"><span class="limit-dot" style="background:${{lim.color}}"></span>${{esc(lim.label)}}</span>
              <span class="limit-num">${{count}}</span>
            </div>
            <p class="limit-plain">${{esc(lim.plain)}}</p>
            <span class="limit-share">${{pct}}% of fleet</span>
          </button>`;
        }}).join("");
        grid.querySelectorAll(".limit-card").forEach((btn) => {{
          btn.addEventListener("click", () => {{
            const id = btn.getAttribute("data-limit");
            state.limit = state.limit === id ? "all" : id;
            state.visibleCount = 36;
            syncAll();
          }});
        }});
      }}

      // Render Cross-Discipline x Fundamental Limit Matrix
      function renderMatrix() {{
        const table = document.getElementById("limitMatrixTable");
        let maxCell = 1;
        FLEET.disciplines.forEach((d) => {{
          LIMITS.forEach((l) => {{
            const v = FLEET.matrix[d]?.[l.id] || 0;
            if (v > maxCell) maxCell = v;
          }});
        }});
        const head = `<thead><tr><th>Discipline</th>${{LIMITS.map((l) => `<th style="text-align:center;">${{esc(l.short)}}</th>`).join("")}}<th style="text-align:center;">Total</th></tr></thead>`;
        const rows = FLEET.disciplines.map((d) => {{
          let rowTotal = 0;
          const cells = LIMITS.map((l) => {{
            const v = FLEET.matrix[d]?.[l.id] || 0;
            rowTotal += v;
            const alpha = v === 0 ? 0 : (0.14 + 0.58 * (v / maxCell)).toFixed(2);
            const bg = v === 0 ? "transparent" : `rgba(200, 82, 42, ${{alpha}})`;
            const fg = v / maxCell > 0.65 ? "#fbf7f0" : "#1d1815";
            return `<td class="num"><button type="button" class="heat-cell" data-disc="${{esc(d)}}" data-lim="${{l.id}}" style="background:${{bg}};color:${{fg}};" title="Filter to ${{esc(d)}} × ${{esc(l.label)}}">${{v}}</button></td>`;
          }}).join("");
          return `<tr><td><strong>${{esc(d)}}</strong></td>${{cells}}<td class="num">${{rowTotal}}</td></tr>`;
        }}).join("");
        table.innerHTML = head + `<tbody>${{rows}}</tbody>`;
        table.querySelectorAll(".heat-cell").forEach((btn) => {{
          btn.addEventListener("click", () => {{
            state.discipline = btn.getAttribute("data-disc");
            state.limit = btn.getAttribute("data-lim");
            state.repo = "all";
            state.visibleCount = 36;
            syncAll();
            document.getElementById("explorer").scrollIntoView({{ behavior: "smooth" }});
          }});
        }});
      }}

      function getFilteredPackets() {{
        const t0 = performance.now();
        const q = state.query.trim().toLowerCase();
        const tokens = q ? q.split(/\\s+/).filter(Boolean) : [];
        const matched = [];
        for (let i = 0; i < SEARCH_INDEX.length; i++) {{
          const {{ p, hay }} = SEARCH_INDEX[i];
          if (state.limit !== "all" && p.fundamental_limit !== state.limit) continue;
          if (state.discipline !== "all" && p.discipline !== state.discipline) continue;
          if (state.repo !== "all" && p.repo !== state.repo) continue;
          if (state.category === "trend" && p.category !== "trend") continue;
          if (state.category === "course" && p.category === "trend") continue;
          if (tokens.length) {{
            let ok = true;
            for (let j = 0; j < tokens.length; j++) {{
              if (!hay.includes(tokens[j])) {{ ok = false; break; }}
            }}
            if (!ok) continue;
          }}
          matched.push(p);
        }}
        const ms = (performance.now() - t0).toFixed(2);
        return {{ matched, ms }};
      }}

      function renderBriefs() {{
        const {{ matched, ms }} = getFilteredPackets();
        const grid = document.getElementById("briefsGrid");
        const slice = matched.slice(0, state.visibleCount);

        const parts = [];
        if (state.limit !== "all") parts.push(LIMIT_MAP[state.limit]?.label);
        if (state.discipline !== "all") parts.push(state.discipline);
        if (state.repo !== "all") parts.push(state.repo);
        if (state.category !== "all") parts.push(state.category === "trend" ? "Frontier Trends" : "Course Briefs");
        document.getElementById("activeFilterLabel").textContent = parts.length
          ? `Filtered (${{parts.join(" · ")}}): ${{matched.length}} briefs`
          : `Showing all ${{matched.length}} briefs`;

        document.getElementById("resultsCountText").textContent =
          `Showing ${{slice.length}} of ${{matched.length}} matching briefs`;
        document.getElementById("searchTimingText").textContent =
          `Indexed query: ${{ms}} ms`;

        if (!slice.length) {{
          grid.innerHTML = `<div class="drawer-section" style="grid-column:1/-1;"><p style="margin:0;">No briefs match the current filters. Try resetting filters or broadening your search.</p></div>`;
        }} else {{
          grid.innerHTML = slice.map((p) => {{
            const lim = LIMIT_MAP[p.fundamental_limit];
            const pinned = isPinned(p.uid);
            const rev = isReviewed(p.uid);
            const excerpt = p.layer_1.question_and_purpose || p.layer_1.plain_answer || p.why_ladder.what_changed;
            const catLabel = p.category === "trend" ? "3-Lens Trend" : (p.category === "mml" ? "MML Brief" : "Why-Ladder");
            return `<article class="brief-card">
              <div class="card-top">
                <span class="repo-eyebrow">${{esc(p.repo)}}</span>
                <span class="chip">${{catLabel}}</span>
              </div>
              <h3>${{esc(p.title)}}</h3>
              <p class="brief-excerpt">${{esc(excerpt)}}</p>
              <div class="chips">
                <span class="chip limit" style="background:${{lim.color}}">${{esc(lim.short)}}</span>
                <span class="chip draft">${{p.claims_allowed ? "ACCEPTED" : "DRAFT_ONLY"}}</span>
                ${{rev ? '<span class="chip green">Reviewed ✓</span>' : ""}}
              </div>
              <div class="card-footer">
                <button type="button" class="inspect-btn" data-inspect="${{esc(p.uid)}}">Inspect 5-Rung &amp; MML →</button>
                <button type="button" class="pin-btn${{pinned ? " pinned" : ""}}" data-pin="${{esc(p.uid)}}">${{pinned ? "Pinned ✓" : "+ Pin"}}</button>
              </div>
            </article>`;
          }}).join("");

          grid.querySelectorAll("[data-inspect]").forEach((btn) => {{
            btn.addEventListener("click", () => openInspector(btn.getAttribute("data-inspect")));
          }});
          grid.querySelectorAll("[data-pin]").forEach((btn) => {{
            btn.addEventListener("click", () => togglePin(btn.getAttribute("data-pin")));
          }});
        }}

        const loadMoreBtn = document.getElementById("loadMoreBtn");
        if (matched.length > state.visibleCount) {{
          loadMoreBtn.style.display = "inline-flex";
          loadMoreBtn.textContent = `Show More Briefs (${{matched.length - state.visibleCount}} remaining)`;
        }} else {{
          loadMoreBtn.style.display = "none";
        }}
      }}

      // Render Portfolio Grid
      function renderPortfolio() {{
        const grid = document.getElementById("portfolioGrid");
        grid.innerHTML = REPOS.map((r) => {{
          const domLim = LIMIT_MAP[r.dominant_limit] || LIMITS[0];
          let sparkSvg = "";
          if (r.packet_count > 0) {{
            let x = 0;
            const segs = LIMITS.map((l) => {{
              const c = r.limit_counts[l.id] || 0;
              if (!c) return "";
              const w = (c / r.packet_count) * 100;
              const seg = `<rect x="${{x.toFixed(2)}}" y="0" width="${{w.toFixed(2)}}" height="8" fill="${{l.color}}"></rect>`;
              x += w;
              return seg;
            }}).join("");
            sparkSvg = `<svg class="sparkbar" viewBox="0 0 100 8" preserveAspectRatio="none">${{segs}}</svg>`;
          }}
          if (r.is_platform) {{
            return `<article class="repo-card platform">
              <div class="card-top">
                <span class="repo-eyebrow">${{esc(r.discipline)}}</span>
                <span class="chip green">LIVE PLATFORM</span>
              </div>
              <h3>${{esc(r.title)}}</h3>
              <p class="brief-excerpt">${{esc(r.tagline || "Full-stack World Models evaluation & replication cockpit.")}}</p>
              <div class="chips">
                <span class="chip">Primary Papers</span>
                <span class="chip">Interactive Experiments</span>
                <span class="chip limit" style="background:${{domLim.color}}">Focus: ${{esc(domLim.short)}}</span>
              </div>
              <div class="repo-actions">
                <a href="${{esc(r.github_url)}}" target="_blank" rel="noopener"><strong>Open WorldOS Repo →</strong></a>
                <a href="world-models.html">World Models Radar →</a>
              </div>
            </article>`;
          }}
          const badge = r.claims_allowed_count > 0
            ? `<span class="chip green">Meaning Review Active</span>`
            : `<span class="chip draft">DRAFT_ONLY · claims_allowed: false</span>`;
          return `<article class="repo-card">
            <div class="card-top">
              <span class="repo-eyebrow">${{esc(r.discipline)}}</span>
              <span class="chip">Plain-Language Briefs</span>
            </div>
            <h3>${{esc(r.title)}}</h3>
            ${{sparkSvg}}
            <div class="chips">
              <span class="chip limit" style="background:${{domLim.color}}">Dominant: ${{esc(domLim.short)}}</span>
              ${{badge}}
            </div>
            <div class="repo-actions">
              <button type="button" class="inspect-btn" data-filter-repo="${{esc(r.repo)}}">Filter by Course →</button>
              <a href="${{esc(r.github_url)}}" target="_blank" rel="noopener">GitHub ↗</a>
            </div>
          </article>`;
        }}).join("");

        grid.querySelectorAll("[data-filter-repo]").forEach((btn) => {{
          btn.addEventListener("click", () => {{
            state.repo = btn.getAttribute("data-filter-repo");
            state.discipline = "all";
            state.limit = "all";
            state.category = "all";
            state.visibleCount = 36;
            syncAll();
            document.getElementById("explorer").scrollIntoView({{ behavior: "smooth" }});
          }});
        }});
      }}

      // Inspector Drawer
      const scrim = document.getElementById("scrim");
      const inspectorDrawer = document.getElementById("inspectorDrawer");
      const queueDrawer = document.getElementById("queueDrawer");
      const cmdModal = document.getElementById("cmdModal");

      function closeAllOverlays() {{
        scrim.classList.remove("open");
        inspectorDrawer.classList.remove("open");
        queueDrawer.classList.remove("open");
        cmdModal.classList.remove("open");
        activeInspectUid = null;
      }}

      function openInspector(uid) {{
        const p = PACKET_BY_UID[uid];
        if (!p) return;
        closeAllOverlays();
        activeInspectUid = uid;
        const lim = LIMIT_MAP[p.fundamental_limit];
        const pinned = isPinned(uid);
        const rev = isReviewed(uid);

        document.getElementById("drawerHeadContent").innerHTML = `
          <p class="eyebrow" style="margin:0;">${{esc(p.repo)}} · ${{esc(p.discipline)}}</p>
          <h2>${{esc(p.title)}}</h2>
          <div class="chips" style="margin-top:8px;">
            <span class="chip limit" style="background:${{lim.color}}">${{esc(lim.label)}}</span>
            <span class="chip draft">${{esc(p.review_status)}} · claims_allowed: ${{p.claims_allowed}}</span>
            ${{p.maturity ? `<span class="chip">${{esc(p.maturity)}}</span>` : ""}}
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;">
            <button type="button" class="pin-btn${{pinned ? " pinned" : ""}}" id="drawerPinBtn">${{pinned ? "Pinned in Queue ✓" : "+ Pin to Study Queue"}}</button>
            <button type="button" class="pin-btn${{rev ? " pinned" : ""}}" id="drawerRevBtn">${{rev ? "Marked Reviewed ✓" : "Mark Reviewed"}}</button>
            ${{p.local_href ? `<a class="pin-btn" href="${{esc(p.local_href)}}" style="text-decoration:none;">Full Trend Page →</a>` : ""}}
            <a class="pin-btn" href="${{esc(p.github_url)}}" target="_blank" rel="noopener" style="text-decoration:none;">GitHub Repo ↗</a>
          </div>
        `;

        let threeLensHtml = "";
        if (p.three_lenses) {{
          threeLensHtml = `<div class="drawer-section">
            <h3>3-Lens Triangulation (Academia · Industrial Lab · Industry)</h3>
            <div class="lens-grid">
              <div class="lens-box"><strong>Academia Signal</strong>${{esc(p.three_lenses.academia_signal)}}</div>
              <div class="lens-box"><strong>Industrial Lab Signal</strong>${{esc(p.three_lenses.industrial_lab_signal)}}</div>
              <div class="lens-box"><strong>Industry Signal</strong>${{esc(p.three_lenses.industry_signal)}}</div>
              <div class="lens-box" style="border-color:var(--rust);"><strong style="color:var(--rust);">Gap Diagnosis</strong>${{esc(p.three_lenses.gap_diagnosis)}}</div>
            </div>
          </div>`;
        }}

        const wl = p.why_ladder;
        const whyHtml = `<div class="drawer-section">
          <h3>5-Rung Why-Ladder</h3>
          <div class="rung"><span class="rung-num">1</span><div><div class="rung-label">What Changed</div><p>${{esc(wl.what_changed)}}</p></div></div>
          <div class="rung"><span class="rung-num">2</span><div><div class="rung-label">Why It Helps (Causal Mechanism)</div><p>${{esc(wl.why_it_helps)}}</p></div></div>
          <div class="rung"><span class="rung-num">3</span><div><div class="rung-label">Why That Matters · Fundamental Limit: ${{esc(lim.label)}}</div><p>${{esc(wl.why_that_matters)}}</p></div></div>
          <div class="rung"><span class="rung-num">4</span><div><div class="rung-label">Simple Picture</div><p>${{esc(wl.simple_picture)}}</p></div></div>
          <div class="rung"><span class="rung-num">5</span><div><div class="rung-label">Disproof Test</div><p>${{esc(wl.disproof_test)}}</p></div></div>
        </div>`;

        const l1 = p.layer_1;
        const l2 = p.layer_2;
        const l3 = p.layer_3;
        const wordsHtml = (l1.everyday_words || []).map((w) => `<span class="word-chip">${{esc(w)}}</span>`).join("");
        const termsHtml = (l3.precise_terms || []).map((t) => `<div class="term-row"><strong>${{esc(t.term)}}</strong>${{t.anchor ? ` — ${{esc(t.anchor)}}` : ""}}</div>`).join("");
        const rubricHtml = l2.rubric && Object.keys(l2.rubric).length
          ? `<div style="margin-top:8px;font-size:0.88rem;">
              ${{l2.rubric.strong ? `<p><strong>Strong:</strong> ${{esc(l2.rubric.strong)}}</p>` : ""}}
              ${{l2.rubric.partial ? `<p><strong>Partial:</strong> ${{esc(l2.rubric.partial)}}</p>` : ""}}
              ${{l2.rubric.misconception ? `<p><strong>Misconception:</strong> ${{esc(l2.rubric.misconception)}}</p>` : ""}}
            </div>`
          : "";

        const mmlHtml = `
          <div class="drawer-section">
            <h3>MML Layer 1 · Plain Language First</h3>
            ${{l1.question_and_purpose ? `<p><strong>Question &amp; Purpose:</strong> ${{esc(l1.question_and_purpose)}}</p>` : ""}}
            ${{wordsHtml ? `<div class="word-chips">${{wordsHtml}}</div>` : ""}}
            ${{l1.plain_answer ? `<p><strong>Plain Answer:</strong> ${{esc(l1.plain_answer)}}</p>` : ""}}
            ${{l1.answer_changing_condition ? `<p><strong>Answer-Changing Condition:</strong> ${{esc(l1.answer_changing_condition)}}</p>` : ""}}
          </div>
          <div class="drawer-section">
            <h3>MML Layer 2 · Analogy, Limits &amp; Transfer</h3>
            ${{l2.familiar_situation ? `<p><strong>Familiar Situation:</strong> ${{esc(l2.familiar_situation)}}</p>` : ""}}
            ${{l2.what_analogy_does_not_preserve ? `<p><strong>What Analogy Does Not Preserve:</strong> ${{esc(l2.what_analogy_does_not_preserve)}}</p>` : ""}}
            ${{l2.transfer_prompt ? `<p><strong>Transfer Puzzle:</strong> ${{esc(l2.transfer_prompt)}}</p>` : ""}}
            ${{rubricHtml}}
          </div>
          <div class="drawer-section">
            <h3>MML Layer 3 · Precise Terms &amp; Evidence Provenance</h3>
            ${{termsHtml || "<p class='section-sub'>No formal terms listed.</p>"}}
            ${{l3.evidence_boundaries ? `<p style="margin-top:10px;"><strong>Evidence Boundaries:</strong> ${{esc(l3.evidence_boundaries)}}</p>` : ""}}
            <p style="margin-top:10px;font-size:0.82rem;color:var(--muted);">
              <strong>Pinned Source:</strong> <code>${{esc(p.source_path || "local packet")}}</code>
              ${{p.source_sha256 ? ` · <strong>SHA-256:</strong> <code>${{esc(p.source_sha256.slice(0, 16))}}…</code>` : ""}}
              ${{p.inspection_scope ? ` · <strong>Scope:</strong> <code>${{esc(p.inspection_scope)}}</code>` : ""}}
            </p>
          </div>
        `;

        document.getElementById("drawerBody").innerHTML = threeLensHtml + whyHtml + mmlHtml;
        document.getElementById("drawerPinBtn").addEventListener("click", () => togglePin(uid));
        document.getElementById("drawerRevBtn").addEventListener("click", () => toggleReviewed(uid));
        scrim.classList.add("open");
        inspectorDrawer.classList.add("open");
      }}

      // Study Queue Drawer
      function renderQueueDrawer() {{
        const body = document.getElementById("queueBody");
        const pinnedPkts = studyState.pinned.map((uid) => PACKET_BY_UID[uid]).filter(Boolean);
        const revCount = pinnedPkts.filter((p) => isReviewed(p.uid)).length;
        const pct = pinnedPkts.length ? Math.round((revCount / pinnedPkts.length) * 100) : 0;

        let html = `<div class="drawer-section">
          <h3>Mastery Progress</h3>
          <p style="margin:0 0 8px;"><strong>${{revCount}} / ${{pinnedPkts.length}}</strong> pinned briefs marked reviewed (${{pct}}%) · <strong>${{studyState.reviewed.length}}</strong> total reviewed across fleet.</p>
          <div style="height:8px;background:var(--sand);border-radius:4px;overflow:hidden;margin-bottom:12px;">
            <div style="height:100%;width:${{pct}}%;background:var(--green);"></div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="action-btn primary" id="exportMdBtn">Download Markdown Queue (.md)</button>
            <button type="button" class="action-btn" id="copyMdBtn">Copy Markdown</button>
            <button type="button" class="action-btn" id="clearQueueBtn">Clear Queue</button>
          </div>
        </div>`;

        if (!pinnedPkts.length) {{
          html += `<div class="drawer-section"><p style="margin:0;">Your study queue is empty. Click <strong>+ Pin</strong> on any brief card or inside the inspector drawer to build a cross-course reading list.</p></div>`;
        }} else {{
          html += pinnedPkts.map((p) => {{
            const lim = LIMIT_MAP[p.fundamental_limit];
            const rev = isReviewed(p.uid);
            return `<div class="drawer-section" style="padding:12px 14px;">
              <div class="card-top">
                <span class="repo-eyebrow">${{esc(p.repo)}}</span>
                <span class="chip limit" style="background:${{lim.color}}">${{esc(lim.short)}}</span>
              </div>
              <h4 style="font-family:var(--font-serif);margin:4px 0 8px;font-size:1.02rem;">${{esc(p.title)}}</h4>
              <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <button type="button" class="inspect-btn" data-q-inspect="${{esc(p.uid)}}">Inspect →</button>
                <button type="button" class="pin-btn${{rev ? " pinned" : ""}}" data-q-rev="${{esc(p.uid)}}">${{rev ? "Reviewed ✓" : "Mark Reviewed"}}</button>
                <button type="button" class="pin-btn" data-q-unpin="${{esc(p.uid)}}">Remove</button>
              </div>
            </div>`;
          }}).join("");
        }}

        body.innerHTML = html;
        body.querySelectorAll("[data-q-inspect]").forEach((b) => b.addEventListener("click", () => openInspector(b.getAttribute("data-q-inspect"))));
        body.querySelectorAll("[data-q-rev]").forEach((b) => b.addEventListener("click", () => toggleReviewed(b.getAttribute("data-q-rev"))));
        body.querySelectorAll("[data-q-unpin]").forEach((b) => b.addEventListener("click", () => togglePin(b.getAttribute("data-q-unpin"))));

        function buildQueueMarkdown() {{
          const lines = [
            "# Signal Desk Fleet Studio — Personal Study Queue",
            "",
            `- Exported: ${{new Date().toISOString()}}`,
            `- Pinned Briefs: ${{pinnedPkts.length}} (${{revCount}} reviewed)`,
            "- Provenance Note: All briefs remain draft_awaiting_meaning_review (claims_allowed: false) until human Meaning Review.",
            ""
          ];
          pinnedPkts.forEach((p, idx) => {{
            const box = isReviewed(p.uid) ? "x" : " ";
            lines.push(`## ${{idx + 1}}. [${{box}}] ${{p.title}}`);
            lines.push(`- **Repo:** \\`${{p.repo}}\\` (${{p.discipline}})`);
            lines.push(`- **Fundamental Limit:** \\`${{p.fundamental_limit}}\\``);
            lines.push(`- **Status:** \\`${{p.review_status}}\\` (\\`claims_allowed: ${{p.claims_allowed}}\\`)`);
            if (p.layer_1.plain_answer) lines.push(`- **Plain Answer:** ${{p.layer_1.plain_answer}}`);
            if (p.why_ladder.disproof_test) lines.push(`- **Disproof Test:** ${{p.why_ladder.disproof_test}}`);
            lines.push("");
          }});
          return lines.join("\\n");
        }}

        document.getElementById("exportMdBtn").addEventListener("click", () => {{
          const md = buildQueueMarkdown();
          const blob = new Blob([md], {{ type: "text/markdown;charset=utf-8" }});
          const url = URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url;
          a.download = "signal-desk-study-queue.md";
          a.click();
          URL.revokeObjectURL(url);
        }});
        document.getElementById("copyMdBtn").addEventListener("click", async () => {{
          try {{
            await navigator.clipboard.writeText(buildQueueMarkdown());
            document.getElementById("copyMdBtn").textContent = "Copied ✓";
          }} catch (_) {{}}
        }});
        document.getElementById("clearQueueBtn").addEventListener("click", () => {{
          studyState.pinned = [];
          saveStudy();
          renderQueueDrawer();
          renderBriefs();
        }});
      }}

      // Cmd+K Command Palette
      const cmdInput = document.getElementById("cmdInput");
      const cmdResults = document.getElementById("cmdResults");
      const cmdStatus = document.getElementById("cmdStatus");
      let cmdMatches = [];
      let cmdSelected = 0;

      function openCmd() {{
        closeAllOverlays();
        scrim.classList.add("open");
        cmdModal.classList.add("open");
        cmdInput.value = "";
        cmdSelected = 0;
        runCmdSearch("");
        setTimeout(() => cmdInput.focus(), 20);
      }}

      function runCmdSearch(q) {{
        const t0 = performance.now();
        const tokens = q.trim().toLowerCase().split(/\\s+/).filter(Boolean);
        cmdMatches = [];
        for (let i = 0; i < SEARCH_INDEX.length; i++) {{
          const {{ p, hay }} = SEARCH_INDEX[i];
          if (tokens.length) {{
            let ok = true;
            for (let j = 0; j < tokens.length; j++) {{
              if (!hay.includes(tokens[j])) {{ ok = false; break; }}
            }}
            if (!ok) continue;
          }}
          cmdMatches.push(p);
          if (cmdMatches.length >= 40) break;
        }}
        const ms = (performance.now() - t0).toFixed(2);
        cmdStatus.textContent = tokens.length
          ? `${{cmdMatches.length}}${{cmdMatches.length === 40 ? "+" : ""}} matches in ${{ms}} ms`
          : `Showing first ${{cmdMatches.length}} of ${{PACKETS.length}} indexed briefs (${{ms}} ms)`;
        cmdSelected = 0;
        renderCmdResults();
      }}

      function renderCmdResults() {{
        if (!cmdMatches.length) {{
          cmdResults.innerHTML = `<div style="padding:16px;color:var(--muted);">No matching briefs found.</div>`;
          return;
        }}
        cmdResults.innerHTML = cmdMatches.map((p, idx) => {{
          const lim = LIMIT_MAP[p.fundamental_limit];
          return `<button type="button" class="cmd-item${{idx === cmdSelected ? " selected" : ""}}" data-cmd-idx="${{idx}}">
            <div>
              <span class="cmd-item-title">${{esc(p.title)}}</span>
              <span class="cmd-item-sub">${{esc(p.repo)}} · ${{esc((p.layer_1.everyday_words || []).slice(0, 5).join(", "))}}</span>
            </div>
            <span class="chip limit" style="background:${{lim.color}};flex-shrink:0;">${{esc(lim.short)}}</span>
          </button>`;
        }}).join("");
        cmdResults.querySelectorAll(".cmd-item").forEach((btn) => {{
          btn.addEventListener("click", () => {{
            const idx = Number(btn.getAttribute("data-cmd-idx"));
            if (cmdMatches[idx]) openInspector(cmdMatches[idx].uid);
          }});
        }});
      }}

      cmdInput.addEventListener("input", (e) => runCmdSearch(e.target.value));
      cmdInput.addEventListener("keydown", (e) => {{
        if (e.key === "ArrowDown") {{
          e.preventDefault();
          cmdSelected = Math.min(cmdSelected + 1, Math.max(0, cmdMatches.length - 1));
          renderCmdResults();
        }} else if (e.key === "ArrowUp") {{
          e.preventDefault();
          cmdSelected = Math.max(0, cmdSelected - 1);
          renderCmdResults();
        }} else if (e.key === "Enter" && cmdMatches[cmdSelected]) {{
          e.preventDefault();
          openInspector(cmdMatches[cmdSelected].uid);
        }}
      }});

      // Global shortcuts & listeners
      document.addEventListener("keydown", (e) => {{
        if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {{
          e.preventDefault();
          if (cmdModal.classList.contains("open")) closeAllOverlays();
          else openCmd();
        }} else if (e.key === "Escape") {{
          closeAllOverlays();
        }}
      }});

      document.getElementById("openCmdBtn").addEventListener("click", openCmd);
      document.getElementById("openQueueBtn").addEventListener("click", () => {{
        closeAllOverlays();
        renderQueueDrawer();
        scrim.classList.add("open");
        queueDrawer.classList.add("open");
      }});
      document.getElementById("printBtn").addEventListener("click", () => window.print());
      document.getElementById("closeInspectorBtn").addEventListener("click", closeAllOverlays);
      document.getElementById("closeQueueBtn").addEventListener("click", closeAllOverlays);
      scrim.addEventListener("click", closeAllOverlays);

      document.getElementById("inlineSearch").addEventListener("input", (e) => {{
        state.query = e.target.value;
        state.visibleCount = 36;
        renderBriefs();
      }});
      discSel.addEventListener("change", (e) => {{
        state.discipline = e.target.value;
        state.visibleCount = 36;
        renderBriefs();
      }});
      repoSel.addEventListener("change", (e) => {{
        state.repo = e.target.value;
        state.visibleCount = 36;
        renderBriefs();
      }});
      document.getElementById("categoryPills").querySelectorAll(".pill").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          state.category = btn.getAttribute("data-cat");
          state.visibleCount = 36;
          syncAll();
        }});
      }});
      document.getElementById("resetFiltersBtn").addEventListener("click", () => {{
        state.limit = "all";
        state.discipline = "all";
        state.repo = "all";
        state.category = "all";
        state.query = "";
        state.visibleCount = 36;
        document.getElementById("inlineSearch").value = "";
        syncAll();
      }});
      document.getElementById("loadMoreBtn").addEventListener("click", () => {{
        state.visibleCount += 48;
        renderBriefs();
      }});

      function syncAll() {{
        discSel.value = state.discipline;
        repoSel.value = state.repo;
        document.getElementById("categoryPills").querySelectorAll(".pill").forEach((btn) => {{
          btn.classList.toggle("active", btn.getAttribute("data-cat") === state.category);
        }});
        renderSvgBar();
        renderLimitsGrid();
        renderBriefs();
      }}

      saveStudy();
      renderMatrix();
      renderPortfolio();
      syncAll();
    }})();
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Cross-Course Signal Desk Fleet Studio")
    default_atlas = pathlib.Path(__file__).resolve().parents[1]
    default_workspace = default_atlas.parent
    parser.add_argument("--workspace", type=pathlib.Path, default=default_workspace, help="Directory containing sibling repositories")
    parser.add_argument("--atlas-root", type=pathlib.Path, default=default_atlas, help="Path to frontier-signal-atlas repo")
    parser.add_argument("--out", type=pathlib.Path, default=None, help="Output HTML path (default: <atlas-root>/site/fleet-studio.html)")
    args = parser.parse_args()

    out_path = args.out or (args.atlas_root / "site" / "fleet-studio.html")
    fleet = scan_fleet(args.workspace.resolve(), args.atlas_root.resolve())
    import sys

    scripts_dir = str(args.atlas_root.resolve() / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from plain_text_rewriter import rewrite_html_visible

    html_text = rewrite_html_visible(render_html(fleet))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_text, encoding="utf-8")

    s = fleet["summary"]
    print(f"Built Signal Desk Fleet Studio -> {out_path}")
    print(f"  Repos scanned:        {s['total_repos']} ({s['packet_repos']} with packets + world-models-os)")
    print(f"  Total packets:        {s['total_packets']} (mml={s['mml_packets']}, why_ladder={s['why_ladder_packets']}, trends={s['trend_packets']})")
    print(f"  Fundamental limits:   {s['limit_totals']}")
    print(f"  Provenance gate:      draft={s['draft_total']}, claims_allowed={s['claims_allowed_total']}, review_statuses={s['review_totals']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
