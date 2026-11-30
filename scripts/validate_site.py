#!/usr/bin/env python3
"""Validate generated HTML files and internal links in site/."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


def main() -> int:
    taxonomy = json.loads((ROOT / "data" / "taxonomy.json").read_text(encoding="utf-8"))
    expected_slugs = [sub["slug"] for t in taxonomy["themes"] for sub in t["subthemes"]]
    required = [
        SITE / "style.css",
        SITE / "index.html",
        SITE / "matrix.html",
        SITE / "course-bridge.html",
        *[SITE / "trends" / f"{s}.html" for s in expected_slugs],
    ]
    errors: list[str] = []
    for p in required:
        if not p.exists() or p.stat().st_size == 0:
            errors.append(f"missing or empty required file: {p}")

    html_files = sorted(SITE.rglob("*.html"))
    for hf in html_files:
        text = hf.read_text(encoding="utf-8")
        if "TODO" in text or "FILL_ME" in text:
            errors.append(f"placeholder marker found in {hf}")
        for href in re.findall(r'href="([^"]+)"', text):
            if href.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = (hf.parent / href.split("#")[0]).resolve()
            if not target.exists():
                errors.append(f"broken internal link '{href}' in {hf.relative_to(SITE)}")

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"validate_site: {len(html_files)} HTML files and all internal links valid (0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
