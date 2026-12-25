#!/usr/bin/env python3
"""Build the Signal-Desk OS Unified Cross-Course Search & Knowledge Hub.

Dynamically harvests across all mounted *-concepts-research repositories:
  1. Verified Zero-GPU Python Labs (data/exports/lab-verification-results.json)
  2. Validated Mental-Model-Lab (MML) Briefs (mml/*.json)
  3. SHA-256-Pinned Frontier Paper Briefs (raw-material/frontier-sources/*.md)
  4. Special Plain-English Companion Guides (partha-series.html, papers-companion.html)

Outputs:
  - data/unified-knowledge-index.json
  - site/search.html (coffee-cream-espresso interactive cross-course search & limit matrix)
"""
from __future__ import annotations

import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ORG_ROOT = ROOT.parent

LIMITS = [
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
]

ARXIV_RE = re.compile(r"arXiv:\d{4}\.\d{4,5}", re.IGNORECASE)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def pretty_course_title(slug: str, manifest: dict[str, Any]) -> str:
    title = manifest.get("title") or slug.replace("-concepts-research", "").replace("-", " ").title()
    for abbr in ("Ai", "Llm", "Mit", "Mcp", "Rlvr", "Cmu", "Upenn"):
        title = title.replace(f" {abbr} ", f" {abbr.upper()} ")
        if title.startswith(abbr + " "):
            title = abbr.upper() + title[len(abbr) :]
    return title


def short_course_label(slug: str) -> str:
    mapping = {
        "ai-for-systems-unified-concepts-research": "AI for Systems",
        "llm-architecture-and-reasoning-concepts-research": "LLM Architecture & Reasoning",
        "mit-65940-efficient-ai-concepts-research": "MIT 6.5940 Efficient AI",
        "agentic-engineering-and-harness-verification-concepts-research": "Agentic Engineering & Harnesses",
        "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research": "AI for Biology & Virtual Cells",
        "oxford-aics-ai-cognition-society-concepts-research": "Oxford AI, Cognition & Society",
        "rl-first-principles": "RL First Principles (Silver -> RLVR)",
        "upenn-cis6280-world-models-concepts-research": "UPenn CIS 6280 World Models",
    }
    return mapping.get(slug, slug.replace("-concepts-research", "").replace("-", " ").title())


def normalize_limit(raw: Any) -> str:
    if not isinstance(raw, str):
        return ""
    val = raw.strip().lower()
    if val in LIMITS:
        return val
    for lim in LIMITS:
        if lim in val:
            return lim
    return ""


def extract_mml_limit(data: dict[str, Any]) -> str:
    for key in ("fundamental_limit", "limit", "primary_limit"):
        lim = normalize_limit(data.get(key))
        if lim:
            return lim
    for section_key in ("why_ladder", "rungs", "layer1", "layer2", "layer3", "mental_model", "limits"):
        blob = json.dumps(data.get(section_key, ""))
        for lim in LIMITS:
            if lim in blob:
                return lim
    return ""


def extract_mml_summary(data: dict[str, Any]) -> str:
    for key in ("one_sentence_summary", "plain_summary", "summary", "everyday_answer"):
        v = data.get(key)
        if isinstance(v, str) and v.strip():
            return v.strip()[:260]
    l1 = data.get("layer1") or data.get("layer_1") or {}
    if isinstance(l1, dict):
        for key in ("summary", "core_idea", "what_happens", "plain_answer", "explanation"):
            v = l1.get(key)
            if isinstance(v, str) and v.strip():
                return v.strip()[:260]
    wl = data.get("why_ladder")
    if isinstance(wl, list) and wl:
        first = wl[0]
        if isinstance(first, dict):
            for k in ("answer", "claim", "statement", "text"):
                v = first.get(k)
                if isinstance(v, str) and v.strip():
                    return v.strip()[:260]
    return "Validated 5-Rung Why-Ladder and 3-Layer Mental-Model-Lab (MML) packet."


def harvest_repo(repo_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    slug = repo_dir.name
    manifest = load_json(repo_dir / "signal-desk.json") or {}
    course_title = pretty_course_title(slug, manifest)
    course_short = short_course_label(slug)
    portal_href = f"https://mehtama1234.github.io/{slug}/index.html"
    workbench_href = f"https://mehtama1234.github.io/{slug}/learn.html"
    github_url = f"https://github.com/mehtama1234/{slug}"

    records: list[dict[str, Any]] = []

    # 1. Verified Zero-GPU Labs
    lab_res = load_json(repo_dir / "data" / "exports" / "lab-verification-results.json")
    lab_items: list[dict[str, Any]] = []
    if isinstance(lab_res, list):
        lab_items = [x for x in lab_res if isinstance(x, dict)]
    elif isinstance(lab_res, dict):
        cand = lab_res.get("labs") or lab_res.get("results") or []
        if isinstance(cand, list):
            lab_items = [x for x in cand if isinstance(x, dict)]

    for lab in lab_items:
        lab_id = str(lab.get("lab_id") or lab.get("id") or "lab")
        topic = str(lab.get("topic") or lab.get("title") or lab_id)
        lim = normalize_limit(lab.get("fundamental_limit") or lab.get("limit"))
        takeaway = str(lab.get("takeaway") or lab.get("summary") or "").strip()
        if not takeaway and isinstance(lab.get("metrics"), dict):
            pairs = [f"{k}={v}" for k, v in list(lab["metrics"].items())[:4]]
            takeaway = "Verified metrics: " + ", ".join(pairs)
        records.append(
            {
                "id": f"{slug}:lab:{lab_id}",
                "type": "lab",
                "type_label": "Verified Lab",
                "course_slug": slug,
                "course_short": course_short,
                "title": f"{lab_id}: {topic}",
                "limit": lim,
                "summary": takeaway[:260],
                "arxiv_ids": [],
                "href": portal_href + "#labs",
                "github_url": github_url,
            }
        )

    # 2. Validated MML Briefs
    mml_dir = repo_dir / "mml"
    if mml_dir.is_dir():
        for p in sorted(mml_dir.glob("*.json")):
            if p.name.startswith("_"):
                continue
            data = load_json(p)
            if not isinstance(data, dict):
                continue
            title = str(data.get("title") or p.stem.replace("-", " ").title())
            lim = extract_mml_limit(data)
            summary = extract_mml_summary(data)
            records.append(
                {
                    "id": f"{slug}:mml:{p.stem}",
                    "type": "mml",
                    "type_label": "MML Brief",
                    "course_slug": slug,
                    "course_short": course_short,
                    "title": title,
                    "limit": lim,
                    "summary": summary,
                    "arxiv_ids": sorted(set(ARXIV_RE.findall(json.dumps(data))))[:5],
                    "href": workbench_href if (repo_dir / "site" / "learn.html").is_file() else portal_href,
                    "github_url": f"{github_url}/blob/main/mml/{p.stem}.md",
                }
            )

    # 3. Frontier Paper Briefs
    fs_dir = repo_dir / "raw-material" / "frontier-sources"
    if fs_dir.is_dir():
        for p in sorted(fs_dir.glob("*.md")):
            txt = p.read_text(encoding="utf-8", errors="ignore")
            h1 = p.stem.replace("-", " ").title()
            for line in txt.splitlines():
                if line.startswith("# "):
                    h1 = line[2:].strip()
                    break
            arxiv_ids = sorted(set(ARXIV_RE.findall(txt)))[:8]
            lim = ""
            for cand in LIMITS:
                if cand in txt:
                    lim = cand
                    break
            summary_lines = [
                ln.strip("-* ").strip()
                for ln in txt.splitlines()
                if ln.strip()
                and not ln.startswith("#")
                and not ln.startswith(">")
                and "review_status" not in ln
                and "claims_allowed" not in ln
                and "source_provenance" not in ln
                and len(ln.strip()) > 35
            ]
            summary = summary_lines[0][:240] if summary_lines else "Pinned primary frontier source brief."
            records.append(
                {
                    "id": f"{slug}:brief:{p.stem}",
                    "type": "brief",
                    "type_label": "Frontier Brief",
                    "course_slug": slug,
                    "course_short": course_short,
                    "title": h1,
                    "limit": lim,
                    "summary": summary,
                    "arxiv_ids": arxiv_ids,
                    "href": portal_href,
                    "github_url": f"{github_url}/blob/main/raw-material/frontier-sources/{p.name}",
                }
            )

    # 4. Special Plain-English Companion Guides (e.g. Partha Day-by-Day + 5-Track Papers Companion)
    companion_md = repo_dir / "analysis" / "survey" / "extended-papers-and-related-topics-companion.md"
    if companion_md.is_file() and (repo_dir / "site" / "papers-companion.html").is_file():
        txt = companion_md.read_text(encoding="utf-8", errors="ignore")
        blocks = re.split(r"\n### ", txt)
        for blk in blocks[1:]:
            lines = blk.splitlines()
            head = lines[0].strip()
            lim_m = re.search(r"\(`([a-z_]+)`\)", head)
            lim = normalize_limit(lim_m.group(1)) if lim_m else ""
            title = re.sub(r"\s*\(`[a-z_]+`\)\s*$", "", head).strip()
            what_m = re.search(r"\*\*What happens:\*\*\s*(.+)", blk)
            summary = what_m.group(1).strip()[:240] if what_m else "Plain-English 5-Track companion concept."
            arxiv_ids = sorted(set(ARXIV_RE.findall(blk)))[:5]
            records.append(
                {
                    "id": f"{slug}:companion:{re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:40]}",
                    "type": "concept",
                    "type_label": "5-Track Concept",
                    "course_slug": slug,
                    "course_short": course_short,
                    "title": title,
                    "limit": lim,
                    "summary": summary,
                    "arxiv_ids": arxiv_ids,
                    "href": f"https://mehtama1234.github.io/{slug}/papers-companion.html",
                    "github_url": f"{github_url}/blob/main/analysis/survey/extended-papers-and-related-topics-companion.md",
                }
            )

    partha_md = repo_dir / "analysis" / "survey" / "partha-ai4systems-day-by-day-concept-guide.md"
    if partha_md.is_file() and (repo_dir / "site" / "partha-series.html").is_file():
        txt = partha_md.read_text(encoding="utf-8", errors="ignore")
        blocks = re.split(r"\n#### ", txt)
        for blk in blocks[1:]:
            lines = blk.splitlines()
            head = lines[0].strip()
            lim_m = re.search(r"\(`([a-z_]+)`\)", head)
            lim = normalize_limit(lim_m.group(1)) if lim_m else ""
            title = re.sub(r"\s*\(`[a-z_]+`\)\s*$", "", head).strip()
            what_m = re.search(r"\*\*What happens:\*\*\s*(.+)", blk)
            summary = what_m.group(1).strip()[:240] if what_m else "Plain-English concept from Partha #AI4Systems."
            arxiv_ids = sorted(set(ARXIV_RE.findall(blk)))[:5]
            records.append(
                {
                    "id": f"{slug}:partha:{re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:40]}",
                    "type": "concept",
                    "type_label": "Day-by-Day Concept",
                    "course_slug": slug,
                    "course_short": course_short,
                    "title": title,
                    "limit": lim,
                    "summary": summary,
                    "arxiv_ids": arxiv_ids,
                    "href": f"https://mehtama1234.github.io/{slug}/partha-series.html",
                    "github_url": f"{github_url}/blob/main/analysis/survey/partha-ai4systems-day-by-day-concept-guide.md",
                }
            )


    # 5. Any 32-subtheme / trends atlas markdown under analysis/survey/
    survey_dir = repo_dir / "analysis" / "survey"
    if survey_dir.is_dir():
        for ap in sorted(survey_dir.glob("*atlas*.md")):
            txt = ap.read_text(encoding="utf-8", errors="ignore")
            atlas_href = f"https://mehtama1234.github.io/{slug}/atlas.html" if (repo_dir / "site" / "atlas.html").is_file() else portal_href
            for blk in re.split(r"\n### ", txt)[1:]:
                head = blk.splitlines()[0].strip()
                lim_m = re.search(r"\(`([a-z_]+)`\)", head)
                lim = normalize_limit(lim_m.group(1)) if lim_m else ""
                title = re.sub(r"\s*\(`[a-z_]+`\)\s*$", "", head).strip()
                tr_m = re.search(r"\*\*(?:Subtrend|What happens):\*\*\s*(.+)", blk)
                summary = tr_m.group(1).strip()[:240] if tr_m else "Plain-English trends atlas subtheme."
                arxiv_ids = sorted(set(ARXIV_RE.findall(blk)))[:5]
                records.append({
                    "id": f"{slug}:atlas:{re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:40]}",
                    "type": "concept",
                    "type_label": "Trends Subtheme",
                    "course_slug": slug,
                    "course_short": course_short,
                    "title": title,
                    "limit": lim,
                    "summary": summary,
                    "arxiv_ids": arxiv_ids,
                    "href": atlas_href,
                    "github_url": f"{github_url}/blob/main/analysis/survey/{ap.name}",
                })

    course_meta = {
        "slug": slug,
        "title": course_title,
        "short": course_short,
        "portal_href": portal_href,
        "record_count": len(records),
    }
    return course_meta, records


def main() -> int:
    courses: list[dict[str, Any]] = []
    all_records: list[dict[str, Any]] = []

    if ORG_ROOT.is_dir():
        for child in sorted(ORG_ROOT.iterdir()):
            if not child.is_dir() or child.name == ROOT.name or child.name.startswith("."):
                continue
            if child.name.endswith("-concepts-research") or child.name == "rl-first-principles":
                cmeta, recs = harvest_repo(child)
                if recs:
                    courses.append(cmeta)
                    all_records.extend(recs)

    # Build Course x Fundamental Limit matrix
    matrix: dict[str, dict[str, int]] = {}
    for c in courses:
        matrix[c["slug"]] = {lim: 0 for lim in LIMITS}
    for r in all_records:
        if r["limit"] in LIMITS:
            matrix[r["course_slug"]][r["limit"]] += 1

    unique_arxiv = sorted({aid for r in all_records for aid in r["arxiv_ids"]})
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    index_payload = {
        "schema_version": "1.0",
        "generated_utc": generated,
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "counts": {
            "courses": len(courses),
            "total_records": len(all_records),
            "labs": sum(1 for r in all_records if r["type"] == "lab"),
            "mml_briefs": sum(1 for r in all_records if r["type"] == "mml"),
            "frontier_briefs": sum(1 for r in all_records if r["type"] == "brief"),
            "companion_concepts": sum(1 for r in all_records if r["type"] == "concept"),
            "unique_arxiv_papers": len(unique_arxiv),
        },
        "courses": courses,
        "limit_matrix": matrix,
        "records": all_records,
    }

    idx_out = ROOT / "data" / "unified-knowledge-index.json"
    idx_out.parent.mkdir(parents=True, exist_ok=True)
    idx_out.write_text(json.dumps(index_payload, indent=2) + "\n", encoding="utf-8")

    # Build Matrix HTML
    matrix_rows = []
    for c in courses:
        cells = []
        for lim in LIMITS:
            cnt = matrix[c["slug"]][lim]
            cls = "m-cell nonzero" if cnt > 0 else "m-cell zero"
            cells.append(
                f'<td><button type="button" class="{cls}" data-matrix-course="{html.escape(c["slug"])}" data-matrix-limit="{lim}" title="Filter {html.escape(c["short"])} by {lim}">{cnt}</button></td>'
            )
        matrix_rows.append(
            f'<tr><th scope="row">{html.escape(c["short"])}</th>{"".join(cells)}</tr>'
        )

    course_pills = [
        f'<button class="pill" type="button" data-course="all" aria-pressed="true">All Courses ({len(courses)})</button>'
    ]
    for c in courses:
        course_pills.append(
            f'<button class="pill" type="button" data-course="{html.escape(c["slug"])}" aria-pressed="false">{html.escape(c["short"])} ({c["record_count"]})</button>'
        )

    type_counts = {
        "lab": index_payload["counts"]["labs"],
        "mml": index_payload["counts"]["mml_briefs"],
        "brief": index_payload["counts"]["frontier_briefs"],
        "concept": index_payload["counts"]["companion_concepts"],
    }
    type_pills = [
        f'<button class="pill type-pill" type="button" data-type="all" aria-pressed="true">All Types ({len(all_records)})</button>',
        f'<button class="pill type-pill" type="button" data-type="lab" aria-pressed="false">Verified Labs ({type_counts["lab"]})</button>',
        f'<button class="pill type-pill" type="button" data-type="mml" aria-pressed="false">MML Briefs ({type_counts["mml"]})</button>',
        f'<button class="pill type-pill" type="button" data-type="brief" aria-pressed="false">Frontier Briefs ({type_counts["brief"]})</button>',
        f'<button class="pill type-pill" type="button" data-type="concept" aria-pressed="false">Deep-Dive Concepts ({type_counts["concept"]})</button>',
    ]

    limit_pills = ['<button class="pill limit-pill" type="button" data-limit="all" aria-pressed="true">All 6 Limits</button>']
    for lim in LIMITS:
        limit_pills.append(f'<button class="pill limit-pill" type="button" data-limit="{lim}" aria-pressed="false">{lim}</button>')

    records_json_safe = json.dumps(all_records).replace("</", "<\\/")

    page_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Signal-Desk OS · Cross-Course Master Search &amp; Limit Matrix</title>
  <link rel="stylesheet" href="house-kit/fonts.css">
  <link rel="stylesheet" href="house-kit/tokens.css">
  <style>
    :root {{ --cream:#f4ede1; --sheet:#fbf8f2; --espresso:#2a1f19; --ink:#211a16; --muted:#54493f; --rust:#9b4019; --crema:#e3b98f; --forest:#266541; --border:#dccfba; }}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--cream); color:var(--ink); font-family:"Inter Tight",Inter,system-ui,-apple-system,sans-serif; line-height:1.55; overflow-x:hidden; }}
    .topbar {{ background:var(--espresso); color:var(--cream); padding:14px 24px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; }}
    .topbar .brand {{ font-family:"Fraunces",Georgia,serif; font-weight:700; font-size:1.06rem; }}
    .topbar nav {{ display:flex; flex-wrap:wrap; gap:14px; font-size:0.9rem; }}
    .topbar nav a {{ color:var(--crema); text-decoration:none; font-weight:600; }}
    .topbar nav a.active {{ color:#fbf8f2; text-decoration:underline; }}
    .wrap {{ max-width:1180px; margin:0 auto; padding:26px 20px 64px; }}
    .hero {{ background:var(--sheet); border:1px solid var(--border); border-top:5px solid var(--rust); border-radius:10px; padding:24px; margin-bottom:22px; }}
    .eyebrow {{ text-transform:uppercase; letter-spacing:0.08em; font-size:0.78rem; font-weight:700; color:var(--rust); margin:0 0 6px; }}
    h1 {{ margin:0 0 10px; font-family:"Fraunces",Georgia,serif; font-size:clamp(1.5rem,3vw,2.2rem); color:var(--espresso); }}
    h2 {{ margin:0 0 10px; font-family:"Fraunces",Georgia,serif; font-size:1.2rem; color:var(--espresso); }}
    .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:10px; margin-top:16px; }}
    .stat {{ background:var(--cream); border:1px solid var(--border); border-radius:8px; padding:10px 12px; }}
    .stat .val {{ font-size:1.45rem; font-weight:700; color:var(--espresso); }}
    .stat .lbl {{ font-size:0.76rem; color:var(--muted); text-transform:uppercase; letter-spacing:0.04em; }}
    .matrix-box {{ background:var(--sheet); border:1px solid var(--border); border-radius:10px; padding:18px; margin-bottom:22px; }}
    .table-scroll {{ overflow-x:auto; width:100%; }}
    table.matrix {{ width:100%; border-collapse:collapse; font-size:0.84rem; }}
    table.matrix th, table.matrix td {{ border-bottom:1px solid var(--border); padding:8px 6px; text-align:center; }}
    table.matrix th:first-child {{ text-align:left; font-weight:700; color:var(--espresso); min-width:170px; }}
    table.matrix thead th {{ font-family:"JetBrains Mono",Consolas,monospace; font-size:0.74rem; color:var(--muted); background:var(--cream); }}
    .m-cell {{ border:1px solid var(--border); border-radius:6px; padding:4px 10px; font-weight:700; cursor:pointer; min-width:36px; }}
    .m-cell.nonzero {{ background:#e6f2ea; color:var(--forest); border-color:#b5d5c1; }}
    .m-cell.nonzero:hover {{ background:var(--forest); color:#fbf8f2; }}
    .m-cell.zero {{ background:var(--cream); color:var(--muted); opacity:0.6; }}
    .search-row {{ display:flex; flex-wrap:wrap; gap:10px; margin:16px 0 12px; }}
    .search-row input {{ flex:1; min-width:220px; padding:11px 14px; border:1px solid var(--border); border-radius:8px; background:var(--sheet); color:var(--ink); font-size:0.95rem; }}
    .reset-btn {{ background:var(--rust); color:#fbf8f2; border:none; border-radius:8px; padding:10px 16px; font-weight:700; cursor:pointer; font-size:0.88rem; }}
    .filter-label {{ font-size:0.76rem; font-weight:700; text-transform:uppercase; letter-spacing:0.06em; color:var(--muted); margin:10px 0 5px; }}
    .filter-bar {{ display:flex; flex-wrap:wrap; gap:7px; margin-bottom:8px; }}
    .pill {{ background:var(--sheet); border:1px solid var(--border); color:var(--espresso); padding:6px 12px; border-radius:999px; cursor:pointer; font-weight:600; font-size:0.82rem; }}
    .pill[aria-pressed="true"] {{ background:var(--espresso); color:var(--cream); border-color:var(--espresso); }}
    .type-pill[aria-pressed="true"] {{ background:var(--rust); border-color:var(--rust); color:#fbf8f2; }}
    .limit-pill[aria-pressed="true"] {{ background:var(--forest); border-color:var(--forest); color:#fbf8f2; }}
    .result-bar {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin:16px 0 12px; font-size:0.9rem; color:var(--muted); }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(310px,1fr)); gap:14px; }}
    .card {{ background:var(--sheet); border:1px solid var(--border); border-left:4px solid var(--forest); border-radius:10px; padding:15px; display:flex; flex-direction:column; justify-content:space-between; gap:10px; }}
    .card-top {{ display:flex; flex-wrap:wrap; justify-content:space-between; gap:6px; align-items:center; }}
    .tag {{ font-size:0.73rem; font-weight:700; padding:2px 8px; border-radius:999px; background:#efe6d7; color:var(--espresso); }}
    .tag.type {{ background:var(--rust); color:#fbf8f2; }}
    .tag.limit {{ font-family:Consolas,monospace; background:#e6f2ea; color:var(--forest); border:1px solid #b5d5c1; }}
    .card h3 {{ margin:0; font-size:1.02rem; color:var(--espresso); }}
    .card p {{ margin:0; font-size:0.89rem; color:var(--ink); }}
    .arxiv-row {{ display:flex; flex-wrap:wrap; gap:5px; }}
    .arxiv-chip {{ font-family:Consolas,monospace; font-size:0.73rem; background:var(--cream); border:1px solid var(--border); padding:2px 6px; border-radius:4px; color:var(--muted); }}
    .links {{ display:flex; flex-wrap:wrap; gap:8px; }}
    .links a {{ font-size:0.82rem; font-weight:700; text-decoration:none; color:var(--espresso); background:var(--cream); border:1px solid var(--border); padding:5px 10px; border-radius:6px; }}
    .links a.primary {{ background:var(--espresso); color:var(--cream); border-color:var(--espresso); }}
    .site-footer {{ background:var(--espresso); color:var(--crema); padding:18px 24px; font-size:0.84rem; display:flex; flex-wrap:wrap; justify-content:space-between; gap:10px; }}
    @media (max-width: 640px) {{
      .wrap {{ padding:18px 12px 48px; }}
      .grid {{ grid-template-columns:1fr; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">Signal-Desk OS · Cross-Course Master Search</div>
    <nav>
      <a href="index.html">Atlas Home</a>
      <a href="fleet.html">Fleet Launcher</a>
      <a href="search.html" class="active">Master Search</a>
      <a href="master-keynote.html">Master Investor Deck</a>
      <a href="master-whitepaper.html">Master Whitepaper</a>
      <a href="opportunities-radar.html">2027-2031 Opportunity Radar</a>
    </nav>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="eyebrow">All 5 Flagship Courses · Everyday Words · SHA-256 Pinned Provenance</p>
      <h1>Search Every Lab, MML Brief, Paper, and Concept Across the Fleet</h1>
      <p>Type any topic, chip, paper identifier (such as <code>AlphaEvolve</code>, <code>CUDA-L2</code>, <code>Palomar</code>, <code>800 VDC</code>, <code>MLGO</code>, <code>Rust</code>, <code>NVFP4</code>, <code>HarnessTax</code>, or <code>AlphaGenome</code>) to find matching verified simulations, Mental-Model-Lab (MML) briefs, and primary frontier sources across all five courses. Updated {generated}.</p>
      <div class="stats">
        <div class="stat"><div class="val">{len(all_records)}</div><div class="lbl">Indexed Records</div></div>
        <div class="stat"><div class="val">{type_counts['lab']}</div><div class="lbl">Verified Zero-GPU Labs</div></div>
        <div class="stat"><div class="val">{type_counts['mml']}</div><div class="lbl">Validated MML Briefs</div></div>
        <div class="stat"><div class="val">{type_counts['brief']}</div><div class="lbl">Frontier Paper Briefs</div></div>
        <div class="stat"><div class="val">{len(unique_arxiv)}</div><div class="lbl">Unique arXiv Papers</div></div>
      </div>
    </section>

    <section class="matrix-box" aria-labelledby="matrix-title">
      <h2 id="matrix-title">Cross-Course Fundamental-Limit Matrix (Click Any Count to Filter)</h2>
      <p style="margin:0 0 12px;font-size:0.88rem;color:var(--muted);">The same six physical limits explain why systems fail across computer hardware, reasoning models, efficient quantization, coding agents, and virtual cell biology.</p>
      <div class="table-scroll">
        <table class="matrix">
          <thead>
            <tr>
              <th>Course Repository</th>
              {"".join(f'<th>{lim}</th>' for lim in LIMITS)}
            </tr>
          </thead>
          <tbody>
            {"".join(matrix_rows)}
          </tbody>
        </table>
      </div>
    </section>

    <div class="search-row">
      <input id="qBox" type="search" placeholder="Search concepts, labs, arXiv IDs, authors, or hardware mechanisms..." aria-label="Search all courses">
      <button id="resetBtn" class="reset-btn" type="button">Reset Filters</button>
    </div>

    <div class="filter-label">Course</div>
    <div class="filter-bar" role="group" aria-label="Filter by Course">{"".join(course_pills)}</div>

    <div class="filter-label">Record Type</div>
    <div class="filter-bar" role="group" aria-label="Filter by Type">{"".join(type_pills)}</div>

    <div class="filter-label">Fundamental Limit</div>
    <div class="filter-bar" role="group" aria-label="Filter by Limit">{"".join(limit_pills)}</div>

    <div class="result-bar">
      <strong id="resultCount">Showing {len(all_records)} of {len(all_records)} records</strong>
      <span><code>review_status: "draft_awaiting_meaning_review"</code> &middot; <code>claims_allowed: false</code></span>
    </div>

    <div class="grid" id="resultsGrid"></div>
  </main>
  <footer class="site-footer">
    <span>frontier-signal-atlas · Signal-Desk OS Cross-Course Search Hub</span>
    <span>Run <code>python scripts/refresh_signal_desk_fleet.py</code> to rebuild every index</span>
  </footer>
  <script>
    const RECORDS = {records_json_safe};
    (function () {{
      let activeCourse = 'all';
      let activeType = 'all';
      let activeLimit = 'all';
      const qBox = document.getElementById('qBox');
      const grid = document.getElementById('resultsGrid');
      const countEl = document.getElementById('resultCount');
      const courseBtns = document.querySelectorAll('[data-course].pill');
      const typeBtns = document.querySelectorAll('[data-type].pill');
      const limitBtns = document.querySelectorAll('[data-limit].pill');

      function esc(s) {{
        return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
      }}

      function syncPills() {{
        courseBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.course === activeCourse)));
        typeBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.type === activeType)));
        limitBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.limit === activeLimit)));
      }}

      function render() {{
        const q = (qBox.value || '').trim().toLowerCase();
        const filtered = RECORDS.filter(r => {{
          if (activeCourse !== 'all' && r.course_slug !== activeCourse) return false;
          if (activeType !== 'all' && r.type !== activeType) return false;
          if (activeLimit !== 'all' && r.limit !== activeLimit) return false;
          if (!q) return true;
          const hay = (r.title + ' ' + r.summary + ' ' + r.course_short + ' ' + r.limit + ' ' + (r.arxiv_ids || []).join(' ')).toLowerCase();
          return hay.indexOf(q) !== -1;
        }});
        countEl.textContent = 'Showing ' + filtered.length + ' of ' + RECORDS.length + ' records';
        grid.innerHTML = filtered.map(r => {{
          const limBadge = r.limit ? '<span class="tag limit">' + esc(r.limit) + '</span>' : '';
          const arx = (r.arxiv_ids || []).map(a => '<span class="arxiv-chip">' + esc(a) + '</span>').join('');
          return '<article class="card">' +
            '<div>' +
              '<div class="card-top"><span class="tag type">' + esc(r.type_label) + '</span><span class="tag">' + esc(r.course_short) + '</span>' + limBadge + '</div>' +
              '<h3 style="margin-top:8px;">' + esc(r.title) + '</h3>' +
              '<p style="margin-top:6px;">' + esc(r.summary) + '</p>' +
              (arx ? '<div class="arxiv-row" style="margin-top:8px;">' + arx + '</div>' : '') +
            '</div>' +
            '<div class="links">' +
              `<a class="primary" href="${{esc(r.href)}}">Open Surface</a>` +
              `<a href="${{esc(r.github_url)}}" target="_blank" rel="noopener">GitHub Source</a>` +
            '</div>' +
          '</article>';
        }}).join('');
      }}

      qBox.addEventListener('input', render);
      courseBtns.forEach(b => b.addEventListener('click', () => {{ activeCourse = b.dataset.course; syncPills(); render(); }}));
      typeBtns.forEach(b => b.addEventListener('click', () => {{ activeType = b.dataset.type; syncPills(); render(); }}));
      limitBtns.forEach(b => b.addEventListener('click', () => {{ activeLimit = b.dataset.limit; syncPills(); render(); }}));
      document.querySelectorAll('.m-cell').forEach(btn => {{
        btn.addEventListener('click', () => {{
          activeCourse = btn.dataset.matrixCourse;
          activeLimit = btn.dataset.matrixLimit;
          activeType = 'all';
          syncPills();
          render();
          qBox.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        }});
      }});
      document.getElementById('resetBtn').addEventListener('click', () => {{
        activeCourse = 'all'; activeType = 'all'; activeLimit = 'all'; qBox.value = '';
        syncPills(); render();
      }});
      render();
    }})();
  </script>
</body>
</html>
"""
    out_html = ROOT / "site" / "search.html"
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(page_html, encoding="utf-8")
    print(f"Built site/search.html ({len(all_records)} records across {len(courses)} courses, {len(unique_arxiv)} unique arXiv papers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
