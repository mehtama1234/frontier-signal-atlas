#!/usr/bin/env python3
"""Playwright E2E verification for the new Signal-Desk Studio knowledge workspaces (/courses, /playground, /constellation, /papers)."""
from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "platform" / "frontend"
PORT = 3417
BASE = f"http://127.0.0.1:{PORT}"
ROUTES = ["/courses", "/playground", "/constellation", "/papers"]


def wait_for_server(timeout: float = 25.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{BASE}/courses", timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.4)
    raise RuntimeError("Next.js server did not start in time")


def main() -> int:
    proc = subprocess.Popen(
        ["npx", "next", "start", "-p", str(PORT), "-H", "127.0.0.1"],
        cwd=FRONTEND,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    errors: list[str] = []
    try:
        wait_for_server()
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for vp_name, vp in [("desktop", {"width": 1280, "height": 900}), ("mobile", {"width": 390, "height": 844})]:
                page = browser.new_page(viewport=vp)
                page.on("pageerror", lambda exc: errors.append(f"[{vp_name}] pageerror: {exc}"))
                for route in ROUTES:
                    resp = page.goto(f"{BASE}{route}", wait_until="domcontentloaded")
                    if not resp or resp.status != 200:
                        errors.append(f"[{vp_name}] {route}: HTTP {resp.status if resp else 'none'}")

            # Interactive checks on desktop
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.on("pageerror", lambda exc: errors.append(f"[interactive] pageerror: {exc}"))

            # 1. /courses: switch Layer 1 -> Layer 2 -> unlock rubric -> Layer 3
            page.goto(f"{BASE}/courses", wait_until="domcontentloaded")
            page.get_by_test_id("layer-tab-2").click()
            page.get_by_test_id("btn-unlock-rubric").click()
            if page.get_by_test_id("transfer-rubric").count() != 1:
                errors.append("/courses: transfer rubric did not unlock")
            page.get_by_test_id("grade-strong").click()
            page.get_by_test_id("layer-tab-3").click()
            if page.get_by_test_id("layer-3-panel").count() != 1:
                errors.append("/courses: Layer 3 panel did not render")

            # 2. /playground: click Break the Theorem and verify regime flips
            page.goto(f"{BASE}/playground", wait_until="domcontentloaded")
            page.get_by_test_id("btn-break-theorem").click()
            banner = page.get_by_test_id("lab-regime-banner").inner_text()
            if "Triggered" not in banner:
                errors.append(f"/playground: expected Triggered banner, got '{banner}'")
            page.get_by_test_id("select-lab-cartel").click()
            page.get_by_test_id("btn-break-theorem").click()
            readout = page.get_by_test_id("lab-readout").inner_text()
            if "unravels" not in readout:
                errors.append(f"/playground cartel: expected unravels readout, got '{readout}'")

            # 3. /constellation: click AgentOS and verify inspector updates
            page.goto(f"{BASE}/constellation", wait_until="domcontentloaded")
            page.get_by_test_id("node-ns-AgentOS").click()
            insp = page.get_by_test_id("constellation-inspector").inner_text()
            if "AgentOS" not in insp:
                errors.append(f"/constellation: inspector did not update to AgentOS: '{insp}'")

            browser.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

    if errors:
        for e in errors:
            print(f"E2E ERROR: {e}", file=sys.stderr)
        return 1
    print(f"e2e_studio_knowledge: {len(ROUTES)} Studio workspaces verified at desktop+mobile + interactive 3-Layer Reader, Break-the-Theorem Playground, and Constellation (0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
