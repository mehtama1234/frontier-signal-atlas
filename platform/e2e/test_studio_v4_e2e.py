#!/usr/bin/env python3
"""Live Full-Stack Browser E2E Verification of Signal-Desk Studio (v4).

Spawns isolated backend (uvicorn on :18000 with temp SQLite DB) and
frontend (next start on :13000 proxying /api/* to :18000), runs headless
Chromium via Playwright across all 5 surfaces, and tears down cleanly.
"""

from __future__ import annotations

import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import Page, sync_playwright
from verify_agentos_process_restart import roofline_plan_input

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "platform" / "backend"
FRONTEND_DIR = ROOT / "platform" / "frontend"

BACKEND_PORT = int(os.environ.get("E2E_BACKEND_PORT", "18000"))
FRONTEND_PORT = int(os.environ.get("E2E_FRONTEND_PORT", "13000"))
BACKEND_URL = f"http://127.0.0.1:{BACKEND_PORT}"
FRONTEND_URL = f"http://127.0.0.1:{FRONTEND_PORT}"


def wait_for_http(url: str, timeout_s: float = 45.0) -> None:
    deadline = time.monotonic() + timeout_s
    last_err: Exception | None = None
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2.0) as resp:
                if 200 <= resp.status < 400:
                    return
        except Exception as exc:  # noqa: BLE001
            last_err = exc
        time.sleep(0.4)
    raise RuntimeError(f"Timed out waiting for {url}: {last_err}")


def terminate_process_tree(proc: subprocess.Popen[str] | None, name: str) -> None:
    if proc is None or proc.poll() is not None:
        return
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        proc.wait(timeout=8)
    except Exception:  # noqa: BLE001
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            proc.wait(timeout=4)
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] failed to kill {name}: {exc}", file=sys.stderr)


def start_tcp_forwarder(listen_port: int, target_port: int) -> tuple[socket.socket, threading.Event]:
    """Forward 127.0.0.1:listen_port -> 127.0.0.1:target_port for Next.js baked rewrite."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", listen_port))
    srv.listen(64)
    srv.settimeout(0.5)
    stop_evt = threading.Event()

    def pipe(src: socket.socket, dst: socket.socket) -> None:
        try:
            while not stop_evt.is_set():
                data = src.recv(65536)
                if not data:
                    break
                dst.sendall(data)
        except OSError:
            pass
        finally:
            try:
                dst.shutdown(socket.SHUT_WR)
            except OSError:
                pass

    def serve() -> None:
        while not stop_evt.is_set():
            try:
                client, _ = srv.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            try:
                upstream = socket.create_connection(("127.0.0.1", target_port), timeout=5.0)
                upstream.settimeout(None)
                client.settimeout(None)
                threading.Thread(target=pipe, args=(client, upstream), daemon=True).start()
                threading.Thread(target=pipe, args=(upstream, client), daemon=True).start()
            except OSError:
                client.close()

    threading.Thread(target=serve, daemon=True).start()
    return srv, stop_evt


def attach_error_listeners(page: Page) -> tuple[list[str], list[str], list[str]]:
    console_errors: list[str] = []
    page_errors: list[str] = []
    http_errors: list[str] = []

    page.on(
        "console",
        lambda msg: console_errors.append(f"[{msg.type}] {msg.text}")
        if msg.type == "error"
        else None,
    )
    page.on("pageerror", lambda exc: page_errors.append(str(exc)))
    page.on(
        "response",
        lambda res: http_errors.append(f"{res.status} {res.url}")
        if res.status >= 400
        else None,
    )
    return console_errors, page_errors, http_errors


def seed_watchlist_fallback(db_path: Path) -> None:
    """Keep the Atlas E2E usable when CI cannot check out private watchlist data."""
    sys.path.insert(0, str(BACKEND_DIR))
    from sqlalchemy import create_engine, func, select
    from sqlalchemy.orm import Session

    from app.db.models import WatchlistSignal
    from app.db.session import Base

    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            if db.scalar(select(func.count()).select_from(WatchlistSignal)) == 0:
                db.add(
                    WatchlistSignal(
                        id="SIG-CI-01",
                        theme_slug="ci-fallback-theme",
                        kpi="test_kpi",
                        baseline_dec_2026="10%",
                        bull_confirmation_2027=">= 20%",
                        bear_disproof_2027="< 10%",
                        cadence="monthly",
                        status="watching",
                    )
                )
                db.commit()
    finally:
        engine.dispose()


def test_decision_desk(page: Page) -> None:
    print("-> [1/5] Testing / (Decision Desk)...")
    page.goto(f"{FRONTEND_URL}/", wait_until="networkidle")
    page.get_by_role("heading", name="Can we route routine extraction to a cheaper model?").wait_for()

    load_btn = page.get_by_role("button", name="Load Cascade v4")
    load_btn.wait_for(state="visible")
    with page.expect_response(
        lambda r: "/api/v1/decisions/extraction/published-v4" in r.url and r.request.method == "POST"
    ) as resp_info:
        load_btn.click()
    assert resp_info.value.status == 200, f"published-v4 returned {resp_info.value.status}"

    page.get_by_text("59 of 60 passed").first.wait_for(timeout=15000)
    body_text = page.locator("body").inner_text()
    assert "59 of 60 passed" in body_text, "Expected '59 of 60 passed' in Decision Desk after loading Cascade v4"
    has_savings_pct = "62.3%" in body_text
    result_cards = [el.inner_text().replace("\n", " | ") for el in page.locator(".decision-grid .result").all()]
    print(f"   PASS: / rendered Cascade v4 ('59 of 60 passed', 62.3%_present={has_savings_pct}): {result_cards[:2]}")


def test_blind_review(page: Page) -> None:
    print("-> [2/5] Testing /blind (Blind Review)...")
    page.goto(f"{FRONTEND_URL}/blind", wait_until="networkidle")
    page.get_by_role("heading", name="Blinded extraction review").wait_for()
    comp_input = page.get_by_label("Comparison ID")
    reviewer_input = page.get_by_label("Blind-review alias")
    start_btn = page.get_by_role("button", name="Start review")

    comp_input.wait_for(state="visible")
    reviewer_input.wait_for(state="visible")
    start_btn.wait_for(state="visible")
    assert start_btn.is_disabled(), "Start review should be disabled before blind-review alias is entered"

    reviewer_input.fill("E2E Reviewer")
    assert not start_btn.is_disabled(), "Start review should enable once blind-review alias is entered"
    print("   PASS: /blind loaded cleanly with blind review controls")


def test_fabric(page: Page) -> None:
    print("-> [3/5] Testing /fabric (FabricOS)...")
    page.goto(f"{FRONTEND_URL}/fabric", wait_until="networkidle")
    page.get_by_role("heading", name="Inference & rollout fabric").wait_for()
    page.get_by_role("heading", name="Speculative decoding (0.5B→7B vs 1.5B→7B)").wait_for()

    # Trigger 1.5B->7B simulation and wait for backend response
    btn_15b = page.get_by_role("button", name="1.5B→7B")
    btn_05b = page.get_by_role("button", name="0.5B→7B")
    btn_15b.wait_for(state="visible")
    btn_05b.wait_for(state="visible")

    with page.expect_response(
        lambda r: "/api/v1/fabric/speculative/simulate" in r.url and r.status == 200
    ) as sim_15b:
        btn_15b.click()
    data_15b = sim_15b.value.json()
    assert "decode_speedup" in data_15b and data_15b["decode_speedup"] > 0
    assert "regime" in data_15b and data_15b["regime"]

    # Also test 0.5B->7B simulation
    with page.expect_response(
        lambda r: "/api/v1/fabric/speculative/simulate" in r.url and r.status == 200
    ) as sim_05b:
        btn_05b.click()
    data_05b = sim_05b.value.json()
    assert "decode_speedup" in data_05b and data_05b["decode_speedup"] > 0
    assert "regime" in data_05b and data_05b["regime"]

    spec_panel = page.locator("section.panel", has_text="Speculative decoding (0.5B→7B vs 1.5B→7B)")
    regime_tag = spec_panel.locator("span.tag").inner_text().strip()
    assert regime_tag and regime_tag.lower() != "calculating", f"Unexpected regime tag: {regime_tag!r}"

    decode_card = spec_panel.locator(".card", has_text="Decode speedup").locator(".metric").inner_text().strip()
    assert decode_card.endswith("×") and decode_card != "—", f"Unexpected decode_speedup metric: {decode_card!r}"
    print(f"   PASS: /fabric Speculative Decoding rendered decode_speedup={decode_card}, regime={regime_tag!r}")


def test_atlas_watchlist(page: Page) -> None:
    print("-> [4/5] Testing /atlas (AtlasOS)...")
    page.goto(f"{FRONTEND_URL}/atlas", wait_until="networkidle")
    page.get_by_role("heading", name="Evidence radar").wait_for()

    watchlist_tab = page.get_by_role("button", name="2027 watchlist")
    watchlist_tab.click()
    page.get_by_role("heading", name="Watchlist signal evaluator").wait_for()

    signal_select = page.get_by_label("Evaluate signal")
    signal_select.wait_for(state="visible")
    # Pick the first option's value
    first_signal_id = signal_select.locator("option").first.get_attribute("value")
    assert first_signal_id, "Expected at least one WatchlistSignal option"
    original_status = page.get_by_label(f"Status {first_signal_id}").input_value()

    status_select = page.get_by_label("Evaluation status")
    status_select.select_option("confirmed")
    page.get_by_label("Observed value").fill("2.85")
    page.get_by_label("Observed unit").fill("tok/step")
    page.get_by_role("textbox", name="Evidence", exact=True).fill("E2E verification run")
    page.get_by_label("Evidence source URL").fill("https://example.test/e2e/watchlist")
    page.get_by_label("Evaluator name").fill("atlas-e2e")

    with page.expect_response(
        lambda r: "/api/v1/atlas/watchlist/evaluate" in r.url and r.request.method == "POST"
    ) as eval_resp:
        page.get_by_role("button", name="Record candidate observation").click()
    assert eval_resp.value.status == 200, f"watchlist/evaluate returned {eval_resp.value.status}"

    page.locator("span.tag", has_text=f"{first_signal_id}:").wait_for(timeout=10000)
    card_select = page.get_by_label(f"Status {first_signal_id}")
    assert card_select.input_value() == original_status, (
        f"Candidate evaluation must not change published status: expected {original_status!r}, "
        f"got {card_select.input_value()!r}"
    )
    candidate = page.get_by_label("Recent candidate observations")
    candidate.get_by_text("Candidate confirmed", exact=True).wait_for(timeout=10000)
    candidate.get_by_text("candidate unverified", exact=True).wait_for()
    candidate.get_by_text("2.85 tok/step", exact=True).wait_for()
    candidate.get_by_text("E2E verification run", exact=True).wait_for()
    assert candidate.get_by_role("link", name="Open evidence source").get_attribute("href") == (
        "https://example.test/e2e/watchlist"
    )

    # Reload and verify the candidate event persists without promoting its signal.
    page.reload(wait_until="networkidle")
    page.get_by_role("button", name="2027 watchlist").click()
    page.get_by_role("heading", name="Watchlist signal evaluator").wait_for()
    persisted_select = page.get_by_label(f"Status {first_signal_id}")
    persisted_select.wait_for(state="visible")
    assert persisted_select.input_value() == original_status, (
        f"Expected published status {original_status!r} after reload, got {persisted_select.input_value()!r}"
    )
    persisted_candidate = page.get_by_label("Recent candidate observations")
    persisted_candidate.get_by_text("E2E verification run", exact=True).wait_for()
    persisted_candidate.get_by_text("candidate unverified", exact=True).wait_for()
    print(f"   PASS: /atlas persisted a reviewable candidate for '{first_signal_id}' without changing published status")


def test_agents(page: Page) -> None:
    print("-> [5/5] Testing /agents (AgentOS)...")
    page.goto(f"{FRONTEND_URL}/agents", wait_until="networkidle")
    page.get_by_role("heading", name="Virtual departments").wait_for()

    theme_response = page.request.get(
        f"{BACKEND_URL}/api/v1/atlas/themes?repo_id=frontier-signal-atlas"
    )
    assert theme_response.status == 200, theme_response.text()
    atlas_theme = theme_response.json()[0]

    blueprint_select = page.locator("select").first
    blueprint_select.select_option("research-paper-to-mml")

    launch_btn = page.get_by_role("button", name="Launch virtual department")
    launch_btn.wait_for(state="visible")
    with page.expect_response(
        lambda r: "/api/v1/departments/runs" in r.url and r.request.method == "POST"
    ) as launch_resp:
        launch_btn.click()
    assert launch_resp.value.status in (200, 201), f"Launch returned {launch_resp.value.status}"

    # Wait for human meaning_review gate button
    approve_btn = page.get_by_role("button", name="Approve human gate")
    approve_btn.wait_for(state="visible", timeout=30000)

    with page.expect_response(
        lambda r: "/approve" in r.url and r.request.method == "POST"
    ) as approve_resp:
        approve_btn.click()
    assert approve_resp.value.status == 200, f"Approve gate returned {approve_resp.value.status}"

    # Wait for run status tag in Department DAG panel to become 'completed'
    dag_panel = page.locator("section.panel", has_text="Department DAG")
    dag_panel.locator("span.tag", has_text="completed").wait_for(timeout=30000)
    print("   PASS: /agents launched research-paper-to-mml, approved meaning_review gate, and completed")

    blueprint_select.select_option("roofline-plan-review")
    with page.expect_response(
        lambda r: "/atlas/contracts/evidence-bundles/" in r.url and r.request.method == "GET"
    ) as evidence_resp:
        page.get_by_label("Atlas evidence source").select_option(atlas_theme["id"])
    atlas_bundle = evidence_resp.value.json()
    page.get_by_text(atlas_bundle["sources"][0]["sha256"], exact=False).wait_for()
    page.get_by_label("Mission review input JSON").fill(
        json.dumps(roofline_plan_input(atlas_bundle))
    )
    with page.expect_response(
        lambda r: "/api/v1/departments/runs" in r.url and r.request.method == "POST"
    ) as review_resp:
        launch_btn.click()
    assert review_resp.value.status == 201, f"Plan review launch returned {review_resp.value.status}"
    review_request = json.loads(review_resp.value.request.post_data or "{}")
    assert review_request.get("blueprint_id") == "roofline-plan-review"
    assert review_request.get("input_contract", {}).get("mission_spec")
    assert review_request["input_contract"]["evidence_bundles"] == [atlas_bundle]
    review_run_id = review_resp.value.json()["id"]
    dag_panel.locator("span.tag", has_text="completed").wait_for(timeout=30000)
    detail_response = page.request.get(
        f"{BACKEND_URL}/api/v1/departments/runs/{review_run_id}",
        headers={"Authorization": "Bearer local-fixture"},
    )
    assert detail_response.status == 200, detail_response.text()
    review_detail = detail_response.json()
    review_contracts = {
        item["contract_type"]: item["contract"]
        for item in review_detail["platform_contracts"]
    }
    review_receipt = review_contracts["DecisionReceipt"]
    assert review_detail["status"] == "completed"
    assert review_receipt["decision"] == "hold" and review_receipt["claims_allowed"] is False
    assert review_detail["nodes"][-1]["output_json"]["execution_authorized"] is False
    print("   PASS: /agents launched read-only Roofline plan review and retained a hold receipt")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="signal_desk_e2e_") as tmpdir:
        db_path = Path(tmpdir) / "signal_desk_e2e.db"
        backend_log = Path(tmpdir) / "uvicorn.log"
        frontend_log = Path(tmpdir) / "next.log"

        backend_env = os.environ.copy()
        backend_env["DATABASE_URL"] = f"sqlite:///{db_path}"
        backend_env["PLATFORM_ENVIRONMENT"] = "local"
        backend_env["PLATFORM_AUTH_LOCAL_FIXTURE"] = "true"

        frontend_env = os.environ.copy()
        frontend_env["API_ORIGIN"] = BACKEND_URL
        frontend_env["NEXT_PUBLIC_API_BASE"] = f"{BACKEND_URL}/api/v1"

        backend_proc: subprocess.Popen[str] | None = None
        frontend_proc: subprocess.Popen[str] | None = None
        fwd_srv: socket.socket | None = None
        fwd_stop: threading.Event | None = None

        try:
            seed_watchlist_fallback(db_path)
            print(f"Starting uvicorn on {BACKEND_URL} with temp DB {db_path}...")
            with backend_log.open("w") as blog, frontend_log.open("w") as flog:
                backend_proc = subprocess.Popen(
                    [
                        sys.executable,
                        "-m",
                        "uvicorn",
                        "app.main:app",
                        "--host",
                        "127.0.0.1",
                        "--port",
                        str(BACKEND_PORT),
                    ],
                    cwd=str(BACKEND_DIR),
                    env=backend_env,
                    stdout=blog,
                    stderr=subprocess.STDOUT,
                    text=True,
                    start_new_session=True,
                )
                wait_for_http(f"{BACKEND_URL}/api/v1/health", timeout_s=45.0)
                print("Backend ready & seeded.")

                if BACKEND_PORT != 8000:
                    fwd_srv, fwd_stop = start_tcp_forwarder(8000, BACKEND_PORT)
                    print(f"Forwarding 127.0.0.1:8000 -> 127.0.0.1:{BACKEND_PORT} for Next.js rewrite.")

                print(f"Starting next start on {FRONTEND_URL} (API_ORIGIN={BACKEND_URL})...")
                frontend_proc = subprocess.Popen(
                    ["npx", "next", "start", "-H", "127.0.0.1", "-p", str(FRONTEND_PORT)],
                    cwd=str(FRONTEND_DIR),
                    env=frontend_env,
                    stdout=flog,
                    stderr=subprocess.STDOUT,
                    text=True,
                    start_new_session=True,
                )
                wait_for_http(f"{FRONTEND_URL}/", timeout_s=45.0)
                print("Frontend ready.")

            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=["--disable-dev-shm-usage"],
                )
                context = browser.new_context(viewport={"width": 1440, "height": 900})
                page = context.new_page()
                console_errors, page_errors, http_errors = attach_error_listeners(page)

                test_decision_desk(page)
                test_blind_review(page)
                test_fabric(page)
                test_atlas_watchlist(page)
                test_agents(page)

                browser.close()

            print("\n=== E2E Error Summary ===")
            print(f"Console errors: {len(console_errors)}")
            for err in console_errors:
                print(f"  CONSOLE: {err}")
            print(f"Page errors: {len(page_errors)}")
            for err in page_errors:
                print(f"  PAGEERROR: {err}")
            print(f"HTTP >=400 responses: {len(http_errors)}")
            for err in http_errors:
                print(f"  HTTP: {err}")

            if console_errors or page_errors or http_errors:
                return 1
            print("\nALL 5 SURFACES PASSED WITH 0 CONSOLE/PAGE/NETWORK ERRORS.")
            return 0

        except Exception as exc:
            print(f"\n[FAIL] E2E test failed: {exc}", file=sys.stderr)
            if backend_log.exists():
                print("\n--- uvicorn.log (tail) ---", file=sys.stderr)
                print("\n".join(backend_log.read_text().splitlines()[-40:]), file=sys.stderr)
            if frontend_log.exists():
                print("\n--- next.log (tail) ---", file=sys.stderr)
                print("\n".join(frontend_log.read_text().splitlines()[-40:]), file=sys.stderr)
            raise
        finally:
            terminate_process_tree(frontend_proc, "next")
            terminate_process_tree(backend_proc, "uvicorn")
            if fwd_stop is not None:
                fwd_stop.set()
            if fwd_srv is not None:
                fwd_srv.close()


if __name__ == "__main__":
    raise SystemExit(main())
