#!/usr/bin/env python3
"""Sync startup-landscape-whitepaper.html and startup-landscape-deck.html from canonical Markdown sources.

Reads:
  - docs/STARTUP_LANDSCAPE_WHITEPAPER.md
  - docs/STARTUP_LANDSCAPE_DECK.md

Updates & verifies:
  - site/startup-landscape-whitepaper.html
  - site/startup-landscape-deck.html

Preserves Sense-to-Silicon House Kit CSS, Fraunces / Inter Tight / JetBrains Mono
@font-face declarations, 2.5D illustrations, SVG diagrams, inline charts, and icons.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DOCS = ROOT / "docs"

WHITEPAPER_MD = DOCS / "STARTUP_LANDSCAPE_WHITEPAPER.md"
DECK_MD = DOCS / "STARTUP_LANDSCAPE_DECK.md"
WHITEPAPER_HTML = SITE / "startup-landscape-whitepaper.html"
DECK_HTML = SITE / "startup-landscape-deck.html"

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

CIRCULAR_WHYS = [
    "more robust",
    "more efficient",
    "works better",
    "better performance",
    "higher accuracy",
    "more scalable",
]


def md_inline_to_html(text: str, *, allow_links: bool = True) -> str:
    """Convert minimal inline Markdown (*em*, **strong**, [text](url)) to HTML."""
    # Escape & < > first, then restore Markdown constructs
    escaped = html.escape(text.strip(), quote=False)
    if allow_links:
        escaped = re.sub(
            r"\[([^\]]+)\]\(([^)]+)\)",
            r'<a href="\2" style="color:var(--rust);font-weight:700;">\1</a>',
            escaped,
        )
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    return escaped


def check_prose_quality(label: str, text: str) -> list[str]:
    errors: list[str] = []
    lower = text.lower()
    for term in BANNED_CLICHES:
        if re.search(rf"\b{re.escape(term)}\b", lower):
            errors.append(f"{label}: banned cliche '{term}' found")
    for term in CIRCULAR_WHYS:
        if re.search(rf"\b{re.escape(term)}\b", lower):
            errors.append(f"{label}: circular result-word '{term}' found")
    return errors


def parse_whitepaper_md(md_text: str) -> dict:
    """Parse docs/STARTUP_LANDSCAPE_WHITEPAPER.md into hero + 10 sections."""
    lines = md_text.splitlines()
    hero: dict[str, str] = {}
    sections: list[dict] = []

    # Split top-level H1 and H2 sections
    chunks = re.split(r"(?m)^## ", md_text)
    hero_block = chunks[0]
    m_h1 = re.search(r"(?m)^# (.+)$", hero_block)
    if not m_h1:
        raise ValueError("Missing H1 title in STARTUP_LANDSCAPE_WHITEPAPER.md")
    hero["title"] = m_h1.group(1).strip()

    m_eye = re.search(r"(?m)^- \*\*Eyebrow:\*\*\s*(.+)$", hero_block)
    m_lede = re.search(r"(?m)^- \*\*Lede:\*\*\s*(.+)$", hero_block)
    hero["eyebrow"] = m_eye.group(1).strip() if m_eye else ""
    hero["lede"] = m_lede.group(1).strip() if m_lede else ""

    for chunk in chunks[1:]:
        sec_lines = chunk.splitlines()
        header = sec_lines[0].strip()
        m_id = re.search(r"\{#([a-zA-Z0-9_-]+)\}\s*$", header)
        if not m_id:
            raise ValueError(f"Section header missing {{#id}}: {header}")
        sec_id = m_id.group(1)
        sec_title = re.sub(r"\s*\{#[a-zA-Z0-9_-]+\}\s*$", "", header).strip()
        body = "\n".join(sec_lines[1:])

        sec: dict = {
            "id": sec_id,
            "title": sec_title,
            "eyebrow": "",
            "lede": "",
            "cards": [],
            "assets": [],
            "outlook_title": "",
            "outlook_body": "",
            "disproof": "",
            "table_rows": [],
        }

        m_seceye = re.search(r"(?m)^- \*\*Eyebrow:\*\*\s*(.+)$", body)
        if m_seceye:
            sec["eyebrow"] = m_seceye.group(1).strip()

        m_seclede = re.search(r"(?m)^(?:- )?\*\*Lede:\*\*\s*(.+)$", body)
        if m_seclede:
            sec["lede"] = m_seclede.group(1).strip()

        # Parse subsections (### ...)
        subchunks = re.split(r"(?m)^### ", body)
        for sub in subchunks[1:]:
            sub_lines = sub.splitlines()
            sub_head = sub_lines[0].strip()
            sub_body = "\n".join(sub_lines[1:]).strip()

            if sub_head == "Cards":
                for line in sub_lines[1:]:
                    m_card = re.match(r"^- \*\*([^*]+?):\*\*\s*(.+)$", line.strip())
                    if m_card:
                        sec["cards"].append((m_card.group(1).strip(), m_card.group(2).strip()))
            elif sub_head == "Visual Assets":
                for m_asset in re.finditer(r"`(assets/[^`]+)`", sub_body):
                    sec["assets"].append(m_asset.group(1).strip())
            elif sub_head == "3–5 Year Outlook":
                # Next ### heading inside outlook or paragraphs
                pass
            elif sub_head == "Disproof Test":
                m_dis = re.search(r"\*\*Disproof Test:\*\*\s*(.+)", sub_body)
                if m_dis:
                    sec["disproof"] = m_dis.group(1).strip()
            elif sub_head == "Protected Advantages Table":
                for line in sub_lines[1:]:
                    sline = line.strip()
                    if sline.startswith("|") and not sline.startswith("| Protected") and not sline.startswith("| ---"):
                        cols = [c.strip() for c in sline.strip("|").split("|")]
                        if len(cols) == 4:
                            sec["table_rows"].append(cols)
            elif sub_head in ("Deep Why", "Baseline vs. Verified Gains"):
                continue
            else:
                # Outlook heading (e.g. Passive Weather Dashboards...)
                if sub_body:
                    sec["outlook_title"] = sub_head
                    sec["outlook_body"] = " ".join(
                        l.strip() for l in sub_body.splitlines() if l.strip()
                    )

        sections.append(sec)

    return {"hero": hero, "sections": sections}


def parse_deck_md(md_text: str) -> list[dict]:
    """Parse docs/STARTUP_LANDSCAPE_DECK.md into 14 slides."""
    slides: list[dict] = []
    chunks = re.split(r"(?m)^## Slide (\d+):\s*", md_text)
    # chunks[0] is deck H1, then pairs of (num, body)
    for i in range(1, len(chunks), 2):
        num = int(chunks[i])
        block = chunks[i + 1]
        lines = block.splitlines()
        title = lines[0].strip()
        body = "\n".join(lines[1:])

        m_kicker = re.search(r"(?m)^- \*\*Kicker:\*\*\s*(.+)$", body)
        m_sub = re.search(r"(?m)^- \*\*Causal Subheader:\*\*\s*(.+)$", body)

        slide: dict = {
            "num": num,
            "title": title,
            "kicker": m_kicker.group(1).strip() if m_kicker else "",
            "lede": m_sub.group(1).strip() if m_sub else "",
            "stats": [],
            "cards": [],
            "assets": [],
            "notes": "",
        }

        subchunks = re.split(r"(?m)^### ", body)
        for sub in subchunks[1:]:
            sub_lines = sub.splitlines()
            sub_head = sub_lines[0].strip()
            sub_body = "\n".join(sub_lines[1:]).strip()

            if sub_head == "Key Metrics":
                for line in sub_lines[1:]:
                    m_st = re.match(r"^- \*\*([^*]+?):\*\*\s*(.+)$", line.strip())
                    if m_st:
                        slide["stats"].append((m_st.group(1).strip(), m_st.group(2).strip()))
            elif sub_head == "Cards":
                current_heading = None
                current_bullets: list[str] = []
                for line in sub_lines[1:]:
                    sline = line.rstrip()
                    m_bullet = re.match(r"^  - \*\*([^*]+?):\*\*\s*(.+)$", sline)
                    if m_bullet and current_heading is not None:
                        current_bullets.append((m_bullet.group(1).strip(), m_bullet.group(2).strip()))
                        continue
                    m_list_head = re.match(r"^- \*\*([^*]+?):\*\*\s*$", sline.strip())
                    if m_list_head:
                        if current_heading is not None:
                            slide["cards"].append((current_heading, current_bullets))
                        current_heading = m_list_head.group(1).strip()
                        current_bullets = []
                        continue
                    m_card = re.match(r"^- \*\*([^*]+?):\*\*\s*(.+)$", sline.strip())
                    if m_card:
                        if current_heading is not None:
                            slide["cards"].append((current_heading, current_bullets))
                            current_heading = None
                            current_bullets = []
                        slide["cards"].append((m_card.group(1).strip(), m_card.group(2).strip()))
                if current_heading is not None:
                    slide["cards"].append((current_heading, current_bullets))
            elif sub_head == "Visual Assets":
                for m_asset in re.finditer(r"`(assets/[^`]+)`", sub_body):
                    slide["assets"].append(m_asset.group(1).strip())
            elif sub_head == "Speaker Notes":
                slide["notes"] = " ".join(l.strip() for l in sub_lines[1:] if l.strip())

        slides.append(slide)

    return slides


def replace_first(pattern: str, repl: str, text: str, label: str) -> str:
    new_text, count = re.subn(pattern, repl, text, count=1, flags=re.DOTALL)
    if count != 1:
        raise ValueError(f"Expected 1 match for {label}, got {count}")
    return new_text


def sync_whitepaper(wp_data: dict) -> list[str]:
    errors: list[str] = []
    html_text = WHITEPAPER_HTML.read_text(encoding="utf-8")

    # Verify House Kit essentials
    for required_token in (
        "Fraunces",
        "Inter Tight",
        "JetBrains Mono",
        "assets/s2s-editorial.css",
    ):
        if required_token not in html_text:
            errors.append(f"whitepaper HTML missing required House Kit token: {required_token}")

    hero = wp_data["hero"]
    # Update hero section
    m_hero = re.search(r'(<section class="hero">.*?</section>)', html_text, flags=re.DOTALL)
    if not m_hero:
        errors.append("whitepaper HTML missing .hero section")
        return errors

    hero_html = m_hero.group(1)
    hero_html = replace_first(
        r'(<p class="eyebrow">).*?(</p>)',
        rf'\g<1>{md_inline_to_html(hero["eyebrow"])}\g<2>',
        hero_html,
        "hero eyebrow",
    )
    hero_html = replace_first(
        r"(<h1>).*?(</h1>)",
        rf'\g<1>{md_inline_to_html(hero["title"])}\g<2>',
        hero_html,
        "hero h1",
    )
    hero_html = replace_first(
        r'(<p class="lede">).*?(</p>)',
        rf'\g<1>{md_inline_to_html(hero["lede"])}\g<2>',
        hero_html,
        "hero lede",
    )
    html_text = html_text[: m_hero.start(1)] + hero_html + html_text[m_hero.end(1) :]

    # Update each section by id
    for sec in wp_data["sections"]:
        sec_id = sec["id"]
        pattern = rf'(<section[^>]*\bid="{re.escape(sec_id)}"[^>]*>.*?</section>)'
        m_sec = re.search(pattern, html_text, flags=re.DOTALL)
        if not m_sec:
            errors.append(f"whitepaper HTML missing section #{sec_id}")
            continue

        sec_html = m_sec.group(1)

        # Verify visual assets exist on disk and appear in section
        for asset in sec["assets"]:
            if not (SITE / asset).exists():
                errors.append(f"whitepaper #{sec_id}: missing asset file {asset}")
            if asset not in sec_html:
                errors.append(f"whitepaper #{sec_id}: asset {asset} not referenced in HTML")

        # Update eyebrow if present
        if sec["eyebrow"]:
            sec_html = replace_first(
                r'(<p class="eyebrow">).*?(</p>)',
                rf'\g<1>{md_inline_to_html(sec["eyebrow"])}\g<2>',
                sec_html,
                f"{sec_id} eyebrow",
            )

        # Update h2
        sec_html = replace_first(
            r"(<h2>).*?(</h2>)",
            rf'\g<1>{md_inline_to_html(sec["title"])}\g<2>',
            sec_html,
            f"{sec_id} h2",
        )

        # Update lede (either <p class="lede"> or first <p> after sec-head)
        if '<p class="lede">' in sec_html:
            sec_html = replace_first(
                r'(<p class="lede">).*?(</p>)',
                rf'\g<1>{md_inline_to_html(sec["lede"])}\g<2>',
                sec_html,
                f"{sec_id} lede",
            )
        else:
            sec_html = replace_first(
                r'(</div>\s*<p>).*?(</p>)',
                rf'\g<1>{md_inline_to_html(sec["lede"])}\g<2>',
                sec_html,
                f"{sec_id} intro p",
            )

        # Update cards if present
        if sec["cards"]:
            card_matches = list(
                re.finditer(
                    r'(<div class="card(?:\s+accent)?"[^>]*>\s*<p class="card-kicker">)(.*?)(</p>\s*<p>)(.*?)(</p>\s*</div>)',
                    sec_html,
                    flags=re.DOTALL,
                )
            )
            if len(card_matches) != len(sec["cards"]):
                errors.append(
                    f"whitepaper #{sec_id}: card count mismatch (MD={len(sec['cards'])}, HTML={len(card_matches)})"
                )
            else:
                rebuilt = []
                last_idx = 0
                for cm, (c_head, c_body) in zip(card_matches, sec["cards"]):
                    rebuilt.append(sec_html[last_idx : cm.start()])
                    rebuilt.append(
                        f"{cm.group(1)}{md_inline_to_html(c_head)}{cm.group(3)}{md_inline_to_html(c_body)}{cm.group(5)}"
                    )
                    last_idx = cm.end()
                rebuilt.append(sec_html[last_idx:])
                sec_html = "".join(rebuilt)

        # Update outlook h3 + p
        if sec["outlook_title"]:
            sec_html = replace_first(
                r"(<h3>).*?(</h3>\s*<p>).*?(</p>)",
                rf'\g<1>{md_inline_to_html(sec["outlook_title"])}\g<2>{md_inline_to_html(sec["outlook_body"])}\g<3>',
                sec_html,
                f"{sec_id} outlook",
            )

        # Update disproof box
        if sec["disproof"]:
            sec_html = replace_first(
                r'(<div class="disproof-box"><strong>Disproof Test:</strong>\s*).*?(</div>)',
                rf'\g<1>{md_inline_to_html(sec["disproof"])}\g<2>',
                sec_html,
                f"{sec_id} disproof",
            )

        # Update table rows (section 9)
        if sec["table_rows"]:
            row_matches = list(re.finditer(r"(<tbody>\s*)(.*?)(\s*</tbody>)", sec_html, flags=re.DOTALL))
            if len(row_matches) == 1:
                trs = []
                for cols in sec["table_rows"]:
                    tds = "".join(f"<td>{md_inline_to_html(c)}</td>" for c in cols)
                    trs.append(f"          <tr>{tds}</tr>")
                tbody_new = "\n".join(trs)
                rm = row_matches[0]
                sec_html = sec_html[: rm.start(2)] + tbody_new + sec_html[rm.end(2) :]

        html_text = html_text[: m_sec.start(1)] + sec_html + html_text[m_sec.end(1) :]

    WHITEPAPER_HTML.write_text(html_text, encoding="utf-8")
    return errors


def sync_deck(slides: list[dict]) -> list[str]:
    errors: list[str] = []
    html_text = DECK_HTML.read_text(encoding="utf-8")

    # Verify House Kit essentials
    for required_token in (
        "Fraunces",
        "Inter Tight",
        "JetBrains Mono",
        "assets/s2s-editorial.css",
    ):
        if required_token not in html_text:
            errors.append(f"deck HTML missing required House Kit token: {required_token}")

    if len(slides) != 14:
        errors.append(f"deck MD expected 14 slides, found {len(slides)}")
        return errors

    for slide in slides:
        snum = slide["num"]
        pattern = rf'(<section class="slide(?:\s+active)?" data-slide="{snum}">.*?</section>)'
        m_slide = re.search(pattern, html_text, flags=re.DOTALL)
        if not m_slide:
            errors.append(f"deck HTML missing data-slide='{snum}'")
            continue

        s_html = m_slide.group(1)

        # Verify visual assets exist and are referenced
        for asset in slide["assets"]:
            if not (SITE / asset).exists():
                errors.append(f"deck slide {snum}: missing asset file {asset}")
            if asset not in s_html:
                errors.append(f"deck slide {snum}: asset {asset} not referenced in HTML")

        # Kicker
        s_html = replace_first(
            r'(<p class="kicker">).*?(</p>)',
            rf'\g<1>{md_inline_to_html(slide["kicker"])}\g<2>',
            s_html,
            f"slide {snum} kicker",
        )

        # Title (h1 on slide 1, h2 on slides 2-14)
        tag = "h1" if snum == 1 else "h2"
        s_html = replace_first(
            rf"(<{tag}>).*?(</{tag}>)",
            rf'\g<1>{md_inline_to_html(slide["title"])}\g<2>',
            s_html,
            f"slide {snum} {tag}",
        )

        # Causal subheader (.lede)
        s_html = replace_first(
            r'(<p class="lede">).*?(</p>)',
            rf'\g<1>{md_inline_to_html(slide["lede"])}\g<2>',
            s_html,
            f"slide {snum} lede",
        )

        # Stats on slide 1
        if slide["stats"]:
            stat_matches = list(
                re.finditer(r'(<div class="stat"><b class="num">)(.*?)(</b><span>)(.*?)(</span></div>)', s_html)
            )
            if len(stat_matches) != len(slide["stats"]):
                errors.append(f"deck slide {snum}: stat count mismatch")
            else:
                rebuilt = []
                last_idx = 0
                for sm, (val, desc) in zip(stat_matches, slide["stats"]):
                    rebuilt.append(s_html[last_idx : sm.start()])
                    rebuilt.append(
                        f"{sm.group(1)}{html.escape(val)}{sm.group(3)}{html.escape(desc)}{sm.group(5)}"
                    )
                    last_idx = sm.end()
                rebuilt.append(s_html[last_idx:])
                s_html = "".join(rebuilt)

        # Cards (.box)
        if slide["cards"]:
            box_matches = list(
                re.finditer(
                    r'(<div class="box(?:\s+accent)?">\s*<p class="box-label">(\s*<svg[^>]*>.*?</svg>\s*)?)(.*?)(</p>\s*)(<p>.*?</p>|<ul>.*?</ul>)(\s*</div>)',
                    s_html,
                    flags=re.DOTALL,
                )
            )
            if len(box_matches) != len(slide["cards"]):
                errors.append(
                    f"deck slide {snum}: card count mismatch (MD={len(slide['cards'])}, HTML={len(box_matches)})"
                )
            else:
                rebuilt = []
                last_idx = 0
                for bm, (c_head, c_body) in zip(box_matches, slide["cards"]):
                    rebuilt.append(s_html[last_idx : bm.start()])
                    svg_prefix = bm.group(2) or ""
                    # Preserve trailing newline/indent before </p> if svg_prefix was present
                    head_html = md_inline_to_html(c_head)
                    if svg_prefix:
                        head_block = f"{svg_prefix}{head_html}\n              "
                    else:
                        head_block = head_html
                    if isinstance(c_body, list):
                        lis = "\n".join(
                            f"                <li><strong>{md_inline_to_html(bh)}:</strong> {md_inline_to_html(bb)}</li>"
                            for bh, bb in c_body
                        )
                        body_html = f"<ul>\n{lis}\n              </ul>"
                    else:
                        body_html = f"<p>{md_inline_to_html(c_body)}</p>"
                    rebuilt.append(f"{bm.group(1)}{head_block}{bm.group(4)}{body_html}{bm.group(6)}")
                    last_idx = bm.end()
                rebuilt.append(s_html[last_idx:])
                s_html = "".join(rebuilt)

        # Speaker Notes
        if slide["notes"]:
            s_html = replace_first(
                r'(<div class="notes"><strong>Speaker Notes:</strong>\s*).*?(</div>)',
                rf'\g<1>{md_inline_to_html(slide["notes"])}\g<2>',
                s_html,
                f"slide {snum} notes",
            )

        html_text = html_text[: m_slide.start(1)] + s_html + html_text[m_slide.end(1) :]

    DECK_HTML.write_text(html_text, encoding="utf-8")
    return errors


def main() -> int:
    wp_md = WHITEPAPER_MD.read_text(encoding="utf-8")
    dk_md = DECK_MD.read_text(encoding="utf-8")

    errors: list[str] = []
    errors.extend(check_prose_quality("STARTUP_LANDSCAPE_WHITEPAPER.md", wp_md))
    errors.extend(check_prose_quality("STARTUP_LANDSCAPE_DECK.md", dk_md))

    wp_data = parse_whitepaper_md(wp_md)
    dk_slides = parse_deck_md(dk_md)

    errors.extend(sync_whitepaper(wp_data))
    errors.extend(sync_deck(dk_slides))

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    print(
        f"sync_startup_landscape_from_md: synced {len(wp_data['sections'])} whitepaper sections "
        f"and {len(dk_slides)} deck slides from Markdown (0 errors)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
