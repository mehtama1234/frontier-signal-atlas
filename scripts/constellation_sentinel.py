"""Constellation Sentinel for the 14-site Sense-to-Silicon Research Atlas.

Scans all 14 repositories on disk under C:\\Users\\mehta\\.gemini\\antigravity\\scratch\\,
verifies canonical Markdown files, SHA-256 hashes, chapter counts, plain-English
zero-jargon compliance (Markdown + rendered HTML), core HTML pages, all 29 core
PDFs and 13 NotebookLM audio-brief scripts, and writes:
  - frontier-signal-atlas/site/status.html
  - frontier-signal-atlas/site/downloads/constellation-manifest.json
  - frontier-signal-atlas/site/sitemap.xml
  - frontier-signal-atlas/site/robots.txt
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch")
HUB_SITE = ROOT / "frontier-signal-atlas" / "site"
MANIFEST_OUT = HUB_SITE / "downloads" / "constellation-manifest.json"
STATUS_OUT = HUB_SITE / "status.html"
SITEMAP_OUT = HUB_SITE / "sitemap.xml"
ROBOTS_OUT = HUB_SITE / "robots.txt"
GITHUB_PAGES_BASE = "https://mehtama1234.github.io"
HUB_BASE_URL = f"{GITHUB_PAGES_BASE}/frontier-signal-atlas/"

# Exact JARGON_AND_CLICHES list from audit_plain_english_deep.py
JARGON_AND_CLICHES = [
    # Cliches & vague words
    r"\bfrontier\b", r"\brevolutionary\b", r"\bparadigm\b", r"\bstate-of-the-art\b",
    r"\bseamless\b", r"\bholistic\b", r"\bsynergy\b", r"\bepistemic\b",
    r"\brobust\b", r"\bscalable\b", r"\bscalability\b", r"\bleverage\b",
    r"\becosystem\b", r"\bunlock\b", r"\bunlocks\b", r"\bunlocking\b",
    r"\btransform\b", r"\btransformative\b", r"\bcutting-edge\b", r"\bnext-generation\b",
    r"\bmission-critical\b", r"\bactionable\b", r"\bdeep-tech\b", r"\bmoat\b", r"\bmoats\b",
    r"\bplumbing\b", r"\bcompounding\b", r"\bflywheel\b", r"\bwrapper\b", r"\bwrappers\b",
    r"\bnovel\b", r"\boptimize\b", r"\boptimizes\b", r"\boptimizing\b", r"\boptimization\b",
    # Analogies / metaphors
    r"\bnotebook\b", r"\bbucket brigade\b", r"\bblack box\b", r"\bmicroscope\b",
    r"\bwar room\b", r"\bdreaming\b", r"\blike a\b", r"\bthink of it as\b", r"\bimagine a\b",
    # Heavy technical / academic jargon that fails zero-background readers
    r"\bheuristic\b", r"\bheuristics\b", r"\bpreemption\b", r"\bpreemptions\b",
    r"\bbootstrapping\b", r"\bcontraction\b", r"\bmarkov\b", r"\bbanach\b",
    r"\bextrapolate\b", r"\bextrapolates\b", r"\bextrapolating\b", r"\bextrapolation\b",
    r"\bstochastic\b", r"\bamortize\b", r"\bamortized\b", r"\bamortizes\b", r"\bamortizing\b",
    r"\bautoregressive\b", r"\bcongeneric\b", r"\bsycophantic\b", r"\bsycophancy\b",
    r"\bsandbagging\b", r"\bdisaggregated\b", r"\bdisaggregating\b", r"\bquantization\b",
    r"\bquantize\b", r"\bquantized\b", r"\bquantizing\b", r"\btelemetry\b",
    r"\bunimodal\b", r"\bmultimodal\b", r"\bconfounded\b", r"\bconfounding\b",
    r"\btrajectory\b", r"\btrajectories\b", r"\bmanifold\b", r"\bmanifolds\b",
    r"\bsurrogate\b", r"\bsurrogates\b", r"\bablation\b", r"\bablations\b",
    r"\bexfiltrate\b", r"\bexfiltrates\b", r"\bin-situ\b", r"\btomogram\b", r"\btomograms\b",
    r"\btacit\b", r"\bmonotonic\b", r"\bmonotonically\b", r"\bmyopic\b", r"\bmyopia\b",
    r"\baliasing\b", r"\baliased\b", r"\blatent\b", r"\binvariant\b", r"\binvariants\b",
    r"\bperturbation\b", r"\bperturbations\b", r"\bconformation\b", r"\bconformational\b",
    r"\bthermodynamic\b", r"\bthermodynamics\b", r"\binterpolation\b", r"\bproximal\b",
    r"\bkullback\b", r"\bleibler\b", r"\bentropy\b", r"\bdivergence\b", r"\bsparsity\b",
    r"\btensor\b", r"\btensors\b", r"\bkernel\b", r"\bkernels\b", r"\bthroughput\b",
    r"\blatency\b", r"\bprovisioning\b", r"\bassimilation\b", r"\bbackpressure\b",
    r"\bdeterministic\b", r"\bprobabilistic\b", r"\bcompositional\b", r"\binterventional\b",
    r"\bnon-contiguous\b", r"\bfragmentation\b", r"\bsharding\b", r"\bsharded\b",
    r"\bmicrobatch\b", r"\bmicrobatches\b", r"\bcolocated\b", r"\bcolocating\b",
    r"\bsemantic\b", r"\bidempotent\b", r"\bschema\b", r"\bschemas\b",
    r"\bregression\b", r"\bregressions\b", r"\bsubagent\b", r"\bsubagents\b",
    r"\bprovenance\b", r"\blineage\b", r"\binteratomic\b", r"\breprojection\b",
    # Internal enum labels
    r"Information limit:", r"Waiting or movement limit:", r"Feedback or delay limit:",
    r"Sample support limit:", r"Boundary constraint:", r"Incentive or proxy gap:",
]
JARGON_REGEXES = [re.compile(pat, flags=re.IGNORECASE) for pat in JARGON_AND_CLICHES]

HUB_CORE_PAGES = [
    "index.html",
    "constellation.html",
    "paths.html",
    "wall-map.html",
    "compare.html",
    "flashcards.html",
    "glossary.html",
    "handout.html",
    "patents-explorer.html",
    "conference-kit.html",
    "review-gate.html",
    "status.html",
    "master-whitepaper.html",
    "master-keynote.html",
]

SPOKE_CORE_PAGES = [
    "index.html",
    "whitepaper.html",
    "deck.html",
    "playground.html",
    "quiz.html",
    "sources.html",
    "briefing.html",
    "cheatsheet.html",
]

REPOS = [
    {
        "num": "01",
        "repo": "frontier-signal-atlas",
        "label": "Research Atlas Hub",
        "role": "hub",
        "core_pages": HUB_CORE_PAGES,
        "core_pdfs": [
            "frontier-signal-atlas-master-whitepaper.pdf",
            "frontier-signal-atlas-master-keynote.pdf",
            "constellation-executive-handout.pdf",
        ],
        "expect_notebooklm": False,
    },
    {
        "num": "02",
        "repo": "ai-for-systems-unified-concepts-research",
        "label": "AI for Systems",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "ai-for-systems-unified-whitepaper.pdf",
            "ai-for-systems-unified-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "03",
        "repo": "oxford-aics-ai-cognition-society-concepts-research",
        "label": "AI, Cognition & Society",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "oxford-aics-ai-cognition-society-whitepaper.pdf",
            "oxford-aics-ai-cognition-society-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "04",
        "repo": "rl-first-principles",
        "label": "Reinforcement Learning",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "rl-first-principles-whitepaper.pdf",
            "rl-first-principles-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "05",
        "repo": "llm-architecture-and-reasoning-concepts-research",
        "label": "Language Models & Reasoning",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "llm-architecture-reasoning-whitepaper.pdf",
            "llm-architecture-reasoning-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "06",
        "repo": "mit-65940-efficient-ai-concepts-research",
        "label": "Efficient AI & Chips",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "mit-65940-efficient-ai-whitepaper.pdf",
            "mit-65940-efficient-ai-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "07",
        "repo": "agentic-engineering-and-harness-verification-concepts-research",
        "label": "Agent Harnesses & Safety",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "agentic-engineering-harnesses-whitepaper.pdf",
            "agentic-engineering-harnesses-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "08",
        "repo": "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
        "label": "AI for Biology & Drugs",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "ai-for-biology-virtual-cells-whitepaper.pdf",
            "ai-for-biology-virtual-cells-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "09",
        "repo": "upenn-cis6280-world-models-concepts-research",
        "label": "World Models & Video",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "upenn-cis6280-world-models-whitepaper.pdf",
            "upenn-cis6280-world-models-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "10",
        "repo": "ai-for-rd-40-startups",
        "label": "40 Science AI Startups",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES + ["directory.html"],
        "core_pdfs": [
            "ai-for-rd-40-startups-whitepaper.pdf",
            "ai-for-rd-40-startups-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "11",
        "repo": "robotics-manipulation-and-sim2real-concepts-research",
        "label": "Robotics & Sim-to-Real",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "robotics-manipulation-sim2real-whitepaper.pdf",
            "robotics-manipulation-sim2real-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "12",
        "repo": "ai-energy-cooling-and-grid-physics-concepts-research",
        "label": "AI Energy, Cooling & Grid",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "ai-energy-cooling-grid-whitepaper.pdf",
            "ai-energy-cooling-grid-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "13",
        "repo": "silicon-photonics-chiplets-and-ai-interconnects-concepts-research",
        "label": "Silicon Photonics & Chiplets",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "silicon-photonics-chiplets-whitepaper.pdf",
            "silicon-photonics-chiplets-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
    {
        "num": "14",
        "repo": "quantum-error-correction-and-fault-tolerant-computing-concepts-research",
        "label": "Quantum Error Correction",
        "role": "spoke",
        "core_pages": SPOKE_CORE_PAGES,
        "core_pdfs": [
            "quantum-error-correction-whitepaper.pdf",
            "quantum-error-correction-keynote.pdf",
        ],
        "expect_notebooklm": True,
    },
]

SITEMAP_KEY_PAGES = [
    ("index.html", "1.0", "weekly"),
    ("constellation.html", "0.95", "weekly"),
    ("paths.html", "0.95", "weekly"),
    ("wall-map.html", "0.90", "weekly"),
    ("compare.html", "0.90", "weekly"),
    ("flashcards.html", "0.90", "weekly"),
    ("glossary.html", "0.85", "weekly"),
    ("handout.html", "0.90", "weekly"),
    ("patents-explorer.html", "0.90", "weekly"),
    ("conference-kit.html", "0.85", "weekly"),
    ("review-gate.html", "0.85", "weekly"),
    ("status.html", "0.85", "daily"),
    ("master-whitepaper.html", "0.90", "weekly"),
    ("master-keynote.html", "0.90", "weekly"),
    ("labs.html", "0.80", "weekly"),
    ("learn.html", "0.80", "weekly"),
    ("papers.html", "0.80", "weekly"),
    ("fleet.html", "0.80", "weekly"),
    ("whitepapers.html", "0.80", "weekly"),
    ("decks.html", "0.80", "weekly"),
    ("world-models.html", "0.80", "weekly"),
    ("startup-landscape.html", "0.80", "weekly"),
    ("course-bridge.html", "0.75", "monthly"),
    ("matrix.html", "0.75", "monthly"),
]


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def fmt_bytes(size: int) -> str:
    if size >= 1_048_576:
        return f"{size / 1_048_576:.2f} MB"
    if size >= 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size} B"


def extract_visible_html_text(raw_html: str) -> str:
    cleaned = re.sub(
        r"<(script|style|svg|noscript)\b[^>]*>.*?</\1>",
        " ",
        raw_html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    cleaned = re.sub(r"https://mehtama1234\.github\.io/frontier-signal-atlas[^\s\"<>]*", " ", cleaned)
    cleaned = re.sub(r"<h[23][^>]*class=\"[^\"]*term[^\"]*\"[^>]*>.*?</h[23]>", " ", cleaned, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<!--.*?-->", " ", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    return html.unescape(cleaned)


def find_jargon_hits(text: str) -> list[str]:
    hits: list[str] = []
    for regex in JARGON_REGEXES:
        for match in regex.finditer(text):
            hits.append(match.group(0).lower())
    return hits


def scan_repo(spec: dict, include_status_check: bool = True) -> dict:
    repo = spec["repo"]
    repo_dir = ROOT / repo
    site_dir = repo_dir / "site"
    downloads_dir = site_dir / "downloads"
    live_base = f"{GITHUB_PAGES_BASE}/{repo}/"

    # 1. Canonical Markdown
    md_path = repo_dir / "content" / "first-principles-canonical.md"
    if md_path.exists():
        raw_bytes = md_path.read_bytes()
        sha256_full = hashlib.sha256(raw_bytes).hexdigest()
        raw_text = raw_bytes.decode("utf-8")
        chapters = len(re.findall(r"(?m)^##\s+", raw_text))
        body_lines = [
            line for line in raw_text.splitlines()
            if not line.startswith("> **Review Gate:**")
        ]
        md_hits = find_jargon_hits("\n".join(body_lines))
        md_exists = True
    else:
        sha256_full = "missing"
        chapters = 0
        md_hits = []
        md_exists = False

    # 2. Core HTML pages + rendered-HTML jargon check
    pages_report = []
    total_html_hits = 0
    missing_pages = []
    for fname in spec["core_pages"]:
        page_path = site_dir / fname
        url = live_base if fname == "index.html" else f"{live_base}{fname}"
        if fname == "status.html" and not include_status_check and not page_path.exists():
            pages_report.append(
                {
                    "file": fname,
                    "url": url,
                    "exists": True,
                    "bytes": 0,
                    "html_jargon_hits": 0,
                    "jargon_samples": [],
                }
            )
            continue
        if page_path.exists():
            page_bytes = page_path.stat().st_size
            vis_text = extract_visible_html_text(
                page_path.read_text(encoding="utf-8", errors="replace")
            )
            hits = find_jargon_hits(vis_text)
            total_html_hits += len(hits)
            pages_report.append(
                {
                    "file": fname,
                    "url": url,
                    "exists": True,
                    "bytes": page_bytes,
                    "html_jargon_hits": len(hits),
                    "jargon_samples": sorted(set(hits))[:8],
                }
            )
        else:
            missing_pages.append(fname)
            pages_report.append(
                {
                    "file": fname,
                    "url": url,
                    "exists": False,
                    "bytes": 0,
                    "html_jargon_hits": 0,
                    "jargon_samples": [],
                }
            )

    # 3. Core PDFs + extra PDFs in downloads/
    core_pdf_set = set(spec["core_pdfs"])
    core_pdfs_report = []
    missing_core_pdfs = []
    for pdf_name in spec["core_pdfs"]:
        pdf_path = downloads_dir / pdf_name
        exists = pdf_path.exists()
        size = pdf_path.stat().st_size if exists else 0
        if not exists:
            missing_core_pdfs.append(pdf_name)
        core_pdfs_report.append(
            {
                "filename": pdf_name,
                "url": f"{live_base}downloads/{pdf_name}",
                "exists": exists,
                "bytes": size,
            }
        )

    extra_pdfs_report = []
    if downloads_dir.exists():
        for pdf_path in sorted(downloads_dir.glob("*.pdf")):
            if pdf_path.name not in core_pdf_set:
                extra_pdfs_report.append(
                    {
                        "filename": pdf_path.name,
                        "url": f"{live_base}downloads/{pdf_path.name}",
                        "exists": True,
                        "bytes": pdf_path.stat().st_size,
                    }
                )

    # 4. NotebookLM audio-brief .txt scripts
    notebooklm_report = []
    if downloads_dir.exists():
        for txt_path in sorted(downloads_dir.glob("*-notebooklm-brief.txt")):
            notebooklm_report.append(
                {
                    "filename": txt_path.name,
                    "url": f"{live_base}downloads/{txt_path.name}",
                    "exists": True,
                    "bytes": txt_path.stat().st_size,
                }
            )

    notebooklm_ok = (len(notebooklm_report) >= 1) if spec["expect_notebooklm"] else True
    all_ok = (
        md_exists
        and len(md_hits) == 0
        and len(missing_pages) == 0
        and total_html_hits == 0
        and len(missing_core_pdfs) == 0
        and notebooklm_ok
    )

    return {
        "num": spec["num"],
        "repo": repo,
        "label": spec["label"],
        "role": spec["role"],
        "live_url": live_base,
        "canonical_md": {
            "path": "content/first-principles-canonical.md",
            "exists": md_exists,
            "chapters": chapters,
            "sha256": sha256_full,
            "sha12": sha256_full[:12],
            "jargon_hits": len(md_hits),
            "jargon_samples": sorted(set(md_hits))[:8],
        },
        "core_pages": pages_report,
        "core_pages_present": sum(1 for p in pages_report if p["exists"]),
        "core_pages_expected": len(spec["core_pages"]),
        "missing_pages": missing_pages,
        "html_jargon_hits": total_html_hits,
        "core_pdfs": core_pdfs_report,
        "core_pdfs_present": sum(1 for p in core_pdfs_report if p["exists"]),
        "core_pdfs_bytes": sum(p["bytes"] for p in core_pdfs_report),
        "extra_pdfs": extra_pdfs_report,
        "notebooklm_scripts": notebooklm_report,
        "notebooklm_expected": spec["expect_notebooklm"],
        "health_status": "pass" if all_ok else "attention",
    }


def build_summary(records: list[dict]) -> dict:
    total_chapters = sum(r["canonical_md"]["chapters"] for r in records)
    total_core_pdfs = sum(r["core_pdfs_present"] for r in records)
    total_extra_pdfs = sum(len(r["extra_pdfs"]) for r in records)
    total_pdf_bytes = sum(r["core_pdfs_bytes"] for r in records)
    total_nb_scripts = sum(len(r["notebooklm_scripts"]) for r in records)
    total_nb_bytes = sum(
        s["bytes"] for r in records for s in r["notebooklm_scripts"]
    )
    total_md_jargon = sum(r["canonical_md"]["jargon_hits"] for r in records)
    total_html_jargon = sum(r["html_jargon_hits"] for r in records)
    total_core_pages_present = sum(r["core_pages_present"] for r in records)
    total_core_pages_expected = sum(r["core_pages_expected"] for r in records)
    interactive_labs = sum(
        1
        for r in records
        if r["role"] == "spoke"
        and any(p["file"] == "playground.html" and p["exists"] for p in r["core_pages"])
    )
    mastery_checks = sum(
        1
        for r in records
        if r["role"] == "spoke"
        and any(p["file"] == "quiz.html" and p["exists"] for p in r["core_pages"])
    )

    return {
        "repositories": len(records),
        "repositories_passing": sum(1 for r in records if r["health_status"] == "pass"),
        "chapters": total_chapters,
        "core_pdfs": total_core_pdfs,
        "extra_pdfs": total_extra_pdfs,
        "core_pdfs_bytes": total_pdf_bytes,
        "interactive_labs": interactive_labs,
        "mastery_checks": mastery_checks,
        "audio_briefs": total_nb_scripts,
        "audio_briefs_bytes": total_nb_bytes,
        "startups_cataloged": 40,
        "patent_drafts_indexed": 24,
        "core_pages_present": total_core_pages_present,
        "core_pages_expected": total_core_pages_expected,
        "markdown_jargon_hits": total_md_jargon,
        "html_jargon_hits": total_html_jargon,
        "total_jargon_hits": total_md_jargon + total_html_jargon,
    }


def build_manifest(records: list[dict], summary: dict, scanned_iso: str) -> dict:
    return {
        "name": "Sense-to-Silicon Research Atlas",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "generated_at": scanned_iso,
        "hub_url": HUB_BASE_URL,
        "status_url": f"{HUB_BASE_URL}status.html",
        "sitemap_url": f"{HUB_BASE_URL}sitemap.xml",
        "summary": summary,
        "repositories": records,
    }


def build_status_html(records: list[dict], summary: dict, scanned_display: str) -> str:
    rows_html = []
    for r in records:
        md = r["canonical_md"]
        pdf_links = []
        for pdf in r["core_pdfs"]:
            if "handout" in pdf["filename"]:
                short_lbl = "Handout"
            elif "whitepaper" in pdf["filename"]:
                short_lbl = "Whitepaper"
            else:
                short_lbl = "Keynote"
            if pdf["exists"]:
                pdf_links.append(
                    f'<a class="dl-link s2s-num" href="{esc(pdf["url"])}" target="_blank" rel="noopener" '
                    f'title="{esc(pdf["filename"])} ({fmt_bytes(pdf["bytes"])})">{short_lbl} ({fmt_bytes(pdf["bytes"])})</a>'
                )
            else:
                pdf_links.append(f'<span class="miss-tag">{short_lbl} missing</span>')

        if r["notebooklm_scripts"]:
            nb = r["notebooklm_scripts"][0]
            nb_cell = (
                f'<a class="dl-link s2s-num" href="{esc(nb["url"])}" target="_blank" rel="noopener" '
                f'title="{esc(nb["filename"])}">Script ({fmt_bytes(nb["bytes"])})</a>'
            )
        elif not r["notebooklm_expected"]:
            nb_cell = '<span class="muted-tag">Hub index</span>'
        else:
            nb_cell = '<span class="miss-tag">Missing</span>'

        jargon_total = md["jargon_hits"] + r["html_jargon_hits"]
        jargon_cls = "badge badge--clean" if jargon_total == 0 else "badge badge--alert"
        jargon_txt = "0 hits" if jargon_total == 0 else f"{jargon_total} hits"

        status_cls = "badge badge--pass" if r["health_status"] == "pass" else "badge badge--alert"
        status_txt = "Verified" if r["health_status"] == "pass" else "Needs fix"

        pages_txt = f'{r["core_pages_present"]} / {r["core_pages_expected"]}'
        role_tag = "Hub" if r["role"] == "hub" else "Site"

        rows_html.append(
            f"""          <tr>
            <td class="col-num s2s-num">{esc(r["num"])}</td>
            <td class="col-site">
              <a class="site-link" href="{esc(r["live_url"])}" target="_blank" rel="noopener">{esc(r["label"])}</a>
              <span class="role-pill">{role_tag}</span>
            </td>
            <td class="s2s-num">{md["chapters"]}</td>
            <td><span class="sha-chip s2s-num" title="Full SHA-256: {esc(md["sha256"])}">{esc(md["sha12"])}</span></td>
            <td class="s2s-num">{pages_txt}</td>
            <td class="col-pdfs">{" ".join(pdf_links)}</td>
            <td>{nb_cell}</td>
            <td><span class="{jargon_cls} s2s-num">{jargon_txt}</span></td>
            <td><span class="{status_cls}">{status_txt}</span></td>
          </tr>"""
        )

    rows_joined = "\n".join(rows_html)
    total_mb = fmt_bytes(summary["core_pdfs_bytes"])
    nb_kb = fmt_bytes(summary["audio_briefs_bytes"])

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>System Health &amp; Coverage Ledger · Sense-to-Silicon Research Atlas</title>
  <link rel="icon" type="image/svg+xml" href="favicon.svg">
  <link rel="manifest" href="manifest.webmanifest">
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}

    :root {{
      --page:#f4ede1;
      --paper:#fbf8f2;
      --sand:#ece4d5;
      --line:#dccfba;
      --ink:#211a16;
      --muted:#54493f;
      --espresso:#3a2e26;
      --rust:#9b4019;
      --crema:#e3b98f;
      --rust-tint:rgba(155,64,25,0.10);
    }}

    * {{ box-sizing:border-box; }}
    html, body {{
      margin:0;
      padding:0;
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      line-height:1.56;
      overflow-x:hidden;
    }}

    /* Top bar */
    .topbar {{
      background:var(--espresso);
      color:var(--page);
      min-height:52px;
      padding:10px 20px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 18px;
    }}
    .topbar__brand {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.05rem;
      color:var(--paper);
      text-decoration:none;
      white-space:nowrap;
    }}
    .topbar nav {{
      display:flex;
      flex-wrap:wrap;
      gap:8px 16px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
    }}
    .topbar nav a {{
      color:var(--crema);
      text-decoration:none;
      padding:2px 0;
    }}
    .topbar nav a:hover {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:4px;
    }}
    .topbar nav a.active {{
      color:var(--paper);
      border-bottom:2px solid var(--rust);
    }}

    .wrap {{
      max-width:1200px;
      margin:0 auto;
      padding:24px 20px 64px;
    }}

    /* Status Banner */
    .status-banner {{
      background:var(--espresso);
      color:var(--paper);
      border-radius:8px;
      border-left:5px solid var(--rust);
      padding:18px 22px;
      margin-bottom:20px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:14px 20px;
    }}
    .banner-flags {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
      align-items:center;
    }}
    .flag-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      padding:4px 10px;
      border-radius:4px;
      background:rgba(251,248,242,0.10);
      border:1px solid rgba(227,185,143,0.45);
      color:var(--crema);
    }}
    .flag-pill--rust {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
      font-weight:500;
    }}
    .banner-actions {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
      align-items:center;
    }}
    .btn {{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      min-height:38px;
      padding:6px 14px;
      border-radius:5px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      text-decoration:none;
      border:1px solid var(--line);
      background:var(--page);
      color:var(--ink);
      cursor:pointer;
      transition:border-color 140ms ease, background 140ms ease, color 140ms ease;
    }}
    .btn:hover {{
      border-color:var(--rust);
      color:var(--rust);
    }}
    .btn--crema {{
      background:var(--crema);
      border-color:var(--crema);
      color:var(--ink);
      font-weight:600;
    }}
    .btn--crema:hover {{
      background:var(--paper);
      border-color:var(--paper);
      color:var(--ink);
    }}
    .btn--ghost-light {{
      background:transparent;
      border-color:rgba(227,185,143,0.55);
      color:var(--paper);
    }}
    .btn--ghost-light:hover {{
      background:rgba(251,248,242,0.12);
      border-color:var(--paper);
      color:var(--paper);
    }}

    /* Hero & KPI Strip */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:24px 26px;
      margin-bottom:24px;
    }}
    .eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      letter-spacing:0.09em;
      text-transform:uppercase;
      color:var(--rust);
      font-weight:600;
      margin:0 0 8px;
    }}
    h1 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.6rem,3.1vw,2.3rem);
      line-height:1.16;
      margin:0 0 10px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:1rem;
      color:var(--muted);
      max-width:78ch;
      margin:0 0 20px;
    }}
    .kpi-grid {{
      display:grid;
      grid-template-columns:repeat(9,minmax(0,1fr));
      gap:8px;
    }}
    .kpi-card {{
      background:var(--sand);
      border:1px solid var(--line);
      border-radius:6px;
      padding:11px 10px;
    }}
    @media (max-width:1040px) {{
      .kpi-grid {{ grid-template-columns:repeat(3,minmax(0,1fr)); }}
    }}
    @media (max-width:520px) {{
      .kpi-grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
    }}
    .kpi-card--accent {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--paper);
    }}
    .kpi-card__val {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.55rem;
      line-height:1.1;
      color:var(--ink);
    }}
    .kpi-card--accent .kpi-card__val {{
      color:var(--crema);
    }}
    .kpi-card__lbl {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--muted);
      margin-top:5px;
    }}
    .kpi-card--accent .kpi-card__lbl {{
      color:var(--paper);
      opacity:0.86;
    }}

    /* Section Head */
    .sec-head {{
      display:flex;
      flex-wrap:wrap;
      align-items:baseline;
      justify-content:space-between;
      gap:8px 16px;
      margin:0 0 12px;
    }}
    .sec-head h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.42rem;
      margin:0;
      color:var(--ink);
    }}
    .sec-head__note {{
      font-size:0.88rem;
      color:var(--muted);
      margin:0;
    }}

    /* Health Matrix Table */
    .ledger-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px;
      margin-bottom:24px;
    }}
    .table-wrap {{
      width:100%;
      overflow-x:auto;
      -webkit-overflow-scrolling:touch;
      border:1px solid var(--line);
      border-radius:6px;
      background:var(--paper);
    }}
    table.health-table {{
      width:100%;
      min-width:820px;
      border-collapse:collapse;
      font-size:0.86rem;
    }}
    table.health-table thead th {{
      background:var(--espresso);
      color:var(--crema);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      font-weight:500;
      letter-spacing:0.05em;
      text-transform:uppercase;
      text-align:left;
      padding:10px 9px;
      white-space:nowrap;
      border-bottom:2px solid var(--rust);
    }}
    table.health-table tbody td {{
      padding:9px 9px;
      border-bottom:1px solid var(--line);
      vertical-align:middle;
      color:var(--ink);
    }}
    table.health-table tbody tr:last-child td {{
      border-bottom:none;
    }}
    table.health-table tbody tr:nth-child(even) {{
      background:var(--page);
    }}
    table.health-table tbody tr:hover {{
      background:var(--sand);
    }}
    .col-num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-weight:600;
      color:var(--rust);
      width:38px;
    }}
    .col-site {{
      min-width:175px;
    }}
    .site-link {{
      font-family:'Fraunces',Georgia,serif;
      font-size:0.98rem;
      color:var(--ink);
      text-decoration:none;
      border-bottom:1px solid var(--line);
    }}
    .site-link:hover {{
      color:var(--rust);
      border-bottom-color:var(--rust);
    }}
    .role-pill {{
      display:inline-block;
      margin-left:6px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.65rem;
      text-transform:uppercase;
      letter-spacing:0.05em;
      padding:2px 6px;
      border-radius:3px;
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--muted);
      vertical-align:middle;
    }}
    .sha-chip {{
      display:inline-block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      padding:3px 7px;
      border-radius:4px;
      background:var(--espresso);
      color:var(--crema);
      cursor:help;
      white-space:nowrap;
    }}
    .col-pdfs {{
      display:flex;
      flex-direction:column;
      align-items:flex-start;
      gap:4px;
      min-width:165px;
    }}
    .dl-link {{
      display:inline-block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      padding:3px 7px;
      border-radius:4px;
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--ink);
      text-decoration:none;
      white-space:nowrap;
    }}
    .dl-link:hover {{
      border-color:var(--rust);
      color:var(--rust);
      background:var(--paper);
    }}
    .muted-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      color:var(--muted);
    }}
    .miss-tag {{
      display:inline-block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      padding:3px 7px;
      border-radius:4px;
      background:var(--rust-tint);
      border:1px solid var(--rust);
      color:var(--rust);
      font-weight:600;
    }}
    .badge {{
      display:inline-block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      padding:3px 8px;
      border-radius:999px;
      white-space:nowrap;
    }}
    .badge--clean {{
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--espresso);
    }}
    .badge--pass {{
      background:var(--espresso);
      border:1px solid var(--espresso);
      color:var(--crema);
      font-weight:500;
    }}
    .badge--alert {{
      background:var(--rust);
      border:1px solid var(--rust);
      color:var(--paper);
      font-weight:600;
    }}

    /* Endpoints Strip */
    .endpoints-grid {{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(260px,1fr));
      gap:14px;
    }}
    .ep-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:16px 18px;
      display:flex;
      flex-direction:column;
      gap:8px;
    }}
    .ep-card h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.1rem;
      margin:0;
      color:var(--ink);
    }}
    .ep-card p {{
      margin:0;
      font-size:0.9rem;
      color:var(--muted);
    }}
    .ep-card .btn {{
      align-self:flex-start;
      margin-top:4px;
    }}

    /* Quiet Source Tracking Footer */
    .site-footer {{
      background:var(--espresso);
      color:var(--crema);
      padding:18px 24px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px 16px;
    }}
    .site-footer a {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:3px;
    }}

    @media (max-width:600px) {{
      .wrap {{ padding:16px 12px 48px; }}
      .status-banner {{ padding:15px 14px; }}
      .hero {{ padding:18px 16px; }}
      .ledger-card {{ padding:14px 12px; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · System Status</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">14-Site Explorer</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="compare.html">Compare</a>
      <a href="patents-explorer.html">Patents</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="master-keynote.html">Keynote Deck</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="review-gate.html">Review Gate</a>
      <a href="status.html" class="active">Status</a>
      <a href="fleet.html">Course Hub</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="status-banner" aria-label="Release status and machine-readable exports">
      <div class="banner-flags">
        <span class="flag-pill flag-pill--rust">review_status: "draft_awaiting_meaning_review"</span>
        <span class="flag-pill">claims_allowed: false</span>
        <span class="flag-pill s2s-num">Scanned: {esc(scanned_display)}</span>
      </div>
      <div class="banner-actions">
        <a class="btn btn--crema" href="downloads/constellation-manifest.json" download>Download Constellation Manifest (JSON)</a>
        <a class="btn btn--ghost-light" href="sitemap.xml">View Sitemap XML</a>
      </div>
    </section>

    <section class="hero" aria-labelledby="status-title">
      <p class="eyebrow">Sense-to-Silicon Live Coverage Ledger · Verified Directly From Disk</p>
      <h1 id="status-title">System Health &amp; Coverage Ledger</h1>
      <p class="hero__lede">Every file fingerprint, chapter count, core page check, print copy size, audio brief script, and plain-English wording audit below is measured directly across all {summary["repositories"]} Sense-to-Silicon repositories on disk.</p>
      <div class="kpi-grid" role="list" aria-label="Constellation coverage totals">
        <div class="kpi-card" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["repositories"]}</div>
          <div class="kpi-card__lbl">Repos</div>
        </div>
        <div class="kpi-card" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["chapters"]}</div>
          <div class="kpi-card__lbl">Chapters</div>
        </div>
        <div class="kpi-card" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["core_pdfs"]}</div>
          <div class="kpi-card__lbl">Print PDFs</div>
        </div>
        <div class="kpi-card" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["interactive_labs"]}</div>
          <div class="kpi-card__lbl">Interactive Labs</div>
        </div>
        <div class="kpi-card" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["mastery_checks"]}</div>
          <div class="kpi-card__lbl">Mastery Checks</div>
        </div>
        <div class="kpi-card" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["audio_briefs"]}</div>
          <div class="kpi-card__lbl">Audio Briefs</div>
        </div>
        <div class="kpi-card" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["startups_cataloged"]}</div>
          <div class="kpi-card__lbl">Startups</div>
        </div>
        <div class="kpi-card" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["patent_drafts_indexed"]}</div>
          <div class="kpi-card__lbl">Patent Drafts</div>
        </div>
        <div class="kpi-card kpi-card--accent" role="listitem">
          <div class="kpi-card__val s2s-num">{summary["total_jargon_hits"]}</div>
          <div class="kpi-card__lbl">Jargon Hits</div>
        </div>
      </div>
    </section>

    <section class="ledger-card" aria-labelledby="matrix-title">
      <div class="sec-head">
        <h2 id="matrix-title">{summary["repositories"]}-Repository Health Matrix</h2>
        <p class="sec-head__note s2s-num">{summary["core_pages_present"]} / {summary["core_pages_expected"]} core pages · {summary["core_pdfs"]} core PDFs ({total_mb}) · {summary["audio_briefs"]} audio scripts ({nb_kb})</p>
      </div>
      <div class="table-wrap" role="region" aria-label="{summary["repositories"]}-repository health matrix" tabindex="0">
        <table class="health-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Site</th>
              <th>Ch.</th>
              <th>SHA-256</th>
              <th>Pages</th>
              <th>Print PDFs</th>
              <th>Audio Brief</th>
              <th>Jargon</th>
              <th>Health</th>
            </tr>
          </thead>
          <tbody>
{rows_joined}
          </tbody>
        </table>
      </div>
    </section>

    <section aria-labelledby="exports-title">
      <div class="sec-head">
        <h2 id="exports-title">Machine-Readable Index &amp; Verification Links</h2>
        <p class="sec-head__note">Static files regenerated together by the Constellation Sentinel script.</p>
      </div>
      <div class="endpoints-grid">
        <article class="ep-card">
          <h3>Constellation Manifest (JSON)</h3>
          <p>Complete catalog of all {summary["repositories"]} sites, live page addresses, SHA-256 fingerprints, chapter tallies, PDF byte sizes, and audio brief download links.</p>
          <a class="btn" href="downloads/constellation-manifest.json" download>Download JSON Manifest</a>
        </article>
        <article class="ep-card">
          <h3>Search Engine Sitemap &amp; Rules</h3>
          <p>Valid XML sitemap listing all primary Research Atlas pages alongside a standard crawler rules file for clean indexing.</p>
          <div class="banner-actions">
            <a class="btn" href="sitemap.xml">Open sitemap.xml</a>
            <a class="btn" href="robots.txt">Open robots.txt</a>
          </div>
        </article>
        <article class="ep-card">
          <h3>Human Meaning-Review Gate</h3>
          <p>Inspect each site, check primary sources and plain-English wording, and export a timestamped local sign-off record.</p>
          <a class="btn" href="review-gate.html">Open Review Gate</a>
        </article>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>Quiet Source Tracking · {summary["repositories_passing"]} / {summary["repositories"]} sites verified on disk · {summary["total_jargon_hits"]} jargon hits across Markdown and rendered HTML</span>
    <span><a href="index.html">Themes</a> · <a href="patents-explorer.html">Patents</a> · <a href="review-gate.html">Review Gate</a> · <a href="downloads/constellation-manifest.json">Manifest JSON</a></span>
  </footer>
</body>
</html>
"""


def build_sitemap_xml(today_iso: str) -> str:
    urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for fname, priority, changefreq in SITEMAP_KEY_PAGES:
        if not (HUB_SITE / fname).exists():
            continue
        loc_url = HUB_BASE_URL if fname == "index.html" else f"{HUB_BASE_URL}{fname}"
        url_el = ET.SubElement(urlset, "url")
        ET.SubElement(url_el, "loc").text = loc_url
        ET.SubElement(url_el, "lastmod").text = today_iso
        ET.SubElement(url_el, "changefreq").text = changefreq
        ET.SubElement(url_el, "priority").text = priority

    ET.indent(urlset, space="  ")
    xml_bytes = ET.tostring(urlset, encoding="utf-8", xml_declaration=True)
    return xml_bytes.decode("utf-8") + "\n"


def build_robots_txt() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {HUB_BASE_URL}sitemap.xml\n"
    )


def main() -> int:
    now = datetime.now(timezone.utc)
    scanned_iso = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    scanned_display = now.strftime("%Y-%m-%d %H:%M UTC")
    today_iso = now.strftime("%Y-%m-%d")

    # Pass 1: Scan all 10 repos (status.html may not exist yet)
    records = [scan_repo(spec, include_status_check=False) for spec in REPOS]
    summary = build_summary(records)

    # Write status.html first so Pass 2 audits the actual rendered status.html on disk
    STATUS_OUT.write_text(
        build_status_html(records, summary, scanned_display),
        encoding="utf-8",
    )

    # Pass 2: Re-scan hub with status.html on disk to verify 0 jargon & exact byte size
    records[0] = scan_repo(REPOS[0], include_status_check=True)
    summary = build_summary(records)

    # Rewrite status.html if counts changed (keeps totals exact)
    STATUS_OUT.write_text(
        build_status_html(records, summary, scanned_display),
        encoding="utf-8",
    )

    # Final verification pass on status.html itself
    records[0] = scan_repo(REPOS[0], include_status_check=True)
    summary = build_summary(records)

    # Write manifest JSON
    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)
    manifest = build_manifest(records, summary, scanned_iso)
    MANIFEST_OUT.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Write sitemap.xml and robots.txt
    sitemap_xml = build_sitemap_xml(today_iso)
    # Validate XML well-formedness
    ET.fromstring(sitemap_xml.encode("utf-8"))
    SITEMAP_OUT.write_text(sitemap_xml, encoding="utf-8")
    ROBOTS_OUT.write_text(build_robots_txt(), encoding="utf-8")

    # Print summary table
    print("=== CONSTELLATION SENTINEL SUMMARY ===")
    for r in records:
        md = r["canonical_md"]
        print(
            f"{r['num']} | {r['label']:28s} | ch={md['chapters']:2d} | sha={md['sha12']} "
            f"| pages={r['core_pages_present']}/{r['core_pages_expected']} "
            f"| pdfs={r['core_pdfs_present']}/{len(r['core_pdfs'])} ({fmt_bytes(r['core_pdfs_bytes']):>8s}) "
            f"| nb={len(r['notebooklm_scripts'])} "
            f"| jargon(md={md['jargon_hits']},html={r['html_jargon_hits']}) "
            f"| {r['health_status'].upper()}"
        )
    print(
        f"\nTOTALS: {summary['repositories_passing']}/{summary['repositories']} repos passing | "
        f"{summary['chapters']} chapters | {summary['core_pdfs']} core PDFs (+{summary['extra_pdfs']} extra) | "
        f"{summary['interactive_labs']} labs | {summary['mastery_checks']} quizzes | "
        f"{summary['audio_briefs']} audio briefs | "
        f"{summary['core_pages_present']}/{summary['core_pages_expected']} core pages | "
        f"{summary['markdown_jargon_hits']} md jargon | {summary['html_jargon_hits']} html jargon"
    )
    print(f"WROTE: {STATUS_OUT}")
    print(f"WROTE: {MANIFEST_OUT}")
    print(f"WROTE: {SITEMAP_OUT}")
    print(f"WROTE: {ROBOTS_OUT}")

    if summary["repositories_passing"] != summary["repositories"] or summary["total_jargon_hits"] > 0:
        for r in records:
            if r["health_status"] != "pass":
                print(f"FAIL: {r['repo']} -> missing_pages={r['missing_pages']} md_jargon={r['canonical_md']['jargon_samples']}")
                for p in r["core_pages"]:
                    if p["html_jargon_hits"] > 0:
                        print(f"  HTML JARGON in {r['repo']}/{p['file']}: {p['jargon_samples']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
