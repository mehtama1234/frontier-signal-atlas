#!/usr/bin/env python3
"""Distributable Stage Exporter (JSON + Standalone HTML + Editable PPTX + Optional PDF).

Reads all bespoke Zero-Background Stage Editions in ``docs/stage/*.md`` (excluding
``INDEX.md``), parses them into a deterministic JSON index, and emits distributable,
zero-CDN-dependency artifacts into both:
  - ``platform/frontend/public/stage/`` (served directly by Next.js)
  - ``site/stage/`` (static distribution pack)

Also writes:
  - ``platform/frontend/src/data/stage-editions.json``
  - ``platform/frontend/public/stage/manifest.json``
  - ``site/stage/manifest.json``

Usage:
  python3 scripts/export_stage_distribution.py
  python3 scripts/export_stage_distribution.py --with-pdfs
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import stage_visuals  # noqa: E402

STAGE_DOCS_DIR = ROOT / "docs" / "stage"
FRONTEND_DATA_OUT = ROOT / "platform" / "frontend" / "src" / "data" / "stage-editions.json"
PUBLIC_STAGE_DIR = ROOT / "platform" / "frontend" / "public" / "stage"
SITE_STAGE_DIR = ROOT / "site" / "stage"
HOUSE_KIT_FONTS_DIR = ROOT / "site" / "house-kit" / "fonts"
HOUSE_KIT_FONT_FILES = (
    "source-serif-4-latin-wght-normal.woff2",
    "source-serif-4-latin-wght-italic.woff2",
)

SHA256_RE = re.compile(r"\b[a-f0-9]{64}\b")
TOPIC_NUM_RE = re.compile(r"^(?:topic|whitepaper)-(\d{2})-")
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)
SPEAKER_NOTES_RE = re.compile(r"<!--\s*Speaker Notes:\s*(.*?)\s*-->", re.DOTALL | re.IGNORECASE)
VISUAL_CUE_RE = re.compile(r"^\*?Visual Cue:\s*(.*?)\*?$", re.IGNORECASE)
VISUAL_PLATE_RE = re.compile(r"^\*?Visual\s+Plate:\s*([a-z0-9_]+)\*?$", re.IGNORECASE)

HORIZON_HEADING_RE = re.compile(
    r"(3\s*[\-–—to]+\s*5\s*year|next\s+3|horizon|outlook|trajectory|roadmap|future\s+of|where\s+this\s+goes)",
    re.IGNORECASE,
)
COMMERCIAL_HEADING_RE = re.compile(
    r"(commercial|opportunit|market|business|monetiz|enterprise|startup|product|economics|buyer|deploy)",
    re.IGNORECASE,
)

FUNDAMENTAL_LIMITS = (
    "waiting_or_movement",
    "information",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
)

# Deterministic ZIP timestamp for reproducible .pptx builds
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)

# 16:9 Widescreen EMU dimensions (13.333 in x 7.5 in)
SLIDE_WIDTH_EMU = 12192000
SLIDE_HEIGHT_EMU = 6858000


def slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return cleaned or "section"


def strip_md_inline(text: str) -> str:
    """Convert inline markdown formatting to clean plain text (for titles/PPTX)."""
    out = re.sub(r"`([^`]+)`", r"\1", text)
    out = re.sub(r"\*\*([^*]+)\*\*", r"\1", out)
    out = re.sub(r"\*([^*]+)\*", r"\1", out)
    out = re.sub(r"__([^_]+)__", r"\1", out)
    out = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", out)
    return re.sub(r"\s+", " ", out).strip()


def render_inline_html(text: str) -> str:
    """Render safe inline markdown (bold, italic, inline code, links) to HTML."""
    # Escape HTML first
    escaped = html.escape(text, quote=True)
    # Inline code
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    # Bold
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    # Italic
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    # Links [label](url) - allow only http/https/relative
    def _link(m: re.Match[str]) -> str:
        label, href = m.group(1), m.group(2)
        if href.startswith(("http://", "https://", "/", "#")):
            return f'<a href="{href}" rel="noopener noreferrer">{label}</a>'
        return label

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link, escaped)
    return escaped


def render_markdown_blocks_html(md_text: str) -> str:
    """Deterministic zero-dependency Markdown -> HTML block renderer."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            inner = "<br/>".join(render_inline_html(line) for line in bq_lines if line)
            out.append(f'<blockquote class="sd-quote">{inner}</blockquote>')
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|?$", lines[i + 1].strip()):
            table_lines: list[str] = []
            while i < n and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            if len(table_lines) >= 2:
                headers = [c.strip() for c in table_lines[0].strip("|").split("|")]
                rows = [
                    [c.strip() for c in row.strip("|").split("|")]
                    for row in table_lines[2:]
                ]
                thead = "".join(f"<th>{render_inline_html(h)}</th>" for h in headers)
                tbody = "".join(
                    "<tr>" + "".join(f"<td>{render_inline_html(c)}</td>" for c in r) + "</tr>"
                    for r in rows
                )
                out.append(
                    f'<div class="sd-table-wrap"><table class="sd-table">'
                    f"<thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>"
                )
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^[-*+]\s+", lines[i].strip()):
                item_text = re.sub(r"^[-*+]\s+", "", lines[i].strip())
                items.append(f"<li>{render_inline_html(item_text)}</li>")
                i += 1
            out.append(f'<ul class="sd-list">{"".join(items)}</ul>')
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append(f"<li>{render_inline_html(item_text)}</li>")
                i += 1
            out.append(f'<ol class="sd-olist">{"".join(items)}</ol>')
            continue

        # Headings inside body (#### or ### if unsplit)
        h_match = re.match(r"^(#{2,5})\s+(.*)$", stripped)
        if h_match:
            level = min(5, len(h_match.group(1)))
            text = h_match.group(2).strip()
            out.append(f'<h{level} id="{slugify(strip_md_inline(text))}">{render_inline_html(text)}</h{level}>')
            i += 1
            continue

        # Paragraph
        para_lines: list[str] = []
        while (
            i < n
            and lines[i].strip()
            and lines[i].strip() != "---"
            and not lines[i].strip().startswith(("#", ">", "|"))
            and not re.match(r"^[-*+]\s+", lines[i].strip())
            and not re.match(r"^\d+\.\s+", lines[i].strip())
        ):
            para_lines.append(lines[i].strip())
            i += 1
        if para_lines:
            out.append(f"<p>{render_inline_html(' '.join(para_lines))}</p>")

    return "\n".join(out)


def parse_frontmatter(raw_text: str) -> tuple[dict[str, str], str]:
    """Extract optional YAML-like Marp frontmatter."""
    m = FRONTMATTER_RE.match(raw_text)
    if not m:
        return {}, raw_text
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    return meta, raw_text[m.end():]


def classify_document(filename: str, frontmatter: dict[str, str]) -> str:
    lower = filename.lower()
    if lower.startswith("whitepaper-") or "-whitepaper" in lower:
        return "whitepaper"
    if (
        frontmatter.get("marp", "").lower() == "true"
        or lower.startswith("topic-")
        or "keynote" in lower
        or "pitch-deck" in lower
        or "deck" in lower
    ):
        return "keynote"
    return "whitepaper"


def detect_primary_limit(text: str) -> str:
    lower = text.lower()
    counts: dict[str, int] = {}
    for limit in FUNDAMENTAL_LIMITS:
        counts[limit] = lower.count(limit)
    best = max(FUNDAMENTAL_LIMITS, key=lambda k: counts[k])
    if counts[best] > 0:
        return best
    # Fallback heuristics from plain-language keywords
    keyword_map = [
        ("waiting_or_movement", ["bandwidth", "memory wire", "hbm", "roofline", "latency"]),
        ("information", ["quantiz", "rounding", "entropy", "information"]),
        ("feedback_or_delay", ["feedback", "delay", "drift", "control loop"]),
        ("sample_support", ["sample support", "rare case", "out-of-distribution"]),
        ("boundary_constraint", ["boundary", "safety wall", "sram", "permission lock"]),
        ("incentive_or_proxy_gap", ["proxy", "reward hacking", "score gap", "verifier"]),
    ]
    for limit, words in keyword_map:
        if any(w in lower for w in words):
            return limit
    return "waiting_or_movement"


def extract_review_gate(frontmatter: dict[str, str], body: str) -> tuple[str, bool]:
    review_status = frontmatter.get("review_status", "")
    if not review_status:
        m = re.search(r"review_status:\s*([a-zA-Z0-9_\-]+)", body)
        review_status = m.group(1) if m else "draft_awaiting_meaning_review"

    claims_raw = frontmatter.get("claims_allowed", "")
    if not claims_raw:
        m2 = re.search(r"claims_allowed:\s*(true|false)", body, re.IGNORECASE)
        claims_raw = m2.group(1) if m2 else "false"
    claims_allowed = claims_raw.strip().lower() == "true"
    return review_status, claims_allowed


def parse_markdown_table(lines: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for idx, line in enumerate(lines):
        if idx == 1 and re.match(r"^\|[\s:\-|]+\|?$", line.strip()):
            continue
        cells = [strip_md_inline(c.strip()) for c in line.strip().strip("|").split("|")]
        if cells:
            rows.append(cells)
    return rows


def parse_keynote_slides(body: str, topic_slug: str = "") -> tuple[str, str, list[dict[str, Any]]]:
    """Parse Marp slide deck markdown into structured slide objects with visual plates."""
    raw_chunks = re.split(r"(?m)^\s*---\s*$", body.strip())
    slides: list[dict[str, Any]] = []
    doc_title = ""
    doc_subtitle = ""

    for chunk in raw_chunks:
        chunk_stripped = chunk.strip()
        if not chunk_stripped:
            continue

        notes_matches = SPEAKER_NOTES_RE.findall(chunk_stripped)
        speaker_notes = " ".join(re.sub(r"\s+", " ", n).strip() for n in notes_matches).strip()
        clean_chunk = SPEAKER_NOTES_RE.sub("", chunk_stripped).strip()

        title = ""
        subtitle = ""
        bullets: list[str] = []
        visual_cue = ""
        visual_plate_tag = ""
        table_lines: list[str] = []
        body_paragraphs: list[str] = []

        for line in clean_chunk.splitlines():
            s = line.strip()
            if not s:
                continue
            if s.startswith("# ") and not title:
                title = strip_md_inline(s[2:].strip())
                continue
            if s.startswith("## ") and not subtitle:
                subtitle = strip_md_inline(s[3:].strip())
                continue
            vp_match = VISUAL_PLATE_RE.match(s)
            if vp_match:
                visual_plate_tag = vp_match.group(1).strip().lower()
                continue
            vc_match = VISUAL_CUE_RE.match(s)
            if vc_match:
                visual_cue = strip_md_inline(vc_match.group(1))
                continue
            if s.startswith("|"):
                table_lines.append(s)
                continue
            if re.match(r"^[-*+]\s+", s):
                bullets.append(re.sub(r"^[-*+]\s+", "", s).strip())
                continue
            if re.match(r"^\d+\.\s+", s):
                bullets.append(re.sub(r"^\d+\.\s+", "", s).strip())
                continue
            body_paragraphs.append(s)

        table = parse_markdown_table(table_lines) if len(table_lines) >= 2 else []
        if not bullets and body_paragraphs and not table:
            bullets = body_paragraphs

        if not doc_title and title:
            doc_title = title
        if not doc_subtitle and subtitle:
            doc_subtitle = subtitle

        slide_title = title or f"Slide {len(slides) + 1}"
        cue_for_infer = f"Visual Plate: {visual_plate_tag} {visual_cue}".strip() if visual_plate_tag else visual_cue
        slide_text_blob = " ".join([subtitle, *bullets, *body_paragraphs, speaker_notes])
        plate_id = stage_visuals.infer_plate_id(
            slide_title=slide_title,
            slide_text=slide_text_blob,
            topic_slug=topic_slug,
            visual_cue=cue_for_infer,
        )
        plate_meta = stage_visuals.get_plate_meta(plate_id)
        visual_caption = visual_cue or plate_meta["title"]

        slides.append(
            {
                "index": len(slides) + 1,
                "title": slide_title,
                "subtitle": subtitle,
                "bullets": bullets,
                "table": table,
                "visualCue": visual_cue,
                "visualPlateId": plate_id,
                "visualCaption": visual_caption,
                "speakerNotes": speaker_notes,
            }
        )

    return doc_title, doc_subtitle, slides


def parse_whitepaper_sections(body: str) -> tuple[str, str, list[dict[str, Any]]]:
    """Parse long-form whitepaper markdown into structured sections & subsections."""
    lines = body.splitlines()
    doc_title = ""
    doc_subtitle = ""
    start_idx = 0

    for idx, line in enumerate(lines):
        s = line.strip()
        if s.startswith("# ") and not doc_title:
            doc_title = strip_md_inline(s[2:].strip())
            start_idx = idx + 1
            continue
        if doc_title and s.startswith("## ") and not doc_subtitle and idx <= start_idx + 2:
            # First H2 immediately below H1 is the subtitle
            doc_subtitle = strip_md_inline(s[3:].strip())
            start_idx = idx + 1
            break
        if doc_title and s.startswith("## "):
            break

    remaining = "\n".join(lines[start_idx:])
    # Split on top-level H2 headings
    h2_pattern = re.compile(r"(?m)^##\s+(.+)$")
    matches = list(h2_pattern.finditer(remaining))

    sections: list[dict[str, Any]] = []
    for idx, m in enumerate(matches):
        heading = strip_md_inline(m.group(1).strip())
        sec_start = m.end()
        sec_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(remaining)
        sec_raw = remaining[sec_start:sec_end].strip()
        # Strip trailing horizontal rules
        sec_raw = re.sub(r"\n---\s*$", "", sec_raw).strip()

        # Split subsections by H3
        h3_pattern = re.compile(r"(?m)^###\s+(.+)$")
        h3_matches = list(h3_pattern.finditer(sec_raw))
        subsections: list[dict[str, Any]] = []

        if h3_matches:
            intro_body = sec_raw[: h3_matches[0].start()].strip()
            for j, hm in enumerate(h3_matches):
                sub_heading = strip_md_inline(hm.group(1).strip())
                sub_start = hm.end()
                sub_end = h3_matches[j + 1].start() if j + 1 < len(h3_matches) else len(sec_raw)
                sub_body = sec_raw[sub_start:sub_end].strip()
                subsections.append(
                    {
                        "id": slugify(sub_heading),
                        "heading": sub_heading,
                        "body": sub_body,
                    }
                )
        else:
            intro_body = sec_raw

        combined_headings = heading + " " + " ".join(sub["heading"] for sub in subsections)
        combined_text = combined_headings + "\n" + intro_body + "\n" + "\n".join(sub["body"] for sub in subsections)

        has_horizon = bool(
            HORIZON_HEADING_RE.search(combined_headings)
            or re.search(r"next\s+3\s*[\-–—to]+\s*5\s*years|3\s*[\-–—]\s*5\s*year", combined_text, re.IGNORECASE)
        )
        has_commercial = bool(
            COMMERCIAL_HEADING_RE.search(combined_headings)
            or re.search(r"commercial\s+opportunit", combined_text, re.IGNORECASE)
        )

        sections.append(
            {
                "id": slugify(heading),
                "heading": heading,
                "body": intro_body,
                "subsections": subsections,
                "hasHorizon": has_horizon,
                "hasCommercial": has_commercial,
            }
        )

    return doc_title, doc_subtitle, sections


def parse_stage_file(md_path: Path) -> dict[str, Any]:
    raw = md_path.read_text(encoding="utf-8")
    frontmatter, body = parse_frontmatter(raw)
    kind = classify_document(md_path.name, frontmatter)
    slug = md_path.stem
    topic_match = TOPIC_NUM_RE.match(md_path.name)
    topic_number = topic_match.group(1) if topic_match else None
    review_status, claims_allowed = extract_review_gate(frontmatter, body)
    evidence_pins = sorted(set(SHA256_RE.findall(raw)))
    word_count = len(re.findall(r"\b\w+\b", raw))
    primary_limit = detect_primary_limit(raw)

    if kind == "keynote":
        title, subtitle, slides = parse_keynote_slides(body, topic_slug=slug)
        sections: list[dict[str, Any]] = []
        section_plates: list[str] = []
        html_url = f"/stage/decks/{slug}.html"
        pptx_url: str | None = f"/stage/pptx/{slug}.pptx"
        edition_plate_id = (
            slides[0]["visualPlateId"]
            if slides
            else stage_visuals.infer_plate_id(title or slug, subtitle, slug)
        )
    else:
        title, subtitle, sections = parse_whitepaper_sections(body)
        slides = []
        html_url = f"/stage/whitepapers/{slug}.html"
        pptx_url = None
        section_plates = stage_visuals.get_whitepaper_plates(slug, raw)
        edition_plate_id = section_plates[0] if section_plates else "architecture_two_plane"

    return {
        "slug": slug,
        "kind": kind,
        "title": title or slug.replace("-", " ").title(),
        "subtitle": subtitle or "A Zero-Background, First-Principles Stage Edition",
        "topicNumber": topic_number,
        "primaryLimit": primary_limit,
        "visualPlateId": edition_plate_id,
        "sectionPlates": section_plates,
        "reviewStatus": review_status,
        "claimsAllowed": claims_allowed,
        "sections": sections,
        "slides": slides,
        "evidencePins": evidence_pins,
        "sourceFile": f"docs/stage/{md_path.name}",
        "wordCount": word_count,
        "htmlUrl": html_url,
        "pptxUrl": pptx_url,
    }


# ---------------------------------------------------------------------------
# Standalone 16:9 Editorial HTML Slide Deck Generator (Zero CDN)
# ---------------------------------------------------------------------------

HEADER_SVG_MARK = (
    '<svg width="26" height="26" viewBox="0 0 28 28" fill="none" aria-hidden="true">'
    '<polygon points="14,2 25,8.5 25,19.5 14,26 3,19.5 3,8.5" stroke="#9b4019" stroke-width="1.6" fill="#fbf8f2"/>'
    '<polygon points="14,6 21,10 14,14 7,10" fill="#fbf8f2" stroke="#211a16" stroke-width="0.9"/>'
    '<polygon points="7,10 14,14 14,22 7,18" fill="#ebe3d6" stroke="#211a16" stroke-width="0.9"/>'
    '<polygon points="21,10 14,14 14,22 21,18" fill="#ddd3c4" stroke="#211a16" stroke-width="0.9"/>'
    "</svg>"
)


def _deck_category_label(slug: str) -> str:
    lower = slug.lower()
    if "pitch-deck" in lower or "investor" in lower:
        return "Briefing"
    if "startup" in lower or "patent" in lower:
        return "Industry Report"
    return "Keynote"


def render_standalone_deck_html(edition: dict[str, Any]) -> str:
    title_esc = html.escape(edition["title"])
    subtitle_esc = html.escape(edition["subtitle"])
    slug = edition["slug"]
    slides = edition["slides"]
    total = len(slides)
    category_label = _deck_category_label(slug)
    draft_footer = (
        "Draft awaiting human review · claims_allowed: false"
        if not edition["claimsAllowed"]
        else "Reviewed · claims_allowed: true"
    )

    slide_sections: list[str] = []
    for idx, sl in enumerate(slides):
        is_cover = idx == 0
        plate_id = sl.get("visualPlateId") or edition.get("visualPlateId") or "architecture_two_plane"
        plate_meta = stage_visuals.get_plate_meta(plate_id)
        plate_svg = stage_visuals.get_plate_svg(plate_id)
        icon_svg = stage_visuals.get_vertical_icon_svg(plate_id)
        caption_text = sl.get("visualCaption") or plate_meta["title"]

        bullets_html = ""
        if sl["bullets"]:
            items = "".join(f'<li class="bullet-card">{render_inline_html(b)}</li>' for b in sl["bullets"])
            bullets_html = f'<ul class="slide-bullets">{items}</ul>'

        table_html = ""
        if sl.get("table"):
            trows = sl["table"]
            thead = "".join(f"<th>{html.escape(c)}</th>" for c in trows[0])
            tbody = "".join(
                "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>"
                for r in trows[1:]
            )
            table_html = f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>'

        notes_html = html.escape(sl.get("speakerNotes") or "No speaker notes for this slide.")
        sub_html = f'<p class="slide-subtitle">{html.escape(sl["subtitle"])}</p>' if sl.get("subtitle") else ""
        cover_cls = " slide-cover" if is_cover else ""
        active_cls = " active" if idx == 0 else ""

        plate_viewport = (
            f'<div class="plate-viewport">'
            f'  <div class="plate-chrome">'
            f'    <span class="plate-cat">{html.escape(plate_meta["category"].upper())}</span>'
            f'    <span class="plate-metric">{html.escape(plate_meta["metric"])}</span>'
            f"  </div>"
            f'  <div class="plate-svg-wrap">{plate_svg}</div>'
            f'  <div class="plate-caption">{html.escape(caption_text)}</div>'
            f"</div>"
        )

        if is_cover:
            body_inner = (
                f'<div class="cover-grid">'
                f'  <div class="cover-left">'
                f'    <div class="cover-kicker-row">{icon_svg}<span class="cover-kicker">{html.escape(category_label)}</span></div>'
                f'    <h1 class="slide-title">{html.escape(sl["title"])}</h1>'
                f'    <div class="title-rule" aria-hidden="true"></div>'
                f"    {sub_html}"
                f"    {bullets_html}"
                f"  </div>"
                f'  <div class="cover-right">'
                f"    {plate_viewport}"
                f"  </div>"
                f"</div>"
            )
        else:
            body_inner = (
                f'<div class="stage-grid">'
                f'  <div class="stage-left">'
                f'    <div class="title-row">{icon_svg}<h1 class="slide-title">{html.escape(sl["title"])}</h1></div>'
                f'    <div class="title-rule" aria-hidden="true"></div>'
                f"    {sub_html}"
                f"    {bullets_html}"
                f"    {table_html}"
                f"  </div>"
                f'  <div class="stage-right">'
                f"    {plate_viewport}"
                f"  </div>"
                f"</div>"
            )

        slide_sections.append(
            f'<section class="slide{cover_cls}{active_cls}" data-index="{idx}" data-plate="{html.escape(plate_id)}" data-notes="{notes_html}">'
            f'  <header class="slide-header">'
            f'    <div class="brand">{HEADER_SVG_MARK}<span>Frontier Signal Atlas</span></div>'
            f'    <div class="header-meta">'
            f'      <span class="slide-num">{idx + 1} / {total}</span>'
            f"    </div>"
            f"  </header>"
            f'  <div class="slide-body">'
            f"    {body_inner}"
            f"  </div>"
            f'  <footer class="slide-footer">'
            f'    <span>{html.escape(draft_footer)}</span>'
            f'    <span>{html.escape(category_label)} · {idx + 1} / {total}</span>'
            f"  </footer>"
            f"</section>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title_esc} — Frontier Signal Atlas</title>
  <meta name="description" content="{subtitle_esc}" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{title_esc}" />
  <meta property="og:description" content="{subtitle_esc}" />
  <meta property="og:site_name" content="Frontier Signal Atlas" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title_esc}" />
  <meta name="twitter:description" content="{subtitle_esc}" />
  <style>
    @font-face {{
      font-family: "Source Serif 4";
      font-style: normal;
      font-weight: 200 900;
      font-display: swap;
      src: url("../fonts/source-serif-4-latin-wght-normal.woff2") format("woff2");
    }}
    @font-face {{
      font-family: "Source Serif 4";
      font-style: italic;
      font-weight: 200 900;
      font-display: swap;
      src: url("../fonts/source-serif-4-latin-wght-italic.woff2") format("woff2");
    }}
    :root {{
      --paper: #f4ede1;
      --card: #fbf8f2;
      --sand: #ece3d3;
      --espresso: #2a1f19;
      --ink: #211a16;
      --mute: #54493f;
      --quiet: #6b5f54;
      --line: #dccfba;
      --line-strong: #b9a98f;
      --rust: #9b4019;
      --rust-wash: #f6e9dc;
      --on-dark: #f4ede1;
      --face-top: #fbf8f2;
      --face-left: #ebe3d6;
      --face-right: #ddd3c4;
      --crema-light: #e3b98f;
      --shadow-sheet: 0 1px 0 rgba(42,31,25,.05), 0 24px 48px -26px rgba(42,31,25,.38);
      --font-display: "Source Serif 4", "Iowan Old Style", Charter, Georgia, serif;
      --font-read: "Source Serif 4", "Iowan Old Style", Charter, Georgia, serif;
      --font-ui: Inter, "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif;
      --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-ui);
      font-variant-numeric: tabular-nums;
      height: 100%;
    }}
    .deck-shell {{
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 18px 24px 72px;
      gap: 14px;
    }}
    .stage-wrap {{
      width: min(1260px, 96vw);
      aspect-ratio: 16 / 9;
      position: relative;
      border-radius: 12px;
      overflow: hidden;
      border: 1px solid var(--line);
      box-shadow: var(--shadow-sheet);
      background: var(--card);
    }}
    .slide {{
      display: none;
      width: 100%;
      height: 100%;
      padding: 24px 40px 18px;
      background: var(--card);
      color: var(--ink);
      border-top: 4px solid var(--rust);
      flex-direction: column;
      justify-content: space-between;
    }}
    .slide.active {{ display: flex; }}
    .slide.slide-cover {{
      background: var(--espresso);
      color: var(--on-dark);
      border-top: 4px solid var(--rust);
    }}
    .slide-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--line);
    }}
    .slide-cover .slide-header {{
      border-bottom-color: rgba(227, 185, 143, 0.28);
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.12em;
      color: var(--espresso);
      text-transform: uppercase;
    }}
    .slide-cover .brand {{ color: var(--crema-light); }}
    .header-meta {{ display: flex; align-items: center; gap: 10px; }}
    .gate-badge {{
      font-family: var(--font-mono);
      font-size: 10.5px;
      padding: 3px 9px;
      border-radius: 999px;
      background: var(--rust-wash);
      border: 1px solid var(--rust);
      color: var(--rust);
      font-weight: 600;
    }}
    .slide-cover .gate-badge {{
      background: rgba(155, 64, 25, 0.32);
      border-color: var(--crema-light);
      color: var(--on-dark);
    }}
    .slide-num {{
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 12px;
      color: var(--quiet);
    }}
    .slide-cover .slide-num {{ color: var(--line-strong); }}
    .slide-body {{
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: center;
      padding: 16px 0 12px;
      overflow: hidden;
    }}
    .stage-grid, .cover-grid {{
      display: grid;
      grid-template-columns: 53% 47%;
      gap: 28px;
      align-items: center;
      height: 100%;
    }}
    .stage-left, .cover-left {{
      display: flex;
      flex-direction: column;
      gap: 10px;
      min-width: 0;
      max-height: 100%;
      overflow: hidden;
      padding-top: 6px;
    }}
    .stage-right, .cover-right {{
      display: flex;
      align-items: center;
      justify-content: center;
      min-width: 0;
      height: 100%;
    }}
    .title-row, .cover-kicker-row {{
      display: flex;
      align-items: center;
      gap: 11px;
    }}
    .title-row svg, .cover-kicker-row svg {{ flex-shrink: 0; }}
    .cover-kicker {{
      font-family: var(--font-mono);
      font-size: 10.5px;
      font-weight: 700;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: var(--crema-light);
    }}
    .slide-title {{
      margin: 0;
      padding-top: 2px;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: clamp(22px, 2.25vw, 31px);
      line-height: 1.16;
      letter-spacing: -0.02em;
      color: var(--ink);
    }}
    .slide-cover .slide-title {{
      font-size: clamp(26px, 2.8vw, 40px);
      line-height: 1.12;
      color: var(--on-dark);
      margin-top: 4px;
    }}
    .title-rule {{
      width: 48px;
      height: 2px;
      background: var(--rust);
      margin: 2px 0 4px;
      flex-shrink: 0;
    }}
    .slide-subtitle {{
      margin: 0;
      font-size: clamp(13px, 1.2vw, 15.5px);
      color: var(--mute);
      font-weight: 500;
      line-height: 1.42;
    }}
    .slide-cover .slide-subtitle {{ color: var(--crema-light); }}
    .cover-pills {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin: 2px 0;
    }}
    .metric-pill {{
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 10.5px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
    }}
    .pill-crema {{ background: rgba(227, 185, 143, 0.18); border: 1px solid var(--crema-light); color: var(--on-dark); }}
    .pill-latte {{ background: rgba(236, 227, 211, 0.14); border: 1px solid var(--line-strong); color: var(--on-dark); }}
    .pill-rust {{ background: var(--rust); border: 1px solid var(--crema-light); color: var(--card); }}
    .slide-bullets {{
      margin: 4px 0 0;
      padding: 0;
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0;
      font-size: clamp(12.5px, 1.1vw, 15px);
      line-height: 1.48;
      color: var(--ink);
    }}
    .bullet-card {{
      position: relative;
      background: transparent;
      border: none;
      border-bottom: 1px solid var(--line);
      border-radius: 0;
      padding: 8px 4px 9px 16px;
    }}
    .bullet-card::before {{
      content: "";
      position: absolute;
      left: 0;
      top: 15px;
      width: 5px;
      height: 5px;
      border-radius: 1px;
      background: var(--rust);
    }}
    .bullet-card:last-child {{
      border-bottom: none;
    }}
    .slide-cover .bullet-card {{
      background: transparent;
      border-bottom: 1px solid rgba(227, 185, 143, 0.24);
      color: var(--on-dark);
    }}
    .slide-cover .bullet-card::before {{
      background: var(--crema-light);
    }}
    .slide-cover .bullet-card:last-child {{
      border-bottom: none;
    }}
    .slide-bullets li strong {{ color: var(--ink); }}
    .slide-cover .slide-bullets li strong {{ color: var(--card); }}
    .slide-bullets code, table code {{
      font-family: var(--font-mono);
      font-size: 0.88em;
      background: var(--paper);
      border: 1px solid var(--line-strong);
      padding: 1px 5px;
      border-radius: 4px;
      color: var(--espresso);
    }}
    .slide-cover .slide-bullets code {{
      background: rgba(33, 26, 22, 0.7);
      border-color: var(--line-strong);
      color: var(--crema-light);
    }}
    .plate-viewport {{
      width: 100%;
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 12px 14px;
      box-shadow: var(--shadow-sheet);
      display: flex;
      flex-direction: column;
      gap: 9px;
    }}
    .slide-cover .plate-viewport {{
      background: var(--card);
      border-color: var(--line-strong);
      box-shadow: var(--shadow-sheet);
    }}
    .plate-chrome {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      padding-bottom: 6px;
      border-bottom: 1px solid var(--line);
    }}
    .plate-cat {{
      font-family: var(--font-mono);
      font-size: 9.5px;
      font-weight: 700;
      letter-spacing: 0.1em;
      color: var(--mute);
    }}
    .plate-metric {{
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 9.5px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--rust-wash);
      border: 1px solid var(--rust);
      color: var(--rust);
    }}
    .plate-svg-wrap {{
      width: 100%;
      border-radius: 6px;
      overflow: hidden;
      background: var(--card);
    }}
    .plate-svg-wrap svg {{
      display: block;
      width: 100%;
      height: auto;
    }}
    .plate-caption {{
      font-size: 11px;
      font-style: italic;
      line-height: 1.4;
      color: var(--quiet);
      border-top: 1px solid var(--line);
      padding-top: 7px;
    }}
    .table-wrap {{ overflow-x: auto; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 11.5px;
      font-variant-numeric: tabular-nums;
    }}
    th, td {{
      padding: 6px 8px;
      border-bottom: 1px solid var(--line);
      text-align: left;
    }}
    th {{
      color: var(--espresso);
      font-size: 10px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      background: var(--sand);
    }}
    .slide-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 10px;
      color: var(--quiet);
      padding-top: 8px;
      border-top: 1px solid var(--line);
    }}
    .slide-cover .slide-footer {{
      color: var(--line-strong);
      border-top-color: rgba(227, 185, 143, 0.28);
    }}
    .progress-track {{
      position: fixed;
      top: 0; left: 0; right: 0;
      height: 3px;
      background: var(--line);
      z-index: 30;
    }}
    .progress-fill {{
      height: 100%;
      background: var(--rust);
      width: 0%;
      transition: width 0.2s ease;
    }}
    .controls {{
      position: fixed;
      bottom: 14px;
      left: 50%;
      transform: translateX(-50%);
      display: flex;
      align-items: center;
      gap: 8px;
      background: var(--espresso);
      border: 1px solid var(--quiet);
      padding: 8px 14px;
      border-radius: 999px;
      z-index: 30;
      box-shadow: var(--shadow-sheet);
    }}
    .controls button {{
      background: var(--card);
      color: var(--ink);
      border: 1px solid var(--line-strong);
      border-radius: 999px;
      padding: 6px 13px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }}
    .controls button:hover {{ border-color: var(--rust); color: var(--rust); }}
    .notes-drawer {{
      width: min(1260px, 96vw);
      background: var(--card);
      border: 1px solid var(--line-strong);
      border-radius: 10px;
      padding: 14px 18px;
      font-size: 13.5px;
      line-height: 1.55;
      color: var(--ink);
      display: none;
    }}
    .notes-drawer.open {{ display: block; }}
    .notes-label {{
      font-family: var(--font-mono);
      font-size: 10px;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--rust);
      margin-bottom: 4px;
      font-weight: 700;
    }}
    @media print {{
      @page {{ size: 13.333in 7.5in; margin: 0; }}
      html, body {{ background: var(--paper) !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
      .progress-track, .controls, .notes-drawer {{ display: none !important; }}
      .deck-shell {{ padding: 0; display: block; }}
      .stage-wrap {{ width: 13.333in; height: auto; aspect-ratio: auto; border: none; border-radius: 0; box-shadow: none; overflow: visible; }}
      .slide {{
        display: flex !important;
        width: 13.333in;
        height: 7.5in;
        page-break-after: always;
        break-after: page;
      }}
      .slide:last-child {{ page-break-after: auto; break-after: auto; }}
    }}
  </style>
</head>
<body>
  <div class="progress-track"><div class="progress-fill" id="progressFill"></div></div>
  <main class="deck-shell">
    <div class="stage-wrap" id="stage" data-slug="{html.escape(slug)}">
      {"".join(slide_sections)}
    </div>
    <aside class="notes-drawer" id="notesDrawer" aria-live="polite">
      <div class="notes-label">Speaker Notes</div>
      <div id="notesText"></div>
    </aside>
  </main>
  <nav class="controls" aria-label="Slide navigation">
    <button type="button" id="prevBtn">← Prev</button>
    <span id="counter" style="font-family:ui-monospace,monospace;font-size:12px;color:#E3B98F;padding:0 6px;">1 / {total}</span>
    <button type="button" id="nextBtn">Next →</button>
    <button type="button" id="notesBtn">Notes (N)</button>
    <button type="button" onclick="window.print()">Print 16:9 PDF</button>
  </nav>
  <script>
    (function() {{
      const slides = Array.from(document.querySelectorAll('.slide'));
      const counter = document.getElementById('counter');
      const fill = document.getElementById('progressFill');
      const notesDrawer = document.getElementById('notesDrawer');
      const notesText = document.getElementById('notesText');
      let idx = 0;
      let touchStartX = null;

      function show(nextIdx) {{
        idx = Math.max(0, Math.min(slides.length - 1, nextIdx));
        slides.forEach((s, i) => s.classList.toggle('active', i === idx));
        counter.textContent = (idx + 1) + ' / ' + slides.length;
        fill.style.width = (((idx + 1) / Math.max(1, slides.length)) * 100) + '%';
        notesText.textContent = slides[idx]?.getAttribute('data-notes') || '';
      }}

      document.getElementById('prevBtn').addEventListener('click', () => show(idx - 1));
      document.getElementById('nextBtn').addEventListener('click', () => show(idx + 1));
      document.getElementById('notesBtn').addEventListener('click', () => notesDrawer.classList.toggle('open'));

      document.addEventListener('keydown', (e) => {{
        if (e.key === 'ArrowRight' || e.key === ' ') {{ e.preventDefault(); show(idx + 1); }}
        else if (e.key === 'ArrowLeft') {{ e.preventDefault(); show(idx - 1); }}
        else if (e.key === 'Home') {{ e.preventDefault(); show(0); }}
        else if (e.key === 'End') {{ e.preventDefault(); show(slides.length - 1); }}
        else if (e.key.toLowerCase() === 'n') {{ notesDrawer.classList.toggle('open'); }}
      }});

      const stage = document.getElementById('stage');
      stage.addEventListener('touchstart', (e) => {{ touchStartX = e.changedTouches[0].clientX; }}, {{ passive: true }});
      stage.addEventListener('touchend', (e) => {{
        if (touchStartX === null) return;
        const dx = e.changedTouches[0].clientX - touchStartX;
        if (Math.abs(dx) > 40) show(dx < 0 ? idx + 1 : idx - 1);
        touchStartX = null;
      }}, {{ passive: true }});

      show(0);
    }})();
  </script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Standalone Editorial HTML Whitepaper Generator (Zero CDN)
# ---------------------------------------------------------------------------

def _render_wp_plate_figure(plate_id: str, figure_label: str, figure_num: int = 1) -> str:
    meta = stage_visuals.get_plate_meta(plate_id)
    svg = stage_visuals.get_plate_svg(plate_id)
    return (
        f'<figure class="wp-plate-figure" data-plate="{html.escape(plate_id)}">'
        f'  <div class="wp-plate-head">'
        f'    <span class="wp-plate-kicker">{html.escape(figure_label)} · {html.escape(meta["category"].upper())}</span>'
        f'    <span class="wp-plate-metric">{html.escape(meta["metric"])}</span>'
        f"  </div>"
        f'  <div class="wp-plate-svg">{svg}</div>'
        f'  <figcaption>Figure {figure_num} — {html.escape(meta["title"])}. {html.escape(meta["summary"])}</figcaption>'
        f"</figure>"
    )


def render_standalone_whitepaper_html(edition: dict[str, Any]) -> str:
    title_esc = html.escape(edition["title"])
    subtitle_esc = html.escape(edition["subtitle"])
    draft_footer = (
        "Draft awaiting human review · claims_allowed: false"
        if not edition["claimsAllowed"]
        else "Reviewed · claims_allowed: true"
    )
    pin_count = len(edition["evidencePins"])
    section_plates: list[str] = list(edition.get("sectionPlates") or [])
    if len(section_plates) < 3:
        fallback_text = f"{edition.get('title', '')} {edition.get('subtitle', '')} " + " ".join(
            s.get("heading", "") for s in edition.get("sections", [])
        )
        section_plates = stage_visuals.get_whitepaper_plates(edition["slug"], fallback_text)

    hero_plate_id = section_plates[0]
    extra_plates = section_plates[1:]
    extra_labels = [
        "FIGURE 2 · MECHANISM & PLAIN-MATH VISUAL PLATE",
        "FIGURE 3 · ECONOMICS & HORIZON VISUAL PLATE",
        "FIGURE 4 · COMMERCIAL & VALUE-STACK VISUAL PLATE",
    ]

    sections = edition["sections"]
    n_secs = len(sections)
    # Schedule extra figures evenly across sections so every whitepaper is richly illustrated
    insert_before_idx: dict[int, tuple[str, str, int]] = {}
    if extra_plates and n_secs > 0:
        for p_idx, pid in enumerate(extra_plates):
            fig_num = p_idx + 2
            lbl = extra_labels[p_idx] if p_idx < len(extra_labels) else f"FIGURE {fig_num} · VISUAL PLATE"
            target_sec = min(n_secs - 1, max(1, round((p_idx + 1) * n_secs / (len(extra_plates) + 1))))
            while target_sec in insert_before_idx and target_sec < n_secs - 1:
                target_sec += 1
            insert_before_idx[target_sec] = (pid, lbl, fig_num)

    toc_items: list[str] = []
    section_blocks: list[str] = [
        _render_wp_plate_figure(hero_plate_id, "FIGURE 1 · EXECUTIVE VISUAL PLATE", figure_num=1)
    ]
    emitted_plates = {hero_plate_id}

    for s_idx, sec in enumerate(sections):
        if s_idx in insert_before_idx:
            pid, lbl, fig_num = insert_before_idx[s_idx]
            section_blocks.append(_render_wp_plate_figure(pid, lbl, figure_num=fig_num))
            emitted_plates.add(pid)

        sec_id = html.escape(sec["id"])
        sec_head = html.escape(sec["heading"])
        badges = []
        if sec.get("hasHorizon"):
            badges.append('<span class="pill pill-espresso">3–5 Yr Horizon</span>')
        if sec.get("hasCommercial"):
            badges.append('<span class="pill pill-rust">Commercial</span>')
        badge_str = "".join(badges)

        toc_items.append(f'<li><a href="#{sec_id}">{sec_head}</a></li>')

        body_html = render_markdown_blocks_html(sec["body"]) if sec["body"] else ""
        sub_blocks: list[str] = []
        for sub in sec.get("subsections", []):
            sub_id = html.escape(sub["id"])
            sub_head = html.escape(sub["heading"])
            sub_body_html = render_markdown_blocks_html(sub["body"])
            sub_blocks.append(
                f'<div class="wp-sub" id="{sub_id}">'
                f"  <h3>{sub_head}</h3>"
                f"  {sub_body_html}"
                f"</div>"
            )

        section_blocks.append(
            f'<section class="wp-section" id="{sec_id}">'
            f'  <div class="sec-head-row"><h2>{sec_head}</h2><div class="sec-pills">{badge_str}</div></div>'
            f"  {body_html}"
            f'  {"".join(sub_blocks)}'
            f"</section>"
        )

    # Emit any remaining scheduled plates at the end if section count was small
    for p_idx, pid in enumerate(extra_plates):
        if pid not in emitted_plates:
            fig_num = p_idx + 2
            lbl = extra_labels[p_idx] if p_idx < len(extra_labels) else f"FIGURE {fig_num} · VISUAL PLATE"
            section_blocks.append(_render_wp_plate_figure(pid, lbl, figure_num=fig_num))
            emitted_plates.add(pid)

    pins_html = ""
    if edition["evidencePins"]:
        pin_lis = "".join(f"<li><code>{p}</code></li>" for p in edition["evidencePins"])
        pins_html = (
            f'<section class="wp-section" id="evidence-pins">'
            f"  <h2>SHA-256 Evidence Pin Ledger ({pin_count})</h2>"
            f'  <ul class="pin-list">{pin_lis}</ul>'
            f"</section>"
        )
        toc_items.append('<li><a href="#evidence-pins">SHA-256 Evidence Pins</a></li>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title_esc} — Frontier Signal Atlas Whitepaper</title>
  <meta name="description" content="{subtitle_esc}" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{title_esc}" />
  <meta property="og:description" content="{subtitle_esc}" />
  <meta property="og:site_name" content="Frontier Signal Atlas" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title_esc}" />
  <meta name="twitter:description" content="{subtitle_esc}" />
  <style>
    @font-face {{
      font-family: "Source Serif 4";
      font-style: normal;
      font-weight: 200 900;
      font-display: swap;
      src: url("../fonts/source-serif-4-latin-wght-normal.woff2") format("woff2");
    }}
    @font-face {{
      font-family: "Source Serif 4";
      font-style: italic;
      font-weight: 200 900;
      font-display: swap;
      src: url("../fonts/source-serif-4-latin-wght-italic.woff2") format("woff2");
    }}
    :root {{
      --paper: #f4ede1;
      --card: #fbf8f2;
      --sand: #ece3d3;
      --espresso: #2a1f19;
      --ink: #211a16;
      --mute: #54493f;
      --quiet: #6b5f54;
      --line: #dccfba;
      --line-strong: #b9a98f;
      --rust: #9b4019;
      --rust-wash: #f6e9dc;
      --on-dark: #f4ede1;
      --face-top: #fbf8f2;
      --face-left: #ebe3d6;
      --face-right: #ddd3c4;
      --crema-light: #e3b98f;
      --shadow-sheet: 0 1px 0 rgba(42,31,25,.05), 0 24px 48px -26px rgba(42,31,25,.38);
      --font-display: "Source Serif 4", "Iowan Old Style", Charter, Georgia, serif;
      --font-read: "Source Serif 4", "Iowan Old Style", Charter, Georgia, serif;
      --font-ui: Inter, "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif;
      --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-read);
      font-variant-numeric: tabular-nums;
      line-height: 1.7;
    }}
    .read-progress {{
      position: fixed; top: 0; left: 0; right: 0; height: 3px;
      background: var(--line); z-index: 40;
    }}
    .read-progress-bar {{
      height: 100%; width: 0%;
      background: var(--rust);
    }}
    .hero {{
      border-bottom: 3px solid var(--rust);
      background: var(--espresso);
      color: var(--on-dark);
      padding: 44px 24px 36px;
    }}
    .hero-inner {{ max-width: 1120px; margin: 0 auto; }}
    .brand-row {{
      display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px;
      margin-bottom: 22px;
    }}
    .brand {{
      display: flex; align-items: center; gap: 10px;
      font-family: var(--font-ui);
      font-size: 11px; font-weight: 700; letter-spacing: 0.12em; color: var(--crema-light); text-transform: uppercase;
    }}
    .hero-actions {{ display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }}
    .gate-badge {{
      font-family: var(--font-mono); font-size: 11px; padding: 4px 10px; border-radius: 999px;
      background: rgba(155, 64, 25, 0.32); border: 1px solid var(--crema-light); color: var(--on-dark);
    }}
    .print-btn {{
      font-family: var(--font-ui);
      background: var(--rust); color: var(--card); border: 1px solid var(--crema-light); border-radius: 6px;
      padding: 6px 13px; font-size: 12px; font-weight: 700; cursor: pointer;
    }}
    .hero-rule {{
      width: 48px;
      height: 2px;
      background: var(--rust);
      margin-bottom: 14px;
    }}
    .hero h1 {{
      margin: 0 0 10px;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: clamp(28px, 3.6vw, 44px);
      line-height: 1.14;
      color: var(--on-dark);
      letter-spacing: -0.02em;
      max-width: 26ch;
    }}
    .hero-sub {{ margin: 0 0 14px; font-family: var(--font-ui); font-size: 17px; color: var(--crema-light); max-width: 68ch; line-height: 1.5; }}
    .hero-meta {{
      display: flex; flex-wrap: wrap; gap: 16px;
      font-family: var(--font-mono); font-variant-numeric: tabular-nums; font-size: 12px; color: var(--line-strong);
    }}
    .layout {{
      max-width: 1120px; margin: 0 auto; padding: 36px 24px 76px;
      display: grid; grid-template-columns: 240px minmax(0, 1fr); gap: 40px; align-items: start;
    }}
    .toc {{
      position: sticky; top: 24px;
      font-family: var(--font-ui);
      background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 18px;
      box-shadow: var(--shadow-sheet);
    }}
    .toc-title {{
      font-family: var(--font-mono);
      font-size: 11px; text-transform: uppercase; letter-spacing: 0.1em; color: var(--rust);
      font-weight: 700; margin: 0 0 12px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--line);
    }}
    .toc ul {{ list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }}
    .toc a {{ color: var(--mute); text-decoration: none; font-size: 13px; line-height: 1.38; display: block; }}
    .toc a:hover {{ color: var(--rust); }}
    .content {{ min-width: 0; display: flex; flex-direction: column; gap: 30px; }}
    .wp-section {{
      background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 28px 32px;
      box-shadow: var(--shadow-sheet);
    }}
    .wp-section p, .wp-section .sd-list, .wp-section .sd-olist, .wp-section .sd-quote {{
      max-width: 68ch;
    }}
    .sec-head-row {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
      border-bottom: 1px solid var(--line); padding-bottom: 12px; margin-bottom: 16px;
    }}
    .wp-section h2 {{
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 24px;
      line-height: 1.22;
      letter-spacing: -0.015em;
      color: var(--ink);
    }}
    .wp-sub {{
      margin-top: 22px;
      padding-top: 16px;
      border-top: 1px solid var(--line);
    }}
    .wp-sub h3 {{
      margin: 0 0 10px;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 18.5px;
      line-height: 1.28;
      color: var(--espresso);
    }}
    .sec-pills {{ display: flex; gap: 6px; }}
    .pill {{
      font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
    }}
    .pill-espresso {{ background: var(--sand); color: var(--espresso); border: 1px solid var(--line-strong); }}
    .pill-rust {{ background: var(--rust-wash); color: var(--rust); border: 1px solid var(--rust); }}
    .sd-list, .sd-olist {{ padding-left: 22px; margin: 12px 0; }}
    .sd-list li, .sd-olist li {{ margin-bottom: 8px; }}
    .sd-quote {{
      margin: 14px 0; padding: 13px 18px; border-left: 3px solid var(--rust);
      background: var(--sand); border-radius: 0 8px 8px 0; color: var(--ink);
    }}
    .sd-table-wrap {{ overflow-x: auto; margin: 16px 0; }}
    .sd-table {{ width: 100%; border-collapse: collapse; font-family: var(--font-ui); font-size: 14px; font-variant-numeric: tabular-nums; }}
    .sd-table th, .sd-table td {{ padding: 8px 10px; border-bottom: 1px solid var(--line); text-align: left; }}
    .sd-table th {{ color: var(--espresso); font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; background: var(--sand); }}
    code {{
      font-family: var(--font-mono);
      font-size: 0.88em; background: var(--sand);
      border: 1px solid var(--line); padding: 1px 5px; border-radius: 4px; color: var(--espresso);
    }}
    .pin-list {{ list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 6px; }}
    .wp-plate-figure {{
      margin: 6px 0;
      background: var(--card);
      border: 1px solid var(--line);
      border-top: 2px solid var(--rust);
      border-radius: 10px;
      padding: 20px 24px;
      box-shadow: var(--shadow-sheet);
    }}
    .wp-plate-head {{
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
      padding-bottom: 10px;
      margin-bottom: 14px;
      border-bottom: 1px solid var(--line);
    }}
    .wp-plate-kicker {{
      font-family: var(--font-mono);
      font-size: 10.5px; font-weight: 700; letter-spacing: 0.1em; color: var(--espresso);
    }}
    .wp-plate-metric {{
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 10.5px; font-weight: 700; padding: 2px 9px; border-radius: 999px;
      background: var(--rust-wash); border: 1px solid var(--rust); color: var(--rust);
    }}
    .wp-plate-svg svg {{ display: block; width: 100%; height: auto; border-radius: 6px; }}
    .wp-plate-figure figcaption {{
      margin-top: 14px;
      padding-top: 10px;
      border-top: 1px solid var(--line);
      font-family: var(--font-ui);
      font-size: 13px;
      font-style: italic;
      color: var(--quiet);
      line-height: 1.5;
      max-width: 68ch;
    }}
    .wp-footer {{
      max-width: 1120px; margin: 0 auto; padding: 18px 24px 36px;
      border-top: 1px solid var(--line);
      font-family: var(--font-mono);
      font-size: 11px; color: var(--quiet);
    }}
    @media (max-width: 840px) {{
      .layout {{ grid-template-columns: 1fr; }}
      .toc {{ position: static; }}
    }}
    @media print {{
      @page {{ size: Letter portrait; margin: 0.55in; }}
      body {{ background: #fbf8f2; color: #211a16; font-size: 10.5pt; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
      .read-progress, .toc, .print-btn {{ display: none !important; }}
      .hero {{ background: #2a1f19; color: #f4ede1; border-bottom: 3px solid #9b4019; padding: 18px 20px; }}
      .hero h1 {{ color: #f4ede1; }}
      .hero-sub {{ color: #e3b98f; }}
      .layout {{ display: block; padding: 16px 0; }}
      .wp-section {{ background: #fbf8f2; border: 1px solid #dccfba; box-shadow: none; margin-bottom: 14px; }}
      .wp-plate-figure, .wp-sub {{ break-inside: avoid; page-break-inside: avoid; }}
      .wp-plate-figure {{ box-shadow: none; margin: 14px 0; }}
      .wp-section h2, .wp-sub h3 {{ color: #211a16; break-after: avoid; page-break-after: avoid; }}
      code {{ background: #ece3d3; color: #2a1f19; border-color: #b9a98f; }}
    }}
  </style>
</head>
<body>
  <div class="read-progress"><div class="read-progress-bar" id="readBar"></div></div>
  <header class="hero">
    <div class="hero-inner">
      <div class="brand-row">
        <div class="brand">{HEADER_SVG_MARK}<span>Frontier Signal Atlas</span></div>
        <div class="hero-actions">
          <button type="button" class="print-btn" onclick="window.print()">Print / Save PDF</button>
        </div>
      </div>
      <div class="hero-rule" aria-hidden="true"></div>
      <h1>{title_esc}</h1>
      <p class="hero-sub">{subtitle_esc}</p>
    </div>
  </header>
  <div class="layout">
    <aside class="toc" aria-label="Table of contents">
      <div class="toc-title">Chapters</div>
      <ul>{"".join(toc_items)}</ul>
    </aside>
    <main class="content">
      {"".join(section_blocks)}
      {pins_html}
    </main>
  </div>
  <footer class="wp-footer">{html.escape(draft_footer)}</footer>
  <script>
    window.addEventListener('scroll', () => {{
      const doc = document.documentElement;
      const max = Math.max(1, doc.scrollHeight - doc.clientHeight);
      const pct = Math.min(100, (doc.scrollTop / max) * 100);
      document.getElementById('readBar').style.width = pct + '%';
    }}, {{ passive: true }});
  </script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Pure-Stdlib Editable OOXML .pptx Generator (16:9 Widescreen)
# ---------------------------------------------------------------------------

def _pptx_paragraphs_xml(
    lines: list[str],
    font_size_pt: int,
    color_hex: str,
    bold: bool = False,
    bullet: bool = False,
    bullet_hex: str = "9B4019",
    typeface: str = "Calibri",
) -> str:
    sz = font_size_pt * 100
    b_attr = ' b="1"' if bold else ""
    safe_face = xml_escape(typeface)
    parts: list[str] = []
    for raw in lines:
        txt = xml_escape(strip_md_inline(raw))
        if not txt:
            continue
        ppr = (
            '<a:pPr marL="285750" indent="-171450" algn="l">'
            '<a:spcBef><a:spcPts val="400"/></a:spcBef>'
            f'<a:buClr><a:srgbClr val="{bullet_hex}"/></a:buClr>'
            '<a:buChar char="▪"/>'
            "</a:pPr>"
            if bullet
            else '<a:pPr algn="l"><a:spcBef><a:spcPts val="200"/></a:spcBef></a:pPr>'
        )
        parts.append(
            f"<a:p>{ppr}"
            f'<a:r><a:rPr lang="en-US" sz="{sz}"{b_attr} dirty="0">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
            f'<a:latin typeface="{safe_face}"/></a:rPr>'
            f"<a:t>{txt}</a:t></a:r></a:p>"
        )
    if not parts:
        parts.append("<a:p><a:endParaRPr lang=\"en-US\"/></a:p>")
    return "".join(parts)


def _pptx_rect_shape(shape_id: int, name: str, x: int, y: int, cx: int, cy: int, fill_hex: str) -> str:
    return (
        "<p:sp>"
        f'<p:nvSpPr><p:cNvPr id="{shape_id}" name="{xml_escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
        "<p:spPr>"
        f'<a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>'
        "<a:ln><a:noFill/></a:ln>"
        "</p:spPr>"
        "<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody>"
        "</p:sp>"
    )


def _pptx_textbox(
    shape_id: int,
    name: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    paragraphs_xml: str,
    fill_hex: str | None = None,
) -> str:
    fill_xml = f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>' if fill_hex else "<a:noFill/>"
    return (
        "<p:sp>"
        f'<p:nvSpPr><p:cNvPr id="{shape_id}" name="{xml_escape(name)}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        "<p:spPr>"
        f'<a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f"{fill_xml}"
        "<a:ln><a:noFill/></a:ln>"
        "</p:spPr>"
        '<p:txBody><a:bodyPr wrap="square" lIns="91440" tIns="45720" rIns="91440" bIns="45720"/><a:lstStyle/>'
        f"{paragraphs_xml}"
        "</p:txBody>"
        "</p:sp>"
    )


def _build_slide_xml(slide: dict[str, Any], edition: dict[str, Any], idx: int, total: int) -> str:
    is_cover = idx == 0
    bg_hex = "2A1F19" if is_cover else "FBF8F2"
    title_hex = "F4EDE1" if is_cover else "211A16"
    body_hex = "F4EDE1" if is_cover else "211A16"
    sub_hex = "E3B98F" if is_cover else "54493F"
    footer_hex = "B9A98F" if is_cover else "6B5F54"

    plate_id = slide.get("visualPlateId") or edition.get("visualPlateId") or "architecture_two_plane"
    plate_meta = stage_visuals.get_plate_meta(plate_id)
    visual_cue = slide.get("visualCue") or plate_meta["summary"]

    shapes: list[str] = []
    # Top single-focus rust hairline
    shapes.append(_pptx_rect_shape(2, "TopAccent", 0, 0, SLIDE_WIDTH_EMU, 95250, "9B4019"))

    if is_cover:
        # Clean Cover Title (Source Serif 4 / Georgia) + short Rust rule + Subtitle (Inter)
        shapes.append(
            _pptx_textbox(
                4, "Title", 685800, 1240000, 10820400, 1460000,
                _pptx_paragraphs_xml([slide["title"]], 36, title_hex, bold=True, typeface="Source Serif 4"),
            )
        )
        shapes.append(_pptx_rect_shape(6, "CoverTitleRule", 685800, 2740000, 548640, 27432, "9B4019"))
        if slide.get("subtitle"):
            shapes.append(
                _pptx_textbox(
                    5, "Subtitle", 685800, 2880000, 10820400, 620000,
                    _pptx_paragraphs_xml([slide["subtitle"]], 19, sub_hex, bold=False, typeface="Inter"),
                )
            )
        if slide["bullets"]:
            shapes.append(
                _pptx_textbox(
                    9, "CoverBullets", 685800, 3680000, 10820400, 2240000,
                    _pptx_paragraphs_xml(slide["bullets"][:6], 15, body_hex, bullet=True, bullet_hex="E3B98F", typeface="Inter"),
                )
            )
    else:
        # Espresso editorial header band
        shapes.append(_pptx_rect_shape(3, "HeaderBand", 0, 95250, SLIDE_WIDTH_EMU, 1050000, "2A1F19"))
        shapes.append(
            _pptx_textbox(
                4, "SlideTitle", 685800, 230000, 10820400, 820000,
                _pptx_paragraphs_xml([slide["title"]], 23, "F4EDE1", bold=True, typeface="Source Serif 4"),
            )
        )

        # Left column (54%): bullets + optional table rows flattened cleanly
        body_lines = list(slide["bullets"])
        if slide.get("table"):
            for r_idx, row in enumerate(slide["table"][:8]):
                prefix = "TABLE: " if r_idx == 0 else ""
                body_lines.append(prefix + " | ".join(row))

        font_pt = 14 if len(body_lines) <= 6 else 12
        shapes.append(
            _pptx_textbox(
                5, "SlideBodyLeft", 685800, 1380000, 6200000, 4680000,
                _pptx_paragraphs_xml(body_lines[:10], font_pt, body_hex, bullet=True, bullet_hex="9B4019", typeface="Inter"),
            )
        )

        # Right column (40%): Sand visual summary card
        card_x = 7160000
        card_y = 1380000
        card_w = 4346200
        card_h = 4680000
        shapes.append(_pptx_rect_shape(10, "VisualCardBg", card_x, card_y, card_w, card_h, "ECE3D3"))
        shapes.append(_pptx_rect_shape(11, "VisualCardTop", card_x, card_y, card_w, 72000, "9B4019"))
        shapes.append(
            _pptx_textbox(
                12, "VisualCardKicker", card_x + 220000, card_y + 200000, card_w - 440000, 360000,
                _pptx_paragraphs_xml([f"VISUAL PLATE · {plate_meta['category'].upper()}"], 10, "6B5F54", bold=True, typeface="Inter"),
            )
        )
        shapes.append(
            _pptx_textbox(
                13, "VisualCardTitle", card_x + 220000, card_y + 580000, card_w - 440000, 880000,
                _pptx_paragraphs_xml([plate_meta["title"]], 16, "211A16", bold=True, typeface="Source Serif 4"),
            )
        )
        shapes.append(
            _pptx_textbox(
                14, "VisualCardMetric", card_x + 220000, card_y + 1540000, card_w - 440000, 560000,
                _pptx_paragraphs_xml([f"KEY METRIC: {plate_meta['metric']}"], 12, "9B4019", bold=True, typeface="Inter"),
                fill_hex="F6E9DC",
            )
        )
        shapes.append(
            _pptx_textbox(
                15, "VisualCardCue", card_x + 220000, card_y + 2260000, card_w - 440000, 2140000,
                _pptx_paragraphs_xml(
                    [f"VISUAL CUE: {visual_cue}", f"PLATE ID: {plate_id}"],
                    11,
                    "54493F",
                    bold=False,
                    typeface="Inter",
                ),
                fill_hex="FBF8F2",
            )
        )

    # Quiet 9pt footer note
    draft_note = (
        "Draft awaiting human review · claims_allowed: false"
        if not edition["claimsAllowed"]
        else "Reviewed · claims_allowed: true"
    )
    footer_text = f"{draft_note}   ·   Slide {idx + 1} / {total}"
    shapes.append(
        _pptx_textbox(
            7, "Footer", 685800, 6260000, 10820400, 420000,
            _pptx_paragraphs_xml([footer_text], 9, footer_hex, bold=False, typeface="Inter"),
        )
    )
    # Bottom espresso hairline indicator
    shapes.append(_pptx_rect_shape(8, "GateIndicator", 0, 6780000, SLIDE_WIDTH_EMU, 78000, "2A1F19"))

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        "<p:cSld>"
        f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{bg_hex}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
        "<p:spTree>"
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        f'{"".join(shapes)}'
        "</p:spTree>"
        "</p:cSld>"
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        "</p:sld>"
    )


def _build_notes_slide_xml(notes_text: str) -> str:
    safe_notes = xml_escape(notes_text or "No speaker notes.")
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        "<p:cSld><p:spTree>"
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        "<p:sp>"
        '<p:nvSpPr><p:cNvPr id="2" name="Notes Placeholder"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
        '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
        "<p:spPr/>"
        "<p:txBody><a:bodyPr/><a:lstStyle/>"
        f'<a:p><a:r><a:rPr lang="en-US" sz="1200"/><a:t>{safe_notes}</a:t></a:r></a:p>'
        "</p:txBody>"
        "</p:sp>"
        "</p:spTree></p:cSld>"
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        "</p:notes>"
    )


def _zip_write_str(zf: zipfile.ZipFile, arcname: str, content: str) -> None:
    info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    zf.writestr(info, content.encode("utf-8"))


def write_pptx_deck(edition: dict[str, Any], out_path: Path) -> None:
    """Write a valid, deterministic, editable 16:9 OOXML .pptx package."""
    slides = edition["slides"] or [
        {"index": 1, "title": edition["title"], "subtitle": edition["subtitle"], "bullets": [], "table": [], "visualCue": "", "speakerNotes": ""}
    ]
    n_slides = len(slides)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # [Content_Types].xml
    ct_overrides = [
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>',
    ]
    for i in range(1, n_slides + 1):
        ct_overrides.append(
            f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        )
        ct_overrides.append(
            f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>'
        )

    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        f'{"".join(ct_overrides)}'
        "</Types>"
    )

    root_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
        "</Relationships>"
    )

    sld_id_list = "".join(f'<p:sldId id="{255 + i}" r:id="rId{i + 1}"/>' for i in range(1, n_slides + 1))
    presentation_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        f"<p:sldIdLst>{sld_id_list}</p:sldIdLst>"
        f'<p:sldSz cx="{SLIDE_WIDTH_EMU}" cy="{SLIDE_HEIGHT_EMU}" type="screen16x9"/>'
        '<p:notesSz cx="6858000" cy="9144000"/>'
        "</p:presentation>"
    )

    pres_rels = [
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
    ]
    for i in range(1, n_slides + 1):
        pres_rels.append(
            f'<Relationship Id="rId{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        )
    presentation_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'{"".join(pres_rels)}'
        "</Relationships>"
    )

    slide_master_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        "<p:cSld><p:spTree>"
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        "</p:spTree></p:cSld>"
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        "</p:sldMaster>"
    )

    slide_master_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
        "</Relationships>"
    )

    slide_layout_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
        '<p:cSld name="Blank"><p:spTree>'
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        "</p:spTree></p:cSld>"
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        "</p:sldLayout>"
    )

    slide_layout_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
        "</Relationships>"
    )

    theme_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="HouseKitPaper">'
        "<a:themeElements>"
        '<a:clrScheme name="HouseKitPaper">'
        '<a:dk1><a:srgbClr val="211A16"/></a:dk1>'
        '<a:lt1><a:srgbClr val="FBF8F2"/></a:lt1>'
        '<a:dk2><a:srgbClr val="2A1F19"/></a:dk2>'
        '<a:lt2><a:srgbClr val="ECE3D3"/></a:lt2>'
        '<a:accent1><a:srgbClr val="9B4019"/></a:accent1>'
        '<a:accent2><a:srgbClr val="6B5F54"/></a:accent2>'
        '<a:accent3><a:srgbClr val="B9A98F"/></a:accent3>'
        '<a:accent4><a:srgbClr val="54493F"/></a:accent4>'
        '<a:accent5><a:srgbClr val="DCCFBA"/></a:accent5>'
        '<a:accent6><a:srgbClr val="E3B98F"/></a:accent6>'
        '<a:hlink><a:srgbClr val="9B4019"/></a:hlink>'
        '<a:folHlink><a:srgbClr val="54493F"/></a:folHlink>'
        "</a:clrScheme>"
        '<a:fontScheme name="HouseKit">'
        '<a:majorFont><a:latin typeface="Source Serif 4"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
        '<a:minorFont><a:latin typeface="Inter"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont>'
        "</a:fontScheme>"
        '<a:fmtScheme name="HouseKit">'
        '<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
        '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
        '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
        '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
        "</a:fmtScheme>"
        "</a:themeElements>"
        "</a:theme>"
    )

    core_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f"<dc:title>{xml_escape(edition['title'])}</dc:title>"
        "<dc:creator>Frontier Signal Atlas</dc:creator>"
        f"<dc:description>{xml_escape(edition['subtitle'])}</dc:description>"
        "</cp:coreProperties>"
    )

    app_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        "<Application>Frontier Signal Atlas Stage Exporter</Application>"
        f"<Slides>{n_slides}</Slides>"
        "</Properties>"
    )

    with zipfile.ZipFile(out_path, "w") as zf:
        _zip_write_str(zf, "[Content_Types].xml", content_types_xml)
        _zip_write_str(zf, "_rels/.rels", root_rels_xml)
        _zip_write_str(zf, "docProps/core.xml", core_xml)
        _zip_write_str(zf, "docProps/app.xml", app_xml)
        _zip_write_str(zf, "ppt/presentation.xml", presentation_xml)
        _zip_write_str(zf, "ppt/_rels/presentation.xml.rels", presentation_rels_xml)
        _zip_write_str(zf, "ppt/slideMasters/slideMaster1.xml", slide_master_xml)
        _zip_write_str(zf, "ppt/slideMasters/_rels/slideMaster1.xml.rels", slide_master_rels_xml)
        _zip_write_str(zf, "ppt/slideLayouts/slideLayout1.xml", slide_layout_xml)
        _zip_write_str(zf, "ppt/slideLayouts/_rels/slideLayout1.xml.rels", slide_layout_rels_xml)
        _zip_write_str(zf, "ppt/theme/theme1.xml", theme_xml)

        for idx, sl in enumerate(slides):
            i = idx + 1
            _zip_write_str(zf, f"ppt/slides/slide{i}.xml", _build_slide_xml(sl, edition, idx, n_slides))
            slide_rels = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
                f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{i}.xml"/>'
                "</Relationships>"
            )
            _zip_write_str(zf, f"ppt/slides/_rels/slide{i}.xml.rels", slide_rels)
            _zip_write_str(zf, f"ppt/notesSlides/notesSlide{i}.xml", _build_notes_slide_xml(sl.get("speakerNotes", "")))
            notes_rels = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="../slides/slide{i}.xml"/>'
                "</Relationships>"
            )
            _zip_write_str(zf, f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels", notes_rels)


def validate_pptx(pptx_path: Path) -> None:
    """Verify OOXML .pptx archive has required parts and well-formed XML."""
    required = {"[Content_Types].xml", "ppt/presentation.xml", "ppt/slides/slide1.xml"}
    with zipfile.ZipFile(pptx_path, "r") as zf:
        names = set(zf.namelist())
        missing = required - names
        if missing:
            raise ValueError(f"{pptx_path} missing required OOXML entries: {sorted(missing)}")
        for name in names:
            if name.endswith(".xml") or name.endswith(".rels"):
                ET.fromstring(zf.read(name))


# ---------------------------------------------------------------------------
# Optional Flagship PDF Pack via Playwright / Chromium
# ---------------------------------------------------------------------------

def render_flagship_pdfs(editions: list[dict[str, Any]], out_dirs: list[Path]) -> list[str]:
    """Render 16:9 PDFs for flagship decks and Letter PDFs for flagship whitepapers (01-*..05-*)."""
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        print("WARN: playwright not installed; skipping --with-pdfs", file=sys.stderr)
        return []

    chrome_path = "/usr/bin/google-chrome"
    if not Path(chrome_path).exists():
        print(f"WARN: {chrome_path} not found; skipping --with-pdfs", file=sys.stderr)
        return []

    primary_dir = out_dirs[0]
    for d in out_dirs:
        (d / "pdf").mkdir(parents=True, exist_ok=True)

    targets = [
        e for e in editions
        if e["slug"].startswith(("01-", "02-", "03-", "04-", "05-"))
    ]
    generated: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=chrome_path,
            args=["--no-sandbox", "--disable-gpu"],
        )
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        for ed in targets:
            slug = ed["slug"]
            if ed["kind"] == "keynote":
                src_html = primary_dir / "decks" / f"{slug}.html"
            else:
                src_html = primary_dir / "whitepapers" / f"{slug}.html"
            if not src_html.exists():
                continue

            pdf_out = primary_dir / "pdf" / f"{slug}.pdf"
            page.goto(src_html.resolve().as_uri(), wait_until="load")
            page.emulate_media(media="print")
            if ed["kind"] == "keynote":
                page.pdf(
                    path=str(pdf_out),
                    width="13.333in",
                    height="7.5in",
                    print_background=True,
                    margin={"top": "0in", "bottom": "0in", "left": "0in", "right": "0in"},
                )
            else:
                page.pdf(
                    path=str(pdf_out),
                    format="Letter",
                    print_background=True,
                    margin={"top": "0.5in", "bottom": "0.5in", "left": "0.5in", "right": "0.5in"},
                )

            for extra_dir in out_dirs[1:]:
                shutil.copy2(pdf_out, extra_dir / "pdf" / f"{slug}.pdf")
            generated.append(slug)
            print(f"PDF: {slug}.pdf ({pdf_out.stat().st_size // 1024} KB)")

        browser.close()

    return generated


# ---------------------------------------------------------------------------
# Main Orchestrator
# ---------------------------------------------------------------------------

def export_stage_distribution(
    docs_dir: Path = STAGE_DOCS_DIR,
    frontend_data_out: Path = FRONTEND_DATA_OUT,
    out_dirs: list[Path] | None = None,
    with_pdfs: bool = False,
) -> dict[str, Any]:
    if out_dirs is None:
        out_dirs = [PUBLIC_STAGE_DIR, SITE_STAGE_DIR]

    md_files = sorted(p for p in docs_dir.glob("*.md") if p.name.upper() != "INDEX.MD")
    hasher = hashlib.sha256()
    editions: list[dict[str, Any]] = []

    for md_path in md_files:
        hasher.update(md_path.name.encode("utf-8"))
        hasher.update(md_path.read_bytes())
        editions.append(parse_stage_file(md_path))

    # Prepare output directories and copy self-hosted Source Serif 4 fonts
    for d in out_dirs:
        (d / "decks").mkdir(parents=True, exist_ok=True)
        (d / "pptx").mkdir(parents=True, exist_ok=True)
        (d / "whitepapers").mkdir(parents=True, exist_ok=True)
        fonts_dest = d / "fonts"
        fonts_dest.mkdir(parents=True, exist_ok=True)
        for font_name in HOUSE_KIT_FONT_FILES:
            src_font = HOUSE_KIT_FONTS_DIR / font_name
            if not src_font.exists():
                raise FileNotFoundError(f"Missing house-kit font file: {src_font}")
            shutil.copy2(src_font, fonts_dest / font_name)

    primary_dir = out_dirs[0]
    keynote_count = 0
    whitepaper_count = 0

    for ed in editions:
        slug = ed["slug"]
        if ed["kind"] == "keynote":
            keynote_count += 1
            deck_html = render_standalone_deck_html(ed)
            deck_path = primary_dir / "decks" / f"{slug}.html"
            deck_path.write_text(deck_html, encoding="utf-8")

            pptx_path = primary_dir / "pptx" / f"{slug}.pptx"
            write_pptx_deck(ed, pptx_path)
            validate_pptx(pptx_path)

            for extra_dir in out_dirs[1:]:
                shutil.copy2(deck_path, extra_dir / "decks" / f"{slug}.html")
                shutil.copy2(pptx_path, extra_dir / "pptx" / f"{slug}.pptx")
        else:
            whitepaper_count += 1
            wp_html = render_standalone_whitepaper_html(ed)
            wp_path = primary_dir / "whitepapers" / f"{slug}.html"
            wp_path.write_text(wp_html, encoding="utf-8")

            for extra_dir in out_dirs[1:]:
                shutil.copy2(wp_path, extra_dir / "whitepapers" / f"{slug}.html")

    pdf_slugs: list[str] = []
    if with_pdfs:
        pdf_slugs = render_flagship_pdfs(editions, out_dirs)

    pdf_set = set(pdf_slugs)
    for ed in editions:
        ed["pdfUrl"] = f"/stage/pdf/{ed['slug']}.pdf" if ed["slug"] in pdf_set else None

    visual_plates = stage_visuals.get_all_plates_svg()
    payload = {
        "schemaVersion": "1.1.0",
        "sourceDir": "docs/stage",
        "sourceDigest": hasher.hexdigest(),
        "counts": {
            "total": len(editions),
            "keynotes": keynote_count,
            "whitepapers": whitepaper_count,
            "pdfs": len(pdf_slugs),
            "visualPlates": len(visual_plates),
        },
        "visualPlates": visual_plates,
        "editions": editions,
    }

    frontend_data_out.parent.mkdir(parents=True, exist_ok=True)
    frontend_data_out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Lightweight manifest for static distribution
    manifest = {
        "schemaVersion": payload["schemaVersion"],
        "sourceDigest": payload["sourceDigest"],
        "counts": payload["counts"],
        "items": [
            {
                "slug": e["slug"],
                "kind": e["kind"],
                "title": e["title"],
                "subtitle": e["subtitle"],
                "topicNumber": e["topicNumber"],
                "primaryLimit": e["primaryLimit"],
                "visualPlateId": e["visualPlateId"],
                "reviewStatus": e["reviewStatus"],
                "claimsAllowed": e["claimsAllowed"],
                "wordCount": e["wordCount"],
                "evidencePinCount": len(e["evidencePins"]),
                "slideCount": len(e["slides"]),
                "sectionCount": len(e["sections"]),
                "htmlUrl": e["htmlUrl"],
                "pptxUrl": e["pptxUrl"],
                "pdfUrl": e["pdfUrl"],
                "sourceFile": e["sourceFile"],
            }
            for e in editions
        ],
    }
    manifest_text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    for d in out_dirs:
        (d / "manifest.json").write_text(manifest_text, encoding="utf-8")

    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export distributable Stage Editions (JSON + HTML + PPTX + PDF).")
    parser.add_argument("--with-pdfs", action="store_true", help="Render flagship PDFs using Playwright/Chromium.")
    args = parser.parse_args(argv)

    payload = export_stage_distribution(with_pdfs=args.with_pdfs)
    c = payload["counts"]
    print(
        f"export_stage_distribution: exported {c['total']} editions "
        f"({c['keynotes']} keynotes -> HTML+PPTX, {c['whitepapers']} whitepapers -> HTML, {c['pdfs']} PDFs) "
        f"digest={payload['sourceDigest'][:12]}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
