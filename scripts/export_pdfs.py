#!/usr/bin/env python3
"""Render real Coffee & Cream PDFs for all 9 Whitepapers and 6 Conference Slide Decks.

Uses headless Chromium via Playwright to emit crisp vector PDFs into:
  - site/pdf/whitepapers/wp-00..wp-08-*.pdf  (Letter portrait with backgrounds)
  - site/pdf/decks/deck-00..deck-05-*.pdf    (16:9 widescreen 13.333in x 7.5in slides)
"""
from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PDF_WP_DIR = SITE / "pdf" / "whitepapers"
PDF_DECK_DIR = SITE / "pdf" / "decks"


def main() -> int:
    PDF_WP_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DECK_DIR.mkdir(parents=True, exist_ok=True)

    wp_htmls = sorted((SITE / "whitepapers").glob("wp-*.html"))
    deck_htmls = sorted((SITE / "decks").glob("deck-*.html"))

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            args=["--no-sandbox", "--disable-gpu"],
        )
        page = browser.new_page(viewport={"width": 1280, "height": 720})

        for src in wp_htmls:
            out = PDF_WP_DIR / f"{src.stem}.pdf"
            page.goto(src.resolve().as_uri(), wait_until="load")
            page.emulate_media(media="print")
            page.pdf(
                path=str(out),
                format="Letter",
                print_background=True,
                margin={"top": "0.45in", "bottom": "0.45in", "left": "0.45in", "right": "0.45in"},
            )
            print(f"PDF whitepaper: {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")

        for src in deck_htmls:
            out = PDF_DECK_DIR / f"{src.stem}.pdf"
            page.goto(src.resolve().as_uri(), wait_until="load")
            page.emulate_media(media="print")
            page.pdf(
                path=str(out),
                width="13.333in",
                height="7.5in",
                print_background=True,
                margin={"top": "0in", "bottom": "0in", "left": "0in", "right": "0in"},
            )
            print(f"PDF deck (16:9): {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")

        browser.close()

    print(f"export_pdfs: generated {len(wp_htmls)} whitepaper PDFs + {len(deck_htmls)} 16:9 conference deck PDFs -> {SITE / 'pdf'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
