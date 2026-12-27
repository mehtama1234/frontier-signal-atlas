#!/usr/bin/env python3
"""Validate all generated Signal Desk v2 HTML files, assets, and internal links."""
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
        SITE / "labs.js",
        SITE / "index.html",
        SITE / "world-models.html",
        SITE / "matrix.html",
        SITE / "labs.html",
        SITE / "workbench.html",
        SITE / "watchlist.html",
        SITE / "opportunities.html",
        SITE / "digest.html",
        SITE / "course-bridge.html",
        SITE / "studio.html",
        SITE / "os" / "index.html",
        SITE / "os" / "fleet-catalog.json",
        *[SITE / "guide" / f for f in ("index.html", "how.html", "evidence.html", "app.html", "deck.html", "test.html", "404.html", "kit/data.js", "kit/trends.js")],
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
        html_only = re.sub(r"<script\b[^>]*>.*?</script>", " ", text, flags=re.IGNORECASE | re.DOTALL)
        for attr in ("href", "src"):
            for ref in re.findall(rf'{attr}="([^"]+)"', html_only):
                if ref.startswith(("http://", "https://", "#", "mailto:")) or "${" in ref:
                    continue
                target = (hf.parent / ref.split("#")[0].split("?")[0]).resolve()
                if not target.exists():
                    errors.append(f"broken internal {attr}='{ref}' in {hf.relative_to(SITE)}")

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"validate_site: {len(html_files)} HTML files, assets, and all internal links valid (0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
