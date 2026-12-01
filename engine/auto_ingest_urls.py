#!/usr/bin/env python3
"""Generic Hands-Free Course/Conference URL Watcher & PDF/HTML Extractor.

Reads optional `watch_urls` from `<target>/signal-desk.json`:
  - Scans each URL for linked `.pdf` files (or captures the page text itself).
  - Extracts any newly discovered PDFs into `<target>/raw-material/auto-ingested/*.txt`
    with SHA-256 hashes tracked in `<target>/raw-material/auto-ingested/index.json`.
  - Skips already-extracted files cleanly (idempotent & zero external repo dependency).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path


def strip_html(raw: str) -> str:
    raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw)).strip()


def slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")[:64] or "page"


def main() -> int:
    parser = argparse.ArgumentParser(description="Watch course/conference URLs in signal-desk.json and ingest new PDFs/pages.")
    parser.add_argument("--target", default=".", help="Target repository directory")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    manifest_path = target / "signal-desk.json"
    if not manifest_path.is_file():
        print("SKIP: no signal-desk.json found")
        return 0

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    watch_urls = manifest.get("watch_urls") or []
    if not watch_urls:
        print("OK: no watch_urls configured in signal-desk.json (nothing to poll)")
        return 0

    out_dir = target / "raw-material" / "auto-ingested"
    out_dir.mkdir(parents=True, exist_ok=True)
    idx_path = out_dir / "index.json"
    existing = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.is_file() else []
    by_key = {item["key"]: item for item in existing}

    new_items = 0
    for base_url in watch_urls:
        try:
            req = urllib.request.Request(base_url, headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
        except Exception as exc:
            print(f"WARN: could not fetch {base_url}: {exc}")
            continue

        # Discover linked PDFs
        hrefs = sorted(set(re.findall(r'href=["\']([^"\']+\.pdf(?:\?[^"\']*)?)["\']', html, flags=re.I)))
        if hrefs:
            for href in hrefs[:40]:
                pdf_url = urllib.parse.urljoin(base_url, href)
                fname = Path(urllib.parse.urlparse(pdf_url).path).name or f"{slugify(pdf_url)}.pdf"
                key = Path(fname).stem
                out_txt = out_dir / f"{slugify(key)}.txt"
                if key in by_key and out_txt.is_file():
                    continue
                try:
                    from pypdf import PdfReader

                    data = urllib.request.urlopen(
                        urllib.request.Request(pdf_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40
                    ).read()
                    reader = PdfReader(io.BytesIO(data))
                    pages = [
                        f"=== PAGE {i}/{len(reader.pages)} ===\n{(p.extract_text() or '').strip()}"
                        for i, p in enumerate(reader.pages, 1)
                    ]
                    full_txt = f"SOURCE_URL: {pdf_url}\n\n" + "\n\n".join(pages) + "\n"
                    out_txt.write_text(full_txt, encoding="utf-8")
                    by_key[key] = {
                        "key": key,
                        "url": pdf_url,
                        "file": str(out_txt.relative_to(target)),
                        "sha256": hashlib.sha256(out_txt.read_bytes()).hexdigest(),
                        "pages": len(reader.pages),
                        "chars": len(full_txt),
                    }
                    new_items += 1
                    print(f"INGESTED PDF: {fname} ({len(reader.pages)} pages)")
                except Exception as exc:
                    print(f"WARN: skipped PDF {pdf_url}: {exc}")
        else:
            # Capture page text if content changed
            key = slugify(base_url)
            out_txt = out_dir / f"{key}.txt"
            body = f"SOURCE_URL: {base_url}\n\n" + strip_html(html)[:50000] + "\n"
            digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
            if by_key.get(key, {}).get("sha256") != digest:
                out_txt.write_text(body, encoding="utf-8")
                by_key[key] = {
                    "key": key,
                    "url": base_url,
                    "file": str(out_txt.relative_to(target)),
                    "sha256": digest,
                    "chars": len(body),
                }
                new_items += 1
                print(f"INGESTED PAGE: {base_url}")

    if new_items:
        idx_path.write_text(json.dumps([by_key[k] for k in sorted(by_key)], indent=2) + "\n", encoding="utf-8")
    print(f"auto_ingest_urls: {new_items} new/updated item(s) across {len(watch_urls)} watched URL(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
