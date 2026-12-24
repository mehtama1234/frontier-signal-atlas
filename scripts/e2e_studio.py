#!/usr/bin/env python3
"""Headless Chromium E2E verification for Signal-Desk OS Studio (site/os/) and site/learn.html."""
from __future__ import annotations

import functools
import http.server
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass


def main() -> int:
    handler = functools.partial(QuietHandler, directory=str(SITE))
    server = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{port}"

    errors: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 960})
            page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            page.on(
                "console",
                lambda m: errors.append(f"console.error: {m.text}")
                if m.type == "error"
                else None,
            )
            page.on(
                "response",
                lambda r: errors.append(f"http {r.status}: {r.url}")
                if r.status >= 400
                else None,
            )

            # 1. Verify /os/index.html
            res = page.goto(f"{base_url}/os/index.html", wait_until="networkidle", timeout=30000)
            assert res and res.status == 200, f"/os/index.html status={res and res.status}"
            page.get_by_role("heading", name="One interactive studio for all", exact=False).wait_for(timeout=15000)
            page.get_by_text("Signal Desk evidence claim grammar").wait_for(timeout=15000)
            print("PASS /os/index.html Course Atlas loaded", flush=True)

            # 2. Verify Theme Switcher (Dark -> Paper -> Pitch -> Dark)
            page.get_by_role("button", name="Paper", exact=True).click()
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == "research"
            page.get_by_role("button", name="Pitch", exact=True).click()
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == "pitch"
            page.get_by_role("button", name="Dark", exact=True).click()
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == "research-dark"
            print("PASS /os/index.html 3-theme switcher", flush=True)

            nav = page.get_by_role("navigation", name="Studio workspaces")

            # 3. Verify 6-Limits Heatmap & drill-down to Reader + conceptual SVG illustration
            nav.get_by_role("button", name="6-Limits Heatmap", exact=False).click()
            page.get_by_text("Cross-repo limit matrix").wait_for(timeout=10000)
            page.locator(".sd-os-heatcell:not([disabled])").first.click()
            page.locator(".sd-os-plate svg").first.wait_for(state="visible", timeout=10000)
            page.get_by_role("tab", name="Layer 2 · Analogy & Transfer Puzzle").wait_for(timeout=10000)
            page.get_by_role("tab", name="Layer 2 · Analogy & Transfer Puzzle").click()
            page.get_by_text("What the analogy does NOT preserve").wait_for(timeout=10000)
            page.get_by_role("tab", name="Layer 3 · Formal Terms & SHA-256 Provenance").click()
            page.get_by_text("Pinned source provenance").wait_for(timeout=10000)
            print("PASS /os/index.html 6-Limits Heatmap + Illustrated 3-Layer MML Reader", flush=True)

            # 4. Verify Transfer Practice Studio
            nav.get_by_role("button", name="Transfer Practice", exact=False).click()
            page.get_by_text("Transfer scenario").wait_for(timeout=10000)
            page.get_by_role("button", name="Reveal Strong / Partial / Misconception rubric").click()
            page.get_by_role("button", name="Strong", exact=True).click()
            page.get_by_text("Self-grade: strong").wait_for(timeout=10000)
            print("PASS /os/index.html Transfer Practice Studio + localStorage grading", flush=True)

            # 5. Verify Zero-GPU Labs Explorer
            nav.get_by_role("button", name="Zero-GPU Labs", exact=False).click()
            page.get_by_text("Deterministic Zero-GPU verification labs").wait_for(timeout=10000)
            print("PASS /os/index.html Zero-GPU Labs Explorer", flush=True)

            # 6. Verify Cmd+K Command Palette
            page.keyboard.press("Control+k")
            dialog = page.get_by_role("dialog", name="Cross-course command palette")
            dialog.wait_for(state="visible", timeout=10000)
            dialog.locator("input").fill("information")
            dialog.get_by_role("option").first.wait_for(timeout=10000)
            page.keyboard.press("Escape")
            dialog.wait_for(state="hidden", timeout=10000)
            print("PASS /os/index.html Cmd+K Command Palette", flush=True)

            # 7. Verify upgraded engine/build_repo_pack.py site/learn.html
            res2 = page.goto(f"{base_url}/learn.html", wait_until="networkidle", timeout=30000)
            assert res2 and res2.status == 200, f"/learn.html status={res2 and res2.status}"
            page.get_by_role("heading", name="Active Learning Workbench", exact=False).wait_for(timeout=10000)
            assert page.locator(".plate svg").count() >= 1, "Expected conceptual SVG plates in /learn.html"
            page.get_by_role("tab", name="Layer 2 · Analogy & Transfer Check").first.click()
            page.get_by_text("Where this stops matching").first.wait_for(timeout=10000)
            page.get_by_role("tab", name="Layer 3 · Formal Terms & Provenance").first.click()
            page.get_by_text("Formal terms anchored to plain meanings").first.wait_for(timeout=10000)
            print("PASS /learn.html upgraded Illustrated Signal-Desk Active Learning Workbench", flush=True)

            browser.close()
    finally:
        server.shutdown()

    if errors:
        print("E2E ERRORS:", errors, file=sys.stderr)
        return 1
    print("ALL E2E CHECKS PASSED (0 console errors, 0 page errors, 0 HTTP 4xx/5xx)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
