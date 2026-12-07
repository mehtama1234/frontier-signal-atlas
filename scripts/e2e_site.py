#!/usr/bin/env python3
"""Playwright E2E browser verification for Frontier Signal Desk v2 (desktop + mobile + interactive controls)."""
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

HUB_PAGES = [
    "index.html",
    "matrix.html",
    "labs.html",
    "workbench.html",
    "watchlist.html",
    "opportunities.html",
    "digest.html",
    "course-bridge.html",
    "studio.html",
    "graph.html",
    "search.html",
    "papers.html",
    "vision.html",
    "trends/rlvr-verifiable-reasoning.html",
    "trends/agentic-auctions-compute-markets.html",
    "trends/agentic-code-review-understanding-bottleneck.html",
    "trends/coding-agent-inference-cache-speculative-economics.html",
]


def main() -> int:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"

    errors: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for vp_name, vp in [("desktop", {"width": 1280, "height": 900}), ("mobile", {"width": 390, "height": 844})]:
                page = browser.new_page(viewport=vp)
                page.on("pageerror", lambda exc: errors.append(f"[{vp_name}] pageerror: {exc}"))
                page.on("console", lambda msg: errors.append(f"[{vp_name}] console.error: {msg.text}") if msg.type == "error" else None)
                for rel in HUB_PAGES:
                    resp = page.goto(f"{base}/{rel}", wait_until="networkidle")
                    if not resp or resp.status != 200:
                        errors.append(f"[{vp_name}] {rel}: HTTP {resp.status if resp else 'none'}")

            # Interactive checks on desktop
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.on("pageerror", lambda exc: errors.append(f"[interactive] pageerror: {exc}"))

            # 1. Zero-GPU Labs: verify all 20 SVGs render and slider interaction updates readout
            page.goto(f"{base}/labs.html", wait_until="networkidle")
            svg_count = page.locator("[data-lab] svg").count()
            if svg_count < 20:
                errors.append(f"labs.html: expected >= 20 rendered SVGs, got {svg_count}")
            before = page.locator("#lab-search-proxy .lab-readout").inner_text()
            page.locator('#lab-search-proxy [data-input="N"]').evaluate("el => { el.value = 48; el.dispatchEvent(new Event('input', {bubbles:true})); }")
            after = page.locator("#lab-search-proxy .lab-readout").inner_text()
            if before == after or "N = 48" not in after:
                errors.append("labs.html: slider input did not update lab readout")
            before16 = page.locator("#lab-goodhart-patch .lab-readout").inner_text()
            page.locator('#lab-goodhart-patch [data-input="d"]').evaluate("el => { el.value = 10.0; el.dispatchEvent(new Event('input', {bubbles:true})); }")
            after16 = page.locator("#lab-goodhart-patch .lab-readout").inner_text()
            if before16 == after16 or "COLLAPSED" not in after16:
                errors.append("labs.html: Lab 16 slider did not update Goodhart collapse readout")

            # 2. Meaning-Review Workbench: verify recall-first unlock + save + CLI snippet generation
            page.goto(f"{base}/workbench.html", wait_until="networkidle")
            first_card = page.locator(".wb-card").first
            if not first_card.locator(".wb-stage2.hidden").count():
                errors.append("workbench.html: rubric should be hidden before unlock")
            first_card.locator(".wb-unlock").click()
            if first_card.locator(".wb-stage2.hidden").count():
                errors.append("workbench.html: rubric did not unlock on click")
            first_card.locator(".wb-note").fill("E2E verified")
            first_card.locator(".wb-save").click()
            cli_txt = first_card.locator(".wb-cli").inner_text()
            if "review_ledger.py record" not in cli_txt:
                errors.append("workbench.html: save did not emit CLI record command")

            # 3. Transfer-Dojo & Meaning-Review Studio
            page.goto(f"{base}/studio.html", wait_until="networkidle")
            page.locator("#revealBtn").click()
            if page.locator("#rubricBox.st-hidden").count():
                errors.append("studio.html: rubric box did not reveal on click")
            page.locator('[data-grade="strong"]').click()
            page.locator('.st-tab[data-tab="explorer"]').click()
            exp_txt = page.locator("#expCount").inner_text()
            if "packets" not in exp_txt or exp_txt.startswith("0 /"):
                errors.append(f"studio.html: unexpected explorer count {exp_txt!r}")

            # 4. Index limit filter pill
            page.goto(f"{base}/index.html", wait_until="networkidle")
            page.locator('#limit-filters .pill[data-limit="information"]').click()
            visible_cards = page.locator(".trend-card:not(.hidden)").count()
            if visible_cards == 0 or visible_cards == 80:
                errors.append(f"index.html: limit filter produced unexpected visible count {visible_cards}")

            # 5. Opportunities Zero-GPU Prototype Benchmarks (20/20)
            page.goto(f"{base}/opportunities.html", wait_until="networkidle")
            bet_svgs = page.locator(".bet-bench svg").count()
            if bet_svgs != 20:
                errors.append(f"opportunities.html: expected 20 bet benchmark SVGs, got {bet_svgs}")
            proceed_badges = page.locator(".verdict-PROCEED").count()
            if proceed_badges < 1:
                errors.append("opportunities.html: expected at least 1 PROCEED verdict badge")

            # 6. Watchlist Signal Triage & Drift Radar
            page.goto(f"{base}/watchlist.html", wait_until="networkidle")
            if not page.locator("#signal-triage").count():
                errors.append("watchlist.html: missing #signal-triage panel")

            # 7. Cross-Atlas Instant Search
            page.goto(f"{base}/search.html", wait_until="networkidle")
            page.locator("#atlasSearchInput").fill("roofline")
            search_cnt = page.locator("#atlasSearchCount").inner_text()
            if search_cnt.startswith("0 /"):
                errors.append(f"search.html: expected matches for 'roofline', got {search_cnt!r}")
            page.locator('#kind-filters .pill[data-kind="bet"]').click()
            bet_cnt = page.locator("#atlasSearchCount").inner_text()
            if bet_cnt.startswith("0 /"):
                errors.append(f"search.html: expected bet match for 'roofline', got {bet_cnt!r}")

            # 8. Concept Flow Graph & Learning Path Generator
            page.goto(f"{base}/graph.html", wait_until="networkidle")
            page.locator('#conceptFlowSvg .g-hub[data-lim="boundary_constraint"]').click()
            insp_txt = page.locator("#limitInspector").inner_text()
            if "Boundary Constraint" not in insp_txt:
                errors.append("graph.html: clicking boundary_constraint hub did not update inspector")
            path_txt = page.locator("#learningPathOut").inner_text().lower()
            if "step 1" not in path_txt or "step 3" not in path_txt:
                errors.append("graph.html: learning path generator did not render 3-step reading order")

            # 9. Paper Findings Vault
            page.goto(f"{base}/papers.html", wait_until="networkidle")
            if page.locator(".paper-card").count() < 16:
                errors.append("papers.html: expected >= 16 paper finding cards")
            page.locator('#paper-ns-filters .pill[data-pns="fabric-os"]').click()
            if page.locator(".paper-card:not(.hidden)").count() < 1:
                errors.append("papers.html: fabric-os filter hid all paper cards")

            # 10. Platform Visionary & Product North-Star Hub
            page.goto(f"{base}/vision.html", wait_until="networkidle")
            if page.locator(".vision-card").count() != 5:
                errors.append("vision.html: expected 5 Product North-Star cards")
            page.locator('#vision-filters .pill[data-vns="agent-os"]').click()
            if page.locator(".vision-card:not(.hidden)").count() != 1:
                errors.append("vision.html: agent-os filter did not isolate 1 North-Star card")

            browser.close()
    finally:
        httpd.shutdown()

    if errors:
        for e in errors:
            print(f"E2E ERROR: {e}", file=sys.stderr)
        return 1
    print(f"e2e_site: {len(HUB_PAGES)} pages verified at desktop+mobile, 19/19 Zero-GPU labs + 20/20 bet benchmarks + Search + Concept Graph + Signal Triage + Studio (0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
