#!/usr/bin/env python3
"""Live Headless Chromium E2E Route Verifier for Frontier Signal Atlas.

Starts the built Next.js production server (`npx next start -H 127.0.0.1 -p <port>`)
in `platform/frontend`, waits for HTTP 200 on `/overview`, and visits all 8 flagship
routes at both desktop (`1280x800`) and mobile (`375x812`) viewports using headless
Chromium via Playwright (`--disable-dev-shm-usage`).

For every route and viewport, asserts:
1. HTTP 200 response
2. 0 uncaught `pageerror`s
3. 0 horizontal overflow (`scrollWidth <= clientWidth + 2`)

Prints a summary table and exits 0 if all checks pass, or 1 on any failure.
"""
from __future__ import annotations

import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, TimeoutError as PlaywrightTimeoutError, sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = REPO_ROOT / "platform" / "frontend"

FLAGSHIP_ROUTES: tuple[str, ...] = (
    "/overview",
    "/floor",
    "/studio",
    "/landscape",
    "/conference",
    "/curriculum",
    "/prototypes",
    "/blind",
)

VIEWPORTS: tuple[tuple[str, int, int], ...] = (
    ("desktop", 1280, 800),
    ("mobile", 375, 812),
)


@dataclass
class RouteCheckResult:
    route: str
    viewport: str
    width: int
    height: int
    http_status: int | None
    page_errors: list[str]
    scroll_width: int
    client_width: int
    nav_error: str | None = None

    @property
    def overflow_ok(self) -> bool:
        return self.nav_error is None and self.scroll_width <= self.client_width + 2

    @property
    def passed(self) -> bool:
        return (
            self.nav_error is None
            and self.http_status == 200
            and len(self.page_errors) == 0
            and self.overflow_ok
        )


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _terminate_process_group(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is not None:
        return
    try:
        pgid = os.getpgid(proc.pid)
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return
    except Exception:
        proc.terminate()

    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            pgid = os.getpgid(proc.pid)
            os.killpg(pgid, signal.SIGKILL)
        except ProcessLookupError:
            return
        except Exception:
            proc.kill()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass


def _wait_for_http_200(
    url: str,
    proc: subprocess.Popen[bytes],
    stderr_file: Any,
    timeout: float = 30.0,
) -> None:
    deadline = time.monotonic() + timeout
    last_error: str | None = None
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            stderr_file.seek(0)
            stderr_tail = stderr_file.read().decode("utf-8", errors="replace")[-1000:]
            raise RuntimeError(
                f"Next.js server exited early with code {proc.returncode}.\n{stderr_tail}"
            )
        try:
            with urllib.request.urlopen(url, timeout=2.0) as resp:
                status = int(resp.status)
                if status == 200:
                    return
                last_error = f"HTTP {status}"
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code}"
        except Exception as exc:
            last_error = str(exc)
        time.sleep(0.25)

    stderr_file.seek(0)
    stderr_tail = stderr_file.read().decode("utf-8", errors="replace")[-1000:]
    raise RuntimeError(
        f"Timed out waiting for {url} to return HTTP 200 (last error: {last_error}).\n{stderr_tail}"
    )


def _check_route_viewport(
    browser: Browser,
    base_url: str,
    route: str,
    viewport_label: str,
    width: int,
    height: int,
) -> RouteCheckResult:
    context = browser.new_context(viewport={"width": width, "height": height})
    page = context.new_page()
    page_errors: list[str] = []
    page.on("pageerror", lambda exc: page_errors.append(str(exc)))

    http_status: int | None = None
    scroll_width = 0
    client_width = 0
    nav_error: str | None = None

    try:
        response = page.goto(f"{base_url}{route}", wait_until="load", timeout=30_000)
        http_status = int(response.status) if response is not None else None
        try:
            page.wait_for_load_state("networkidle", timeout=10_000)
        except PlaywrightTimeoutError:
            page.wait_for_timeout(500)

        dims = page.evaluate(
            """() => ({
                scrollWidth: document.documentElement.scrollWidth,
                clientWidth: document.documentElement.clientWidth,
            })"""
        )
        scroll_width = int(dims["scrollWidth"])
        client_width = int(dims["clientWidth"])
    except Exception as exc:
        nav_error = str(exc)
    finally:
        context.close()

    return RouteCheckResult(
        route=route,
        viewport=viewport_label,
        width=width,
        height=height,
        http_status=http_status,
        page_errors=page_errors,
        scroll_width=scroll_width,
        client_width=client_width,
        nav_error=nav_error,
    )


def _print_summary_table(results: list[RouteCheckResult]) -> None:
    headers = ("Route", "Viewport", "HTTP", "PageErrors", "Overflow (scroll/client)", "Status")
    rows: list[tuple[str, str, str, str, str, str]] = []
    for r in results:
        vp_str = f"{r.viewport} ({r.width}x{r.height})"
        http_str = str(r.http_status) if r.http_status is not None else "ERR"
        err_str = str(len(r.page_errors))
        if r.nav_error is not None:
            ov_str = "N/A"
        else:
            ov_flag = "OK" if r.overflow_ok else "OVERFLOW"
            ov_str = f"{r.scroll_width}/{r.client_width} ({ov_flag})"
        status_str = "PASS" if r.passed else "FAIL"
        rows.append((r.route, vp_str, http_str, err_str, ov_str, status_str))

    widths = [
        max(len(headers[i]), *(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"

    print(sep)
    print(fmt.format(*headers))
    print(sep)
    for row in rows:
        print(fmt.format(*row))
    print(sep)

    failures = [r for r in results if not r.passed]
    if failures:
        print("\nFAILURES:", file=sys.stderr)
        for r in failures:
            reasons: list[str] = []
            if r.nav_error is not None:
                reasons.append(f"navigation error: {r.nav_error}")
            if r.http_status != 200:
                reasons.append(f"HTTP status={r.http_status}")
            if r.page_errors:
                reasons.append(f"pageerrors={r.page_errors}")
            if r.nav_error is None and not r.overflow_ok:
                reasons.append(
                    f"horizontal overflow: scrollWidth={r.scroll_width} > clientWidth+2={r.client_width + 2}"
                )
            print(
                f"  - {r.route} [{r.viewport} {r.width}x{r.height}]: " + "; ".join(reasons),
                file=sys.stderr,
            )


def main() -> int:
    next_build_dir = FRONTEND_DIR / ".next"
    if not next_build_dir.is_dir():
        print(
            f"ERROR: Next.js production build not found at {next_build_dir}. "
            "Run `npm run build` in platform/frontend first.",
            file=sys.stderr,
        )
        return 1

    port = int(os.environ.get("ATLAS_E2E_PORT", "0")) or _free_port()
    base_url = f"http://127.0.0.1:{port}"
    results: list[RouteCheckResult] = []

    with tempfile.TemporaryFile() as stderr_file:
        server = subprocess.Popen(
            ["npx", "next", "start", "-H", "127.0.0.1", "-p", str(port)],
            cwd=FRONTEND_DIR,
            env={**os.environ, "NODE_ENV": "production"},
            stdout=subprocess.DEVNULL,
            stderr=stderr_file,
            start_new_session=True,
        )
        try:
            _wait_for_http_200(f"{base_url}/overview", proc=server, stderr_file=stderr_file)

            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    headless=True,
                    args=["--disable-dev-shm-usage"],
                )
                try:
                    for route in FLAGSHIP_ROUTES:
                        for vp_label, width, height in VIEWPORTS:
                            result = _check_route_viewport(
                                browser=browser,
                                base_url=base_url,
                                route=route,
                                viewport_label=vp_label,
                                width=width,
                                height=height,
                            )
                            results.append(result)
                finally:
                    browser.close()
        finally:
            _terminate_process_group(server)

    _print_summary_table(results)
    passed_count = sum(1 for r in results if r.passed)
    total_count = len(results)
    if passed_count == total_count:
        print(f"ALL {total_count}/{total_count} FRONTEND ROUTE E2E CHECKS PASSED!")
        return 0

    print(
        f"FRONTEND ROUTE E2E FAILED: {passed_count}/{total_count} checks passed.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
