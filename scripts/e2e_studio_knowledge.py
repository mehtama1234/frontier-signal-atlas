#!/usr/bin/env python3
"""Playwright E2E verification for the new Signal-Desk Studio knowledge workspaces (/courses, /playground, /constellation, /papers)."""
from __future__ import annotations

import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "platform" / "frontend"
ROUTES = ["/courses", "/landscape", "/playground", "/constellation", "/papers"]


def pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def wait_for_server(base: str, timeout: float = 25.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{base}/courses", timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.4)
    raise RuntimeError("Next.js server did not start in time")


def main() -> int:
    port = pick_free_port()
    base = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        ["npx", "next", "start", "-p", str(port), "-H", "127.0.0.1"],
        cwd=FRONTEND,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    errors: list[str] = []
    try:
        wait_for_server(base)
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--disable-dev-shm-usage", "--disable-gpu"])
            for vp_name, vp in [("desktop", {"width": 1280, "height": 900}), ("mobile", {"width": 390, "height": 844})]:
                page = browser.new_page(viewport=vp)
                page.on("pageerror", lambda exc: errors.append(f"[{vp_name}] pageerror: {exc}"))
                for route in ROUTES:
                    resp = page.goto(f"{base}{route}", wait_until="domcontentloaded")
                    if not resp or resp.status != 200:
                        errors.append(f"[{vp_name}] {route}: HTTP {resp.status if resp else 'none'}")
                page.close()

            # Interactive checks on desktop
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.on("pageerror", lambda exc: errors.append(f"[interactive] pageerror: {exc}"))

            # 1. /courses: Editorial theme toggle, SVG Concept Illustration, Deep Survey tab, corpus search, Layer 2 rubric + Layer 3
            page.goto(f"{base}/courses", wait_until="domcontentloaded")
            page.wait_for_selector('[data-testid="concept-mechanism-diagram"]', timeout=10000)
            if page.get_by_test_id("concept-mechanism-diagram").count() != 1:
                errors.append("/courses: ConceptMechanismDiagram SVG illustration did not render on Layer 1")
            page.get_by_test_id("toggle-editorial-theme").click()
            page.get_by_test_id("corpus-search-input").fill("minimax")
            page.wait_for_selector('[data-testid="corpus-search-results"]', timeout=5000)
            if page.get_by_test_id("corpus-search-results").count() != 1:
                errors.append("/courses: corpus search did not return results for 'minimax'")
            page.get_by_test_id("corpus-search-input").fill("")
            page.get_by_test_id("layer-tab-2").click()
            page.get_by_test_id("btn-unlock-rubric").click()
            if page.get_by_test_id("transfer-rubric").count() != 1:
                errors.append("/courses: transfer rubric did not unlock")
            page.get_by_test_id("grade-strong").click()
            page.get_by_test_id("layer-tab-3").click()
            if page.get_by_test_id("layer-3-panel").count() != 1:
                errors.append("/courses: Layer 3 panel did not render")
            if page.get_by_test_id("layer-tab-4").count() == 1:
                page.get_by_test_id("layer-tab-4").click()
                if page.get_by_test_id("layer-4-panel").count() != 1:
                    errors.append("/courses: Layer 4 Deep Survey panel did not render")
            else:
                errors.append("/courses: expected Layer 4 Deep Survey tab on MIT 14.12 default packet")

            # 2. /playground: URL-synced preset (?lab=cartel&preset=break) + all 6 interactive SVG labs
            page.goto(f"{base}/playground?lab=cartel&preset=break", wait_until="domcontentloaded")
            page.wait_for_selector('[data-testid="lab-svg"]')
            readout = page.get_by_test_id("lab-readout").inner_text()
            if "unravels" not in readout:
                errors.append(f"/playground?lab=cartel&preset=break: expected unravels readout, got '{readout}'")
            for lab_id in ["search-proxy", "auction", "cartel", "mpc", "attention-io", "kuramoto"]:
                page.get_by_test_id(f"select-lab-{lab_id}").click()
                if page.get_by_test_id("lab-svg").count() != 1:
                    errors.append(f"/playground: lab '{lab_id}' did not render live SVG chart")
                page.get_by_test_id("btn-break-theorem").click()
                banner = page.get_by_test_id("lab-regime-banner").inner_text()
                if "Triggered" not in banner:
                    errors.append(f"/playground ({lab_id}): expected Triggered banner, got '{banner}'")

            # 3. /constellation: verify SVG Bezier causal curves (> 20 paths) + AgentOS inspector update
            page.goto(f"{base}/constellation", wait_until="domcontentloaded")
            page.wait_for_selector('[data-testid="constellation-svg"] path', state="attached", timeout=10000)
            svg_paths = page.locator('[data-testid="constellation-svg"] path').count()
            if svg_paths <= 20:
                errors.append(f"/constellation: expected > 20 Bezier SVG paths, got {svg_paths}")
            page.get_by_test_id("node-ns-AgentOS").click()
            insp = page.get_by_test_id("constellation-inspector").inner_text()
            if "AgentOS" not in insp:
                errors.append(f"/constellation: inspector did not update to AgentOS: '{insp}'")

            browser.close()
    finally:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except ProcessLookupError:
                pass

    if errors:
        for e in errors:
            print(f"E2E ERROR: {e}", file=sys.stderr)
        return 1
    print(f"e2e_studio_knowledge: {len(ROUTES)} Studio workspaces verified at desktop+mobile + 6 SVG simulators, URL presets, Bezier Constellation ({svg_paths} paths), Editorial/Deep Survey/course-packet search (0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
