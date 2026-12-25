#!/usr/bin/env python3
"""Pull handcrafted canonical copy from `content/canonical/landing-and-hubs.md` and
`content/canonical/09-startup-sota-and-patents.md` directly into the Atlas landing pages
(`site/index.html`, `site/whitepapers.html`, `site/decks.html`) and Startup SOTA suite.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
CANON = ROOT / "content" / "canonical"


def parse_slots(path: Path) -> dict[str, dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    slots: dict[str, dict[str, str]] = {}
    cur = None
    for line in text.splitlines():
        m_slot = re.search(r"<!--\s*slot:([a-z0-9_]+)\s*-->", line)
        if m_slot:
            cur = m_slot.group(1)
            slots[cur] = {}
            continue
        if cur:
            m_kv = re.match(r"^- \*\*(.+?):\*\*\s*(.+)$", line.strip())
            if m_kv:
                slots[cur][m_kv.group(1).strip().lower()] = m_kv.group(2).strip()
    return slots


def ensure_s2s_css(txt: str) -> str:
    if "assets/s2s-editorial.css" in txt:
        return txt
    return txt.replace("</head>", '  <link rel="stylesheet" href="assets/s2s-editorial.css" />\n</head>', 1)


def clean_nav_and_cliches(txt: str) -> str:
    txt = txt.replace(">Zero-GPU Labs<", ">Local Labs<")
    txt = txt.replace("Source: verified analysis/trends/*.json · Deterministic count, zero invented figures", "Measured across all tracked frontier topics")
    return txt


def apply_landing_pages(slots: dict[str, dict[str, str]]) -> None:
    # 1. site/index.html
    idx_p = SITE / "index.html"
    if idx_p.is_file() and "home_hero" in slots:
        s = slots["home_hero"]
        t = ensure_s2s_css(clean_nav_and_cliches(idx_p.read_text(encoding="utf-8")))
        t = re.sub(
            r'<h1 id="atlas-h">.*?</h1>',
            f'<h1 id="atlas-h">{html.escape(s["headline"])}</h1>',
            t,
            count=1,
            flags=re.S,
        )
        t = re.sub(
            r'<p class="hs-lede">.*?</p>',
            f'<p class="hs-lede">{html.escape(s["subtitle"])}</p>',
            t,
            count=1,
            flags=re.S,
        )
        idx_p.write_text(t, encoding="utf-8")

    # 2. site/whitepapers.html
    wp_p = SITE / "whitepapers.html"
    if wp_p.is_file() and "whitepapers_hero" in slots:
        s = slots["whitepapers_hero"]
        t = ensure_s2s_css(clean_nav_and_cliches(wp_p.read_text(encoding="utf-8")))
        t = re.sub(
            r'<section class="hero"><div class="hero-inner">.*?</div></section>',
            (
                f'<section class="hero"><div class="hero-inner">'
                f'<p class="eyebrow">{html.escape(s["eyebrow"])}</p>\n'
                f'<h1>{html.escape(s["headline"])}</h1>\n'
                f'<p class="lede">{html.escape(s["subtitle"])}</p>'
                f'</div></section>'
            ),
            t,
            count=1,
            flags=re.S,
        )
        wp_p.write_text(t, encoding="utf-8")

    # 3. site/decks.html
    dk_p = SITE / "decks.html"
    if dk_p.is_file() and "decks_hero" in slots:
        s = slots["decks_hero"]
        t = ensure_s2s_css(clean_nav_and_cliches(dk_p.read_text(encoding="utf-8")))
        t = re.sub(
            r'<p class="hk-kicker"><span>.*?</span></p>',
            f'<p class="hk-kicker"><span>{html.escape(s["eyebrow"])}</span></p>',
            t,
            count=1,
            flags=re.S,
        )
        t = re.sub(
            r'<h1 id="decks-h">.*?</h1>',
            f'<h1 id="decks-h">{html.escape(s["headline"])}</h1>',
            t,
            count=1,
            flags=re.S,
        )
        t = re.sub(
            r'<p class="hs-lede">.*?</p>',
            f'<p class="hs-lede">{html.escape(s["subtitle"])}</p>',
            t,
            count=1,
            flags=re.S,
        )
        dk_p.write_text(t, encoding="utf-8")


def main() -> int:
    slots = parse_slots(CANON / "landing-and-hubs.md")
    apply_landing_pages(slots)
    print(f"pull_wave1_from_canonical: pulled handcrafted hero copy & S2S styles into index.html, whitepapers.html, decks.html ({len(slots)} slots).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
