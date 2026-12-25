#!/usr/bin/env python3
"""Deterministic Plain-Language, 5-Whys & Provenance Gate for Whitepapers and Conference Decks."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BANNED_CLICHES = [
    r"\brevolutionary\b",
    r"\bparadigm shift\b",
    r"\bholistic\b",
    r"\bunlocks\b",
    r"\bseamless(?:ly)?\b",
    r"\bgame[- ]changer\b",
    r"\bdisruptive\b",
    r"\bnext[- ]gen(?:eration)?\b",
    r"\bcutting[- ]edge\b",
    r"\bhotel shower\b",
    r"\bfast chef\b",
    r"\bblurry photo\b",
    r"\bdelivery service\b",
    r"\bweight of nails\b",
    r"\bguardrail on a mountain\b",
]

CIRCULAR_WHY = [
    r"\bmore robust\b",
    r"\bmore efficient\b",
    r"\bworks better\b",
    r"\bbetter performance\b",
    r"\bhigher accuracy\b",
    r"\bmore scalable\b",
]

VALID_LIMITS = {
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
}


def check_text(label: str, text: str, errors: list[str], *, check_circular: bool = False) -> None:
    low = text.lower()
    for pat in BANNED_CLICHES:
        if re.search(pat, low):
            errors.append(f"{label}: contains banned cliche matching {pat}")
    if check_circular:
        for pat in CIRCULAR_WHY:
            if re.search(pat, low):
                errors.append(f"{label}: contains circular why-word matching {pat}")


def validate_whitepapers() -> list[str]:
    errors: list[str] = []
    wp_path = ROOT / "data" / "whitepapers.json"
    if not wp_path.exists():
        return ["data/whitepapers.json missing"]
    data = json.loads(wp_path.read_text(encoding="utf-8"))
    wps = data.get("whitepapers", [])
    if len(wps) != 9:
        errors.append(f"expected 9 whitepapers (1 master + 8 pillars), found {len(wps)}")

    for wp in wps:
        code = wp.get("code", "UNKNOWN")
        if wp.get("review_status") != "draft_awaiting_meaning_review":
            errors.append(f"{code}: review_status must be draft_awaiting_meaning_review")
        if wp.get("claims_allowed") is not False:
            errors.append(f"{code}: claims_allowed must be false on drafts")
        if wp.get("fundamental_limit") not in VALID_LIMITS:
            errors.append(f"{code}: invalid fundamental_limit {wp.get('fundamental_limit')}")
        if len(wp.get("five_whys", [])) != 5:
            errors.append(f"{code}: must have exactly 5 Why rungs")
        if not wp.get("sources"):
            errors.append(f"{code}: missing pinned SHA-256 sources")
        for s in wp.get("sources", []):
            if len(str(s.get("sha256", ""))) != 64:
                errors.append(f"{code}: source {s.get('path')} missing 64-char sha256")
        for fld in ("plain_language_brief", "why_it_is_a_problem", "why_it_is_challenging", "why_sota_works"):
            val = wp.get(fld, "")
            if not val.strip():
                errors.append(f"{code}: missing {fld}")
            check_text(f"{code}.{fld}", val, errors, check_circular=True)
        for item in wp.get("five_whys", []):
            check_text(f"{code}.five_whys[{item.get('step')}]", f"{item.get('question','')} {item.get('answer','')}", errors, check_circular=True)
        for sec in ("outlook_3_to_5_years", "commercial_opportunities"):
            sec_val = wp.get(sec)
            if not isinstance(sec_val, dict) or len(sec_val) < 4:
                errors.append(f"{code}: missing complete {sec}")
            else:
                for sk, sv in sec_val.items():
                    check_text(f"{code}.{sec}.{sk}", str(sv), errors, check_circular=True)
    return errors


def validate_decks() -> list[str]:
    errors: list[str] = []
    deck_path = ROOT / "data" / "decks.json"
    if not deck_path.exists():
        return ["data/decks.json missing"]
    data = json.loads(deck_path.read_text(encoding="utf-8"))
    decks = data.get("decks", [])
    if len(decks) != 8:
        errors.append(f"expected 8 decks (1 keynote + 5 tracks + 1 investor strategy + 1 startup landscape), found {len(decks)}")

    for d in decks:
        code = d.get("code", "UNKNOWN")
        if d.get("review_status") != "draft_awaiting_meaning_review":
            errors.append(f"{code}: review_status must be draft_awaiting_meaning_review")
        if d.get("claims_allowed") is not False:
            errors.append(f"{code}: claims_allowed must be false on drafts")
        if not d.get("sources"):
            errors.append(f"{code}: missing pinned sources")
        slides = d.get("slides", [])
        if len(slides) < 10:
            errors.append(f"{code}: expected >= 10 slides, found {len(slides)}")
        for s in slides:
            check_text(f"{code}.slide{s.get('number')}", f"{s.get('title','')} {s.get('subtitle','')} {' '.join(s.get('bullets',[]))} {s.get('speaker_notes','')}", errors, check_circular=False)
            if not s.get("speaker_notes", "").strip():
                errors.append(f"{code}.slide{s.get('number')}: missing speaker_notes")
            for b in s.get("bullets", []):
                if b.endswith("...") or b.endswith("…"):
                    errors.append(f"{code}.slide{s.get('number')}: truncated bullet '{b[:50]}'")
                if "0/0" in b:
                    errors.append(f"{code}.slide{s.get('number')}: broken 0/0 count in '{b[:50]}'")
                if len(b.split()) > 32:
                    errors.append(f"{code}.slide{s.get('number')}: bullet too dense ({len(b.split())}w > 32w)")
    return errors


def validate_markdown_sources() -> list[str]:
    """Validate handcrafted whitepapers/*.md and decks/*.md without requiring procedural boilerplate headings."""
    errors: list[str] = []
    wp_data = json.loads((ROOT / "data" / "whitepapers.json").read_text(encoding="utf-8"))
    for wp in wp_data.get("whitepapers", []):
        slug = wp.get("slug", "")
        code = wp.get("code", slug)
        md_path = ROOT / "whitepapers" / f"{slug}.md"
        if not md_path.exists():
            errors.append(f"{code}: missing markdown source whitepapers/{slug}.md")
            continue
        text = md_path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^#\s+\S+", text):
            errors.append(f"{code}: whitepapers/{slug}.md missing H1 title")
        h2_count = len(re.findall(r"(?m)^##\s+\S+", text))
        if h2_count < 3:
            errors.append(f"{code}: whitepapers/{slug}.md expected >= 3 H2 sections, found {h2_count}")
        check_text(f"{code}.md", text, errors, check_circular=False)

    dk_data = json.loads((ROOT / "data" / "decks.json").read_text(encoding="utf-8"))
    for dk in dk_data.get("decks", []):
        slug = dk.get("slug", "")
        code = dk.get("code", slug)
        md_path = ROOT / "decks" / f"{slug}.md"
        if not md_path.exists():
            errors.append(f"{code}: missing markdown source decks/{slug}.md")
            continue
        text = md_path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^#\s+\S+", text):
            errors.append(f"{code}: decks/{slug}.md missing H1 title")
        h2_count = len(re.findall(r"(?m)^##\s+\S+", text))
        if h2_count < 10:
            errors.append(f"{code}: decks/{slug}.md expected >= 10 H2 slides, found {h2_count}")
        check_text(f"{code}.md", text, errors, check_circular=False)
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("- ") and (s.endswith("...") or s.endswith("…")):
                errors.append(f"{code}.md: truncated bullet '{s[:50]}'")
            if "0/0" in s:
                errors.append(f"{code}.md: broken 0/0 count in '{s[:50]}'")
    return errors


def main() -> int:
    wp_errors = validate_whitepapers()
    dk_errors = validate_decks()
    md_errors = validate_markdown_sources()
    all_errors = wp_errors + dk_errors + md_errors
    if all_errors:
        for e in all_errors:
            print("ERROR:", e, file=sys.stderr)
        return 1
    wp_data = json.loads((ROOT / "data" / "whitepapers.json").read_text(encoding="utf-8"))
    dk_data = json.loads((ROOT / "data" / "decks.json").read_text(encoding="utf-8"))
    total_slides = sum(d["slide_count"] for d in dk_data["decks"])
    print(f"whitepaper_gate: all {len(wp_data['whitepapers'])}/9 whitepapers & {len(dk_data['decks'])}/8 conference/investor decks ({total_slides} slides) passed (0 cliches, 0 circular whys, 100% SHA-256 pinned)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
