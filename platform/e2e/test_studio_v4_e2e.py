#!/usr/bin/env python3
"""Live Full-Stack Browser E2E Verification of Signal-Desk Studio (v4).

Spawns isolated backend (uvicorn on :18000 with temp SQLite DB) and
frontend (next start on :13000 proxying /api/* to :18000), runs headless
Chromium via Playwright across all 6 surfaces, and tears down cleanly.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

from playwright.sync_api import Page, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "platform" / "backend"
FRONTEND_DIR = ROOT / "platform" / "frontend"

BACKEND_PORT = int(os.environ.get("E2E_BACKEND_PORT", "18000"))
FRONTEND_PORT = int(os.environ.get("E2E_FRONTEND_PORT", "13000"))
BACKEND_URL = f"http://127.0.0.1:{BACKEND_PORT}"
FRONTEND_URL = f"http://127.0.0.1:{FRONTEND_PORT}"
PLAN_AUTHOR_TOKEN = "e2e-plan-author-token-long-enough-0001"
PLAN_REVIEWER_TOKEN = "e2e-independent-reviewer-token-long-enough-0002"
FOLLOWUP_REVIEWER_TOKEN = "e2e-followup-reviewer-token-long-enough-0003"
DAG_APPROVER_TOKEN = "e2e-agent-dag-approver-token-long-enough-0004"
MEASUREMENT_APPROVER_TOKEN = "e2e-local-kpi-measurement-approver-token-0005"
ATLAS_CAPABILITIES = [
    "api.mutate", "evidence.read", "candidate.read", "evidence.submit", "evidence.review",
    "candidate.author", "candidate.publish", "agent.read", "agent.run", "agent.approve",
    "agent.cancel", "operations.read",
]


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


def authenticated_json(method: str, path: str, token: str, body: dict | None = None) -> dict:
    request = urllib.request.Request(
        f"{BACKEND_URL}/api/v1{path}",
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", **({"Content-Type": "application/json"} if body is not None else {})},
        method=method,
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read())


def seed_watchlist_fallback(db_path: Path) -> None:
    """Keep the Atlas E2E usable when CI cannot check out private watchlist data."""
    sys.path.insert(0, str(BACKEND_DIR))
    from sqlalchemy import create_engine, func, select
    from sqlalchemy.orm import Session

    from app.db.models import WatchlistSignal
    from app.db.migrations import upgrade_database

    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    try:
        upgrade_database(engine)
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
    print("-> [1/6] Testing / (Decision Desk)...")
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

    # Record a synthetic Atlas observation and prove a reopening keeps a usable link to it.
    api = page.request
    auth_headers = {"Authorization": f"Bearer {PLAN_AUTHOR_TOKEN}"}
    decision_response = api.post(f"{FRONTEND_URL}/api/v1/decisions/extraction/runs", data={}, headers=auth_headers)
    assert decision_response.status == 201, decision_response.text()
    decision_id = decision_response.json()["id"]
    signed_response = api.post(
        f"{FRONTEND_URL}/api/v1/decisions/extraction/runs/{decision_id}/review",
        data={
            "action": "hold",
            "reviewer": "atlas-e2e-owner",
            "rationale": "Synthetic E2E decision for evidence-link verification.",
            "reopen_when": "The linked synthetic watchlist condition is observed.",
            "vetoes": [],
            "inspected_cases": [],
        },
        headers=auth_headers,
    )
    assert signed_response.status == 200, signed_response.text()
    signals = api.get(f"{FRONTEND_URL}/api/v1/atlas/watchlist", headers=auth_headers).json()
    assert signals, "Expected at least one seeded watchlist signal"
    observation_response = api.post(
        f"{FRONTEND_URL}/api/v1/atlas/watchlist/evaluate",
        data={
            "signal_id": signals[0]["id"],
            "status": "confirmed",
            "observed_value": 1,
            "unit": "synthetic-e2e-check",
            "evidence": "Synthetic condition used only to exercise the review link.",
            "source_url": "https://example.test/e2e/reopening-source",
            "evaluator": "atlas-e2e",
        },
        headers=auth_headers,
    )
    assert observation_response.status == 200, observation_response.text()
    observation_id = observation_response.json()["evaluation"]["id"]
    outcome_response = api.post(
        f"{FRONTEND_URL}/api/v1/decisions/extraction/runs/{decision_id}/outcomes",
        data={
            "sample_id": str(uuid4()),
            "source": "Synthetic Atlas observation",
            "observer": "atlas-e2e",
            "environment": "shadow",
            "audited": 1,
            "unsupported": 1,
            "condition_observed": True,
            "origin_observation": {"kind": "watchlist_observation", "id": observation_id},
            "additional_evidence_required": "Compare against an independent pinned source.",
            "note": "Synthetic reopening fixture.",
        },
        headers=auth_headers,
    )
    assert outcome_response.status == 200, outcome_response.text()
    page.reload(wait_until="networkidle")
    page.get_by_role("heading", name="Reopen this decision").wait_for()
    page.get_by_text("Reopening condition met", exact=False).click()
    page.get_by_text("Additional evidence needed · Compare against an independent pinned source.").wait_for()
    page.get_by_label("Source reference").fill("https://example.test/e2e-independent-follow-up")
    page.get_by_label("Source revision").fill("synthetic-revision-1")
    page.get_by_label("Page, section, or line locator").fill("section 2, line 4")
    page.get_by_label("Exact excerpt to hash").fill("A synthetic independent excerpt for browser validation.")
    page.get_by_label("Why is this source independent?").fill("Synthetic E2E source collected separately for this browser check.")
    with page.expect_response(
        lambda response: response.url.endswith("/evidence-pins")
        and response.request.method == "POST"
    ) as evidence_pin_response:
        page.get_by_role("button", name="Pin evidence for review").click()
    assert evidence_pin_response.value.status == 201, evidence_pin_response.value.text()
    evidence_pin = evidence_pin_response.value.json()
    assert evidence_pin["excerpt_sha256"] and "excerpt" not in evidence_pin
    page.get_by_text("Follow-up pin · awaiting Meaning Review · operator_supplied").wait_for()
    with page.expect_response(
        lambda response: "/api/v1/departments/decisions/" in response.url
        and response.url.endswith("/replan")
        and response.request.method == "POST"
    ) as replan_response:
        page.get_by_role("button", name="Prepare local replan").click()
    assert replan_response.value.status == 201, replan_response.value.text()
    replan_run_id = replan_response.value.json()["id"]
    replan_state_url = f"{FRONTEND_URL}/api/v1/departments/runs/{replan_run_id}"
    replan_deadline = time.monotonic() + 15
    replan_state_response = api.get(replan_state_url, headers=auth_headers)
    assert replan_state_response.status == 200, replan_state_response.text()
    replan_state = replan_state_response.json()
    while replan_state["status"] == "running" and time.monotonic() < replan_deadline:
        time.sleep(0.1)
        replan_state_response = api.get(replan_state_url, headers=auth_headers)
        assert replan_state_response.status == 200, replan_state_response.text()
        replan_state = replan_state_response.json()
    assert replan_state["blueprint_id"] == "decision-outcome-replan"
    assert replan_state["status"] == "halted", replan_state
    replan_proposal = replan_state["nodes"][-1]["output_json"]["replan_proposal"]
    assert replan_proposal["origin_observation"]["sha256"]
    assert replan_proposal["provider_calls"] == replan_proposal["external_writes"] == 0
    assert replan_proposal["claims_allowed"] is False
    assert replan_proposal["execution_authorized"] is False
    assert replan_proposal["human_review_required"] is True
    page.get_by_role("link", name="Open AgentOS replan").click()
    page.get_by_role("heading", name="Virtual departments").wait_for()
    page.goto(FRONTEND_URL, wait_until="networkidle")
    reopening_card = page.locator("details").filter(has_text="Reopening condition met").first
    reopening_card.locator("summary").click()
    page.get_by_role("link", name="Inspect linked Atlas observation").click()
    page.wait_for_url(f"**/atlas?observation={observation_id}")
    page.get_by_role("heading", name="Watchlist signal evaluator").wait_for()
    page.get_by_text(f"{observation_id} · {signals[0]['id']}", exact=True).wait_for()
    page.goto(FRONTEND_URL, wait_until="networkidle")
    page.get_by_role("heading", name="Reopen this decision").wait_for()
    reopening_details = page.locator("details").filter(has_text="Reopening condition met").first
    reopening_details.locator("summary").click()
    page.get_by_label("Resolution evidence reference").wait_for(state="visible")
    page.get_by_label("Resolution evidence reference").fill("Synthetic independent follow-up source")
    page.get_by_label("Resolution evidence", exact=True).fill("A second pinned source confirms the KPI for this synthetic browser check.")
    resolution_form = page.locator("form").filter(has=page.get_by_label("Resolution evidence reference"))
    resolution_form.get_by_label("Observer", exact=True).fill("atlas-e2e-reviewer")
    resolution_form.get_by_label("Outcome note", exact=True).fill("Synthetic resolution exercise; no production KPI claim.")
    page.get_by_role("button", name="Record resolution").click()
    page.get_by_role("heading", name="Follow-up observations").wait_for()
    page.get_by_text("Resolution recorded", exact=False).wait_for()
    print("   PASS: / reopened a decision with a navigable, hash-pinned Atlas observation")


def test_blind_review(page: Page) -> None:
    print("-> [2/6] Testing /blind (Blind Review)...")
    page.goto(f"{FRONTEND_URL}/blind", wait_until="networkidle")
    page.get_by_role("heading", name="Blinded extraction review").wait_for()
    comp_input = page.get_by_label("Comparison ID")
    reviewer_input = page.get_by_label("Reviewer name")
    start_btn = page.get_by_role("button", name="Start review")

    comp_input.wait_for(state="visible")
    reviewer_input.wait_for(state="visible")
    start_btn.wait_for(state="visible")
    assert start_btn.is_disabled(), "Start review should be disabled before reviewer name is entered"

    reviewer_input.fill("E2E Reviewer")
    assert not start_btn.is_disabled(), "Start review should enable once reviewer name is entered"
    print("   PASS: /blind loaded cleanly with blind review controls")


def test_fabric(page: Page) -> None:
    print("-> [3/6] Testing /fabric (FabricOS)...")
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
    regime_locator = spec_panel.locator("span.tag")
    expect(regime_locator).not_to_have_text("Calculating", timeout=15000)
    regime_tag = regime_locator.inner_text().strip()
    assert regime_tag and regime_tag.lower() != "calculating", f"Unexpected regime tag: {regime_tag!r}"

    decode_card = spec_panel.locator(".card", has_text="Decode speedup").locator(".metric").inner_text().strip()
    assert decode_card.endswith("×") and decode_card != "—", f"Unexpected decode_speedup metric: {decode_card!r}"
    print(f"   PASS: /fabric Speculative Decoding rendered decode_speedup={decode_card}, regime={regime_tag!r}")


def test_atlas_watchlist(page: Page) -> None:
    print("-> [4/6] Testing /atlas (AtlasOS)...")
    page.goto(f"{FRONTEND_URL}/atlas", wait_until="networkidle")
    page.get_by_role("heading", name="Evidence radar").wait_for()

    # Complete the review-to-Git-proposal path from the human review screen.
    page.get_by_role("heading", name="Meaning Review").wait_for()
    page.get_by_label("Reviewer", exact=True).fill("atlas-e2e-reviewer")
    page.get_by_label("Rationale").fill("E2E review-to-proposal check")
    with page.expect_response(
        lambda r: "/api/v1/atlas/reviews" in r.url and r.request.method == "POST"
    ) as review_resp:
        page.get_by_role("button", name="Submit meaning review").click()
    assert review_resp.value.status == 200, f"Meaning Review returned {review_resp.value.status}"
    proposal_button = page.get_by_role("button", name="Prepare reviewed ledger PR")
    proposal_button.wait_for(state="visible")
    with page.expect_response(
        lambda r: "/api/v1/atlas/reviews/proposals" in r.url and r.request.method == "POST"
    ) as proposal_resp:
        proposal_button.click()
    assert proposal_resp.value.status == 200, f"review proposal returned {proposal_resp.value.status}"
    download_link = page.get_by_role("link", name="Download proposal JSON")
    download_link.wait_for(state="visible")
    with page.expect_download() as download_info:
        download_link.click()
    proposal_path = download_info.value.path()
    assert proposal_path is not None
    proposal = json.loads(Path(proposal_path).read_text(encoding="utf-8"))
    assert proposal["status"] == "queued_for_local_pr"
    assert proposal["payload"]["entries"]
    assert proposal["payload"]["entries"][-1]["reviewer_note"] == "E2E review-to-proposal check"
    preview = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "publish_review_ledger_proposal.py"),
            proposal_path,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert preview.returncode == 0, f"local proposal validation failed: {preview.stderr[-2000:]}"
    result_start = preview.stdout.rfind('{\n  "proposal_id"')
    assert result_start >= 0, f"publisher omitted its result JSON: {preview.stdout[-2000:]}"
    preview_result = json.loads(preview.stdout[result_start:])
    assert preview_result["proposal_id"] == proposal["id"]
    assert preview_result["changed_paths"]
    print("   PASS: /atlas froze, downloaded, and locally validated the reviewed ledger proposal")

    watchlist_tab = page.get_by_role("button", name="2027 watchlist")
    watchlist_tab.click()
    try:
        page.get_by_role("heading", name="Watchlist signal evaluator").wait_for(timeout=10000)
    except Exception as exc:
        body = page.locator("body").inner_text()
        buttons = [button.inner_text() for button in page.get_by_role("button").all()]
        raise AssertionError(
            f"Watchlist tab did not render its evaluator; visible buttons={buttons!r}; body={body[:1200]!r}"
        ) from exc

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
    candidate.get_by_text("Candidate confirmed", exact=True).first.wait_for(timeout=10000)
    candidate.get_by_text("candidate unverified", exact=True).first.wait_for()
    candidate.get_by_text("2.85 tok/step", exact=True).wait_for()
    candidate.get_by_text("E2E verification run", exact=True).wait_for()
    assert candidate.get_by_role("link", name="Open evidence source").first.get_attribute("href") == (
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
    persisted_candidate.get_by_text("candidate unverified", exact=True).first.wait_for()
    print(f"   PASS: /atlas persisted a reviewable candidate for '{first_signal_id}' without changing published status")


def test_agents(page: Page, token_state: dict[str, str]) -> None:
    print("-> [5/6] Testing /agents (AgentOS)...")
    page.goto(f"{FRONTEND_URL}/agents", wait_until="networkidle")
    page.get_by_role("heading", name="Virtual departments").wait_for()

    blueprint_select = page.locator("select").first
    blueprint_select.select_option("research-paper-to-mml")

    launch_btn = page.get_by_role("button", name="Launch virtual department")
    launch_btn.wait_for(state="visible")
    with page.expect_response(
        lambda r: "/api/v1/departments/runs" in r.url and r.request.method == "POST"
    ) as launch_resp:
        launch_btn.click()
    assert launch_resp.value.status in (200, 201), f"Launch returned {launch_resp.value.status}"
    agent_run_id = launch_resp.value.json()["id"]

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
    page.goto(f"{FRONTEND_URL}/agents?run={agent_run_id}", wait_until="networkidle")
    page.locator("section.panel", has_text="Department DAG").locator(
        "span.tag", has_text="completed"
    ).wait_for(timeout=15000)
    print("   PASS: /agents resumed the linked research-paper-to-mml run from its deep link")

    # Exercise the reviewed Atlas -> Fabric plan -> AgentOS local simulation UI.
    sys.path.insert(0, str(BACKEND_DIR))
    from types import SimpleNamespace
    from app.routers.outcomes import RevisedFabricPlanInput
    from app.services.outcome_replan_planner import build_revised_fabric_plan

    plan_input = build_revised_fabric_plan(
        SimpleNamespace(id="e2e-decision-run"),
        SimpleNamespace(sample_id="e2e-opening", payload={
            "additional_evidence_required": "Compare this pinned source with the opening requirement."
        }),
        {
            "id": "atlas:outcome-evidence:e2e", "producer": {
                "system": "signal_desk", "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": "fixture",
            }, "source_reference": "https://example.test/evidence", "source_revision": "fixture-r1",
            "locator": "section 2", "excerpt_sha256": "a" * 64, "created_at": "2026-12-05T00:00:00Z",
        },
        {"id": "atlas:outcome-evidence-review:e2e", "reviewer_id": "e2e.evidence-reviewer"},
        RevisedFabricPlanInput(device_memory_gb=80),
    )
    request = urllib.request.Request(
        f"{BACKEND_URL}/api/v1/departments/runs",
        data=json.dumps({"blueprint_id": "roofline-plan-review", "input_contract": plan_input}).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {PLAN_AUTHOR_TOKEN}"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        assert response.status == 201
        plan_run_id = json.loads(response.read())["id"]
    page.goto(f"{FRONTEND_URL}/agents?run={plan_run_id}", wait_until="networkidle")
    page.get_by_role("heading", name="Plan decision and local simulation").wait_for()
    page.get_by_label("Candidate").select_option(label=page.get_by_label("Candidate").locator("option").nth(0).inner_text())
    page.get_by_label("Rationale", exact=True).fill("The chosen candidate is appropriate for a deterministic local simulation.")

    # A run initiator cannot approve their own plan.
    candidate_id = page.get_by_label("Candidate").input_value()
    self_review_request = urllib.request.Request(
        f"{BACKEND_URL}/api/v1/departments/runs/{plan_run_id}/plan-review-decisions",
        data=json.dumps({
            "decision": "accept_for_local_simulation", "selected_candidate_id": candidate_id,
            "rationale": "The run starter should be rejected by the independent-review gate.",
        }).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {PLAN_AUTHOR_TOKEN}"},
        method="POST",
    )
    try:
        urllib.request.urlopen(self_review_request, timeout=10)
    except urllib.error.HTTPError as exc:
        assert exc.code == 403 and "different reviewer" in exc.read().decode().lower()
    else:
        raise AssertionError("The plan run initiator was allowed to review their own plan")

    # A distinct authenticated reviewer can authorize only the bounded local simulator.
    token_state["token"] = PLAN_REVIEWER_TOKEN
    page.get_by_label("Reviewer token").fill(PLAN_REVIEWER_TOKEN)
    page.get_by_role("button", name="Connect").click()
    page.get_by_text("Reviewer · e2e.independent-reviewer").wait_for()
    with page.expect_response(lambda r: "/plan-review-decisions" in r.url and r.request.method == "POST") as plan_decision:
        page.get_by_role("button", name="Record independent plan decision").click()
    assert plan_decision.value.status == 201, f"Plan decision returned {plan_decision.value.status}"
    page.get_by_text("Bounded local deterministic simulation completed", exact=False).wait_for()
    page.get_by_text("hardware and live KPI evidence are unknown", exact=False).wait_for()
    page.get_by_text("Measured local plan calculation", exact=False).wait_for()
    page.get_by_text("not model performance, hardware evidence, or a live KPI", exact=False).wait_for()
    print("   PASS: /agents rejects self-approval and records a second-person simulation plus bounded local benchmark")

    detail = authenticated_json("GET", f"/departments/runs/{plan_run_id}", PLAN_REVIEWER_TOKEN)
    local_benchmark = next(item["contract"] for item in detail["platform_contracts"] if item["contract_type"] == "LocalBenchmarkRun")
    kpi_rule = authenticated_json("POST", "/operations/local-kpis/rules", PLAN_AUTHOR_TOKEN, {
        "name": "Local planner latency E2E",
        "target_max_ms": 0.00000001,
        "breach_above_ms": 0.00000002,
        "rationale": "Exercise a private local operational threshold with the deterministic browser fixture.",
    })
    authenticated_json("POST", f"/operations/local-kpis/rules/{kpi_rule['id']}/reviews", PLAN_REVIEWER_TOKEN, {
        "decision": "accept",
        "rationale": "The local planner metric and the private thresholds are explicit and bounded.",
    })
    local_outcome = authenticated_json("POST", f"/operations/local-kpis/rules/{kpi_rule['id']}/evaluate", PLAN_REVIEWER_TOKEN, {
        "benchmark_id": local_benchmark["id"], "request_key": "studio-local-kpi-e2e",
    })
    assert local_outcome["state"] == "breach"
    accepted_outcome = authenticated_json("POST", f"/operations/local-kpis/outcomes/{local_outcome['id']}/reviews", PLAN_AUTHOR_TOKEN, {
        "decision": "accept_for_internal_followup",
        "rationale": "The pinned benchmark and local threshold result are suitable for internal follow-up.",
    })
    assert accepted_outcome["follow_up_proposal"]["contract_type"] == "AgentLocalKpiFollowupProposal"
    print("   PASS: an accepted local KPI breach creates a bounded, digest-pinned AgentOS follow-up proposal")


def test_operations(page: Page, token_state: dict[str, str]) -> None:
    print("-> [6/6] Testing /operations (tenant-scoped operations)...")
    token_state["token"] = FOLLOWUP_REVIEWER_TOKEN
    page.goto(f"{FRONTEND_URL}/operations", wait_until="networkidle")
    page.get_by_role("heading", name="Operations", exact=True).wait_for()
    page.get_by_text("tenant_scoped_operational_snapshot", exact=True).wait_for()
    page.get_by_role("heading", name="AgentOS work queue").wait_for()
    page.get_by_role("heading", name="Publication flow").wait_for()
    page.get_by_role("heading", name="Evidence freshness and links").wait_for()
    page.get_by_role("heading", name="Tenant local KPI rules and outcomes").wait_for()
    page.get_by_text("Local planner latency E2E", exact=True).wait_for()
    page.get_by_text("Interpretation policy 1.0.0", exact=False).wait_for()
    page.get_by_text("breach ·", exact=False).wait_for()
    page.get_by_text("Evaluated with interpretation policy v1.0.0", exact=False).wait_for()
    page.locator("p").filter(has_text="Review · accept_for_internal_followup").wait_for()
    page.get_by_text("AgentOS local KPI follow-up proposals", exact=True).wait_for()
    operations_body = page.locator("body").inner_text()
    assert "not service-level guarantees" in operations_body
    page.get_by_role("button", name="Record independent proposal review").click()
    page.get_by_text("Reviewed by e2e.followup-reviewer", exact=False).wait_for()
    page.get_by_role("button", name="Prepare AgentOS work plan").click()
    work_plan_link = page.get_by_role("link", name="Open AgentOS work plan")
    work_plan_link.wait_for()
    token_state["token"] = DAG_APPROVER_TOKEN
    work_plan_link.click()
    page.get_by_role("heading", name="Local KPI follow-up work plan", exact=True).wait_for()
    page.get_by_role("button", name="Approve human gate").click()
    page.get_by_text("Work plan review · accept_work_plan_for_future_measurement", exact=False).wait_for()
    token_state["token"] = MEASUREMENT_APPROVER_TOKEN
    page.goto(f"{FRONTEND_URL}/operations", wait_until="networkidle")
    page.get_by_role("button", name="Authorize and run repeat measurement").click()
    page.get_by_text("Repeat measurement ·", exact=False).wait_for()
    page.get_by_role("button", name="Evaluate local KPI").click()
    page.get_by_text("candidate_unreviewed", exact=False).wait_for()
    token_state["token"] = FOLLOWUP_REVIEWER_TOKEN
    page.reload(wait_until="networkidle")
    repeat_outcome = page.locator(".card").filter(has_text="candidate_unreviewed")
    repeat_outcome.get_by_role("button", name="Record independent outcome review").click()
    page.get_by_text("Reviewed by e2e.followup-reviewer", exact=False).last.wait_for()
    page.get_by_text("Verified follow-up resolution · breach persists", exact=False).wait_for()
    resolution_lineage = page.locator("details").filter(has_text="Verified follow-up resolution")
    resolution_lineage.locator("summary").click()
    resolution_lineage.get_by_text("Independent review · accept for internal followup by e2e.followup-reviewer", exact=False).wait_for()
    resolution_lineage.get_by_text("Repeat measurement · agentos:local-kpi-followup-measurement:", exact=False).wait_for()
    resolution_lineage.get_by_text("Repeat measurement origin · AgentOS follow-up measurement", exact=False).wait_for()
    resolution_lineage.get_by_text("Repeat benchmark · agentos:local-kpi-followup-benchmark:", exact=False).wait_for()
    resolution_lineage.get_by_text("public claims disabled", exact=False).wait_for()
    resolution_lineage.get_by_text("Continuation proposal · agentos:local-kpi-followup:", exact=False).wait_for()
    print("   PASS: Operations authorized a bounded repeat measurement and independently reviewed its KPI outcome")

    # The API integration tests exercise the digest-verified persistence rules. This
    # browser fixture exercises every operator control in the same reopened-replan
    # state without changing the isolated database scenario above.
    snapshot = authenticated_json("GET", "/operations/local-kpis", FOLLOWUP_REVIEWER_TOKEN)
    reopened = deepcopy(snapshot["follow_up_proposals"][0])
    reopened.update({
        "id": "agentos:local-kpi-followup:e2e-reopened",
        "review": None,
        "agentos_run": None,
        "measurement_authorization": None,
        "measurement": None,
        "reopening": {
            "id": "agentos:local-kpi-outcome-reopening:e2e",
            "resolved_outcome_ref": "local-kpi-outcome:e2e-resolved",
            "resolution_ref": "agentos:local-kpi-followup-resolution:e2e",
            "trigger_outcome_ref": "local-kpi-outcome:e2e-trigger",
            "reviewer_id": "e2e.outcome-reviewer",
        },
        "replan_decision": None,
        "replan_fabric_plan": None,
        "replan_fabric_plan_sha256": None,
        "replan_fabric_plan_review": None,
        "replan_simulation_authorization": None,
        "replan_experiment": None,
        "replan_measurement_authorization": None,
        "replan_benchmark": None,
    })
    snapshot["follow_up_proposals"].append(reopened)
    resolved_row = next((row for row in snapshot["outcomes"] if row["id"] == reopened["reopening"]["resolved_outcome_ref"]), None)
    if resolved_row is None:
        resolved_row = deepcopy(snapshot["outcomes"][0])
        resolved_row["id"] = reopened["reopening"]["resolved_outcome_ref"]
        resolved_row["follow_up_resolution"] = {
            "id": reopened["reopening"]["resolution_ref"], "resolution": "resolved",
            "review_decision": "accept_as_resolved", "outcome_review_id": "local-kpi-outcome-review:e2e",
            "reviewer_id": "e2e.resolution-reviewer", "preceding_proposal_ref": "agentos:local-kpi-followup:e2e-prior",
            "preceding_proposal_sha256": "c" * 64, "repeat_measurement_ref": "agentos:local-kpi-replan-measurement:e2e",
            "repeat_measurement_sha256": "d" * 64, "repeat_benchmark_ref": "agentos:local-kpi-replan-benchmark:e2e",
            "repeat_benchmark_sha256": "e" * 64, "evidence_class": "local_measured_unattested", "claims_allowed": False,
        }
        snapshot["outcomes"].append(resolved_row)
    resolved_row["repeat_measurement_contract_type"] = "AgentLocalKpiReplanFabricMeasurement"
    resolved_row["repeat_measurement_plan_ref"] = "agentos:local-kpi-replan-fabric-plan:e2e"
    resolved_row["reopened_by"] = {
        "id": reopened["reopening"]["id"], "trigger_outcome_ref": reopened["reopening"]["trigger_outcome_ref"],
        "reviewer_id": reopened["reopening"]["reviewer_id"], "follow_up_proposal_ref": reopened["id"],
    }

    def mock_reopened_replan_api(route) -> None:
        if route.request.method == "GET":
            route.fulfill(status=200, content_type="application/json", body=json.dumps(snapshot))
            return
        path = urlparse(route.request.url).path
        if path.endswith("/reviews"):
            reopened["review"] = {"reviewer_id": "e2e.proposal-reviewer", "decision": "accept_for_internal_followup", "rationale": "Bounded follow-up is appropriate."}
        elif path.endswith("/replan-decisions"):
            reopened["replan_decision"] = {"decision": "accept_replan", "comparison": "The later local breach follows a reviewed resolution.", "rationale": "Continue through separate plan and measurement gates.", "reviewer_id": "e2e.replan-reviewer", "replan_allowed": True}
        elif path.endswith("/replan-fabric-plans"):
            reopened["replan_fabric_plan"] = {"id": "agentos:local-kpi-replan-fabric-plan:e2e", "candidates": [{"candidate_id": "candidate-e2e", "assumptions": ["synthetic bounded input"], "metrics": [{"metric": "memory_gb", "value": 80, "evidence_class": "simulated"}]}]}
            reopened["replan_fabric_plan_sha256"] = "a" * 64
        elif path.endswith("/replan-fabric-plan-reviews"):
            reopened["replan_fabric_plan_review"] = {"decision": "accept_plan_meaning", "rationale": "Assumptions are clear for local simulation.", "reviewer_id": "e2e.fabric-reviewer", "local_simulation_authorized": False}
        elif path.endswith("/replan-fabric-simulations"):
            reopened["replan_simulation_authorization"] = {"id": "agentos:local-kpi-replan-simulation-auth:e2e", "selected_candidate_id": "candidate-e2e", "reviewer_id": "e2e.simulation-reviewer", "local_simulation_authorized": True}
            reopened["replan_experiment"] = {"id": "agentos:local-kpi-replan-experiment:e2e", "status": "completed", "environment": {"mode": "deterministic_simulation"}, "observations": [{"metric": "memory_gb", "value": 80, "evidence_class": "simulated"}], "artifacts": [{"artifact_id": "e2e-local-fixture", "sha256": "b" * 64}]}
        elif path.endswith("/replan-fabric-measurements"):
            reopened["replan_measurement_authorization"] = {"reviewer_id": "e2e.measurement-reviewer"}
            reopened["replan_benchmark"] = {"id": "agentos:local-kpi-replan-benchmark:e2e", "benchmark": {"median_ms": 0.001, "minimum_ms": 0.0008, "maximum_ms": 0.0012, "measured_iterations": 5, "measurement_class": "local_measured_unattested", "note": "Browser fixture; does not establish external evidence."}}
        else:
            raise AssertionError(f"Unexpected Operations UI mutation: {route.request.method} {path}")
        route.fulfill(status=201, content_type="application/json", body=json.dumps({"ok": True}))

    page.route("**/api/v1/operations/local-kpis**", mock_reopened_replan_api)
    page.reload(wait_until="networkidle")
    reopened_card = page.locator("article.card").filter(has_text="Reopened KPI outcome · prior resolution")
    reopened_card.wait_for()
    reopened_card.get_by_role("button", name="Record independent proposal review").click()
    reopened_card.get_by_text("Reviewed by e2e.proposal-reviewer", exact=False).wait_for()
    reopened_card.get_by_role("button", name="Record independent replan decision").click()
    reopened_card.get_by_text("AgentOS replan · accept replan", exact=False).wait_for()
    reopened_card.get_by_role("button", name="Generate pinned simulated Fabric plan").click()
    reopened_card.get_by_text("Fabric PlanBundle · 1 simulated candidates", exact=False).wait_for()
    reopened_card.get_by_role("button", name="Record independent Fabric plan review").click()
    reopened_card.get_by_text("Plan Meaning Review · accept plan meaning", exact=False).wait_for()
    reopened_card.get_by_label("Candidate for one local simulation").select_option("candidate-e2e")
    reopened_card.get_by_role("button", name="Authorize and run local simulation").click()
    reopened_card.get_by_text("Local Fabric simulation · completed", exact=False).wait_for()
    reopened_card.get_by_role("button", name="Authorize and measure local planner").click()
    reopened_card.get_by_text("Local planner measurement · median 0.001 ms", exact=False).wait_for()
    print("   PASS: Operations browser drove a reopened KPI through independent proposal/replan review, Fabric meaning review, simulation, and measurement")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="signal_desk_e2e_") as tmpdir:
        db_path = Path(tmpdir) / "signal_desk_e2e.db"
        backend_log = Path(tmpdir) / "uvicorn.log"
        frontend_log = Path(tmpdir) / "next.log"

        backend_env = os.environ.copy()
        backend_env["DATABASE_URL"] = f"sqlite:///{db_path}"
        # This server is an isolated throwaway test instance; production remains fail-closed.
        backend_env["ALLOW_UNAUTHENTICATED_REVIEWER_ACTIONS"] = "false"
        backend_env["ATLAS_ACCESS_POLICY_JSON"] = json.dumps({
            "version": 2,
            "principals": {
                "e2e.plan-author": {"token": PLAN_AUTHOR_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.independent-reviewer": {"token": PLAN_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.followup-reviewer": {"token": FOLLOWUP_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.agent-dag-approver": {"token": DAG_APPROVER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.measurement-approver": {"token": MEASUREMENT_APPROVER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
            },
        })

        frontend_env = os.environ.copy()
        frontend_env["API_ORIGIN"] = BACKEND_URL
        frontend_env["NEXT_PUBLIC_API_BASE"] = f"{BACKEND_URL}/api/v1"

        backend_proc: subprocess.Popen[str] | None = None
        frontend_proc: subprocess.Popen[str] | None = None
        try:
            print(f"Building the frontend with API_ORIGIN={BACKEND_URL}...")
            subprocess.run(
                ["npm", "run", "build"],
                cwd=str(FRONTEND_DIR),
                env=frontend_env,
                check=True,
            )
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
                token_state = {"token": PLAN_AUTHOR_TOKEN}
                def inject_test_reviewer(route):
                    headers = dict(route.request.headers)
                    headers["authorization"] = f"Bearer {token_state['token']}"
                    route.continue_(headers=headers)
                context.route("**/api/v1/**", inject_test_reviewer)
                page = context.new_page()
                page.goto(FRONTEND_URL, wait_until="networkidle")
                page.get_by_label("Reviewer token").fill(PLAN_AUTHOR_TOKEN)
                page.get_by_role("button", name="Connect").click()
                page.get_by_text("Reviewer · e2e.plan-author").wait_for()
                console_errors, page_errors, http_errors = attach_error_listeners(page)

                test_decision_desk(page)
                test_blind_review(page)
                test_fabric(page)
                test_atlas_watchlist(page)
                test_agents(page, token_state)
                test_operations(page, token_state)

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
            print("\nALL 6 SURFACES PASSED WITH 0 CONSOLE/PAGE/NETWORK ERRORS.")
            return 0

        except Exception as exc:
            print(f"\n[FAIL] E2E test failed: {exc}", file=sys.stderr)
            for category, entries in (
                ("browser console", locals().get("console_errors", [])),
                ("browser page errors", locals().get("page_errors", [])),
                ("browser HTTP errors", locals().get("http_errors", [])),
            ):
                for entry in entries:
                    print(f"[{category}] {entry}", file=sys.stderr)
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


if __name__ == "__main__":
    raise SystemExit(main())
