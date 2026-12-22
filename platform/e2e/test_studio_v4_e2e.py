#!/usr/bin/env python3
"""Live Full-Stack Browser E2E Verification of Signal-Desk Studio (v4).

Spawns isolated backend (uvicorn on :18000 with temp SQLite DB) and
frontend (next start on :13000 proxying /api/* to :18000), runs headless
Chromium via Playwright across all 7 surfaces, and tears down cleanly.
"""

from __future__ import annotations

import json
import hashlib
import hmac
import io
import os
from datetime import datetime, timedelta, timezone
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from uuid import uuid4
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from playwright.sync_api import Page, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "platform" / "backend"
FRONTEND_DIR = ROOT / "platform" / "frontend"

BACKEND_PORT = int(os.environ.get("E2E_BACKEND_PORT", "18000"))
FRONTEND_PORT = int(os.environ.get("E2E_FRONTEND_PORT", "13000"))
BACKEND_URL = f"http://127.0.0.1:{BACKEND_PORT}"
FRONTEND_URL = f"http://127.0.0.1:{FRONTEND_PORT}"
PLAN_AUTHOR_TOKEN = "e2e-plan-author-token-long-enough-0001"
E2E_GITHUB_WEBHOOK_SECRET = "e2e-only-github-webhook-secret-0000000000000001"
PLAN_REVIEWER_TOKEN = "e2e-independent-reviewer-token-long-enough-0002"
FOLLOWUP_REVIEWER_TOKEN = "e2e-followup-reviewer-token-long-enough-0003"
DAG_APPROVER_TOKEN = "e2e-agent-dag-approver-token-long-enough-0004"
MEASUREMENT_APPROVER_TOKEN = "e2e-local-kpi-measurement-approver-token-0005"
ATLAS_CAPABILITIES = [
    "api.mutate", "evidence.read", "candidate.read", "evidence.submit", "evidence.review",
    "candidate.author", "candidate.publish", "candidate.status.review", "agent.read", "agent.run", "agent.approve",
    "agent.cancel", "operations.read", "operations.manage",
]
REPLAN_KPI_AUTHOR_TOKEN = "e2e-replan-kpi-author-token-long-enough-0006"
REPLAN_FABRIC_AUTHOR_TOKEN = "e2e-replan-fabric-author-token-long-enough-0007"
REPLAN_MEANING_REVIEWER_TOKEN = "e2e-replan-meaning-reviewer-token-long-enough-0008"
REPLAN_SIMULATION_REVIEWER_TOKEN = "e2e-replan-simulation-reviewer-token-long-enough-0009"
REPLAN_MEASUREMENT_REVIEWER_TOKEN = "e2e-replan-measurement-reviewer-token-long-enough-0010"
REPLAN_RESOLUTION_REVIEWER_TOKEN = "e2e-replan-resolution-reviewer-token-long-enough-0011"
REPLAN_TRIGGER_EVALUATOR_TOKEN = "e2e-replan-trigger-evaluator-token-long-enough-0012"
REPLAN_PROPOSAL_REVIEWER_TOKEN = "e2e-replan-proposal-reviewer-token-long-enough-0013"
REPLAN_OUTCOME_REVIEWER_TOKEN = "e2e-replan-outcome-reviewer-token-long-enough-0014"
OTHER_TENANT_REVIEWER_TOKEN = "e2e-other-tenant-reviewer-token-long-enough-0015"
HARDWARE_REVIEWER_TOKEN = "e2e-hardware-independent-reviewer-token-0016"
READ_ONLY_REVIEWER_TOKEN = "e2e-read-only-reviewer-token-long-enough-0017"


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
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} returned {exc.code}: {detail}") from exc


def authenticated_status(method: str, path: str, token: str, body: dict | None = None) -> tuple[int, dict | list]:
    request = urllib.request.Request(
        f"{BACKEND_URL}/api/v1{path}",
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", **({"Content-Type": "application/json"} if body is not None else {})},
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8", errors="replace"))


def signed_github_workflow(payload: dict) -> dict:
    raw_body = json.dumps(payload, separators=(",", ":")).encode()
    signature = "sha256=" + hmac.new(
        E2E_GITHUB_WEBHOOK_SECRET.encode(), raw_body, hashlib.sha256
    ).hexdigest()
    request = urllib.request.Request(
        f"{BACKEND_URL}/api/v1/atlas/webhooks/github/workflow-run",
        data=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "workflow_run",
            "X-GitHub-Delivery": str(uuid4()),
            "X-Hub-Signature-256": signature,
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read())


def revised_plan_input_for_e2e(label: str) -> dict:
    sys.path.insert(0, str(BACKEND_DIR))
    from types import SimpleNamespace
    from app.routers.outcomes import RevisedFabricPlanInput
    from app.services.outcome_replan_planner import build_revised_fabric_plan

    requirement = "Compare the pinned source with the opening requirement."
    return build_revised_fabric_plan(
        SimpleNamespace(id=f"e2e-decision-{label}"),
        SimpleNamespace(sample_id=f"e2e-opening-{label}", payload={
            "additional_evidence_required": requirement
        }),
        {
            "id": f"atlas:outcome-evidence:{label}", "producer": {
                "system": "signal_desk", "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": "fixture",
            }, "source_reference": "https://example.test/evidence", "source_revision": "fixture-r1",
            "locator": "section 2", "excerpt_sha256": "a" * 64, "created_at": "2026-12-05T00:00:00Z",
        },
        {
            "id": f"atlas:outcome-evidence-review:{label}", "contract_version": "1.5.0",
            "reviewer_id": "e2e.evidence-reviewer", "requirement_text": requirement,
            "requirement_sha256": hashlib.sha256(requirement.encode()).hexdigest(),
            "requirement_assessment": "The source span directly addresses this recorded requirement.",
        },
        RevisedFabricPlanInput(device_memory_gb=80),
    )


def seed_reopened_replan_scenario(initial_benchmark_id: str) -> dict:
    """Seed a real, pinned reopening chain in the temporary E2E SQLite database."""
    initial = authenticated_json("GET", "/operations/local-kpis", FOLLOWUP_REVIEWER_TOKEN)
    initial_benchmark = next(row for row in initial["benchmarks"] if row["id"] == initial_benchmark_id)
    baseline = initial_benchmark["median_ms"]
    rule = authenticated_json("POST", "/operations/local-kpis/rules", REPLAN_KPI_AUTHOR_TOKEN, {
        "name": "Reopened replan browser fixture",
        "target_max_ms": baseline * 0.5,
        "breach_above_ms": baseline * 0.75,
        "rationale": "Drive the deterministic local browser lifecycle with a private KPI threshold.",
    })
    authenticated_json("POST", f"/operations/local-kpis/rules/{rule['id']}/reviews", PLAN_REVIEWER_TOKEN, {
        "decision": "accept", "rationale": "The private threshold bounds this local planner fixture.",
    })
    breach = authenticated_json("POST", f"/operations/local-kpis/rules/{rule['id']}/evaluate", FOLLOWUP_REVIEWER_TOKEN, {
        "benchmark_id": initial_benchmark_id, "request_key": "e2e-replan-opening-breach",
    })
    assert breach["state"] == "breach"
    accepted = authenticated_json("POST", f"/operations/local-kpis/outcomes/{breach['id']}/reviews", DAG_APPROVER_TOKEN, {
        "decision": "accept_for_internal_followup", "rationale": "The pinned local breach merits a bounded reviewed replan.",
    })
    proposal_id = accepted["follow_up_proposal"]["id"]
    authenticated_json("POST", f"/operations/local-kpis/follow-ups/{proposal_id}/reviews", MEASUREMENT_APPROVER_TOKEN, {
        "decision": "accept_for_internal_followup", "rationale": "Continue through independent plan and evidence gates.",
    })
    run = authenticated_json("POST", f"/departments/local-kpi-followups/{proposal_id}/runs", REPLAN_KPI_AUTHOR_TOKEN)
    run_id = run["id"]
    deadline = time.monotonic() + 30
    while True:
        work_plan_run = authenticated_json("GET", f"/departments/runs/{run_id}", REPLAN_KPI_AUTHOR_TOKEN)
        if work_plan_run["status"] == "halted":
            break
        if time.monotonic() >= deadline:
            raise AssertionError(f"AgentOS local KPI work plan did not reach its human gate: {work_plan_run['status']}")
        time.sleep(0.2)
    authenticated_json("POST", f"/departments/runs/{run_id}/gates/review_local_kpi_followup_work_plan/approve", REPLAN_MEANING_REVIEWER_TOKEN, {
        "rationale": "The pinned proposal and bounded future measurement plan are appropriate.",
    })
    deadline = time.monotonic() + 30
    while True:
        work_plan_run = authenticated_json("GET", f"/departments/runs/{run_id}", REPLAN_MEANING_REVIEWER_TOKEN)
        if work_plan_run["status"] == "completed":
            break
        if time.monotonic() >= deadline:
            raise AssertionError(f"Approved AgentOS work plan did not complete: {work_plan_run['status']}")
        time.sleep(0.2)
    followup_measurement = authenticated_json("POST", f"/operations/local-kpis/follow-ups/{proposal_id}/measurements", REPLAN_SIMULATION_REVIEWER_TOKEN, {
        "rationale": "Authorize the deterministic local follow-up measurement only.",
    })
    followup_resolution = authenticated_json("POST", f"/operations/local-kpis/rules/{rule['id']}/evaluate", FOLLOWUP_REVIEWER_TOKEN, {
        "benchmark_id": followup_measurement["measurement"]["benchmark_ref"],
        "request_key": "e2e-agent-followup-resolution",
    })
    assert followup_resolution["state"] == "on_track"
    reviewed_followup_resolution = authenticated_json("POST", f"/operations/local-kpis/outcomes/{followup_resolution['id']}/reviews", REPLAN_RESOLUTION_REVIEWER_TOKEN, {
        "decision": "accept_as_resolved", "rationale": "The independently authorized repeat measurement is under the reviewed private target.",
    })
    assert reviewed_followup_resolution["follow_up_resolution"]["resolution"] == "resolved"
    later_plan_input = revised_plan_input_for_e2e("later-breach")
    later_run = authenticated_json("POST", "/departments/runs", PLAN_AUTHOR_TOKEN, {
        "blueprint_id": "roofline-plan-review", "input_contract": later_plan_input,
    })
    plan_bundle = later_plan_input["plan_bundle"]
    deadline = time.monotonic() + 30
    while True:
        later_detail = authenticated_json("GET", f"/departments/runs/{later_run['id']}", PLAN_REVIEWER_TOKEN)
        if later_detail["status"] == "completed":
            break
        if time.monotonic() >= deadline:
            raise AssertionError(f"Later benchmark plan run did not complete: {later_detail['status']}")
        time.sleep(0.2)
    candidate_id = plan_bundle["candidates"][0]["candidate_id"]
    later_benchmark = authenticated_json("POST", f"/departments/runs/{later_run['id']}/plan-review-decisions", PLAN_REVIEWER_TOKEN, {
        "decision": "accept_for_local_simulation", "selected_candidate_id": candidate_id,
        "rationale": "Record a later deterministic local benchmark for the same reviewed threshold.",
    })["local_benchmark"]
    trigger = authenticated_json("POST", f"/operations/local-kpis/rules/{rule['id']}/evaluate", REPLAN_TRIGGER_EVALUATOR_TOKEN, {
        "benchmark_id": later_benchmark["id"], "request_key": "e2e-replan-later-breach",
    })
    assert trigger["state"] == "breach"
    reopened = authenticated_json("POST", f"/operations/local-kpis/outcomes/{trigger['id']}/reviews", DAG_APPROVER_TOKEN, {
        "decision": "accept_for_internal_followup",
        "rationale": "The later same-rule benchmark reopens the previously resolved Fabric measurement.",
    })
    assert reopened["reopening"]["resolved_outcome_ref"] == followup_resolution["id"]
    return {"proposal_id": reopened["follow_up_proposal"]["id"], "resolution_id": reviewed_followup_resolution["follow_up_resolution"]["id"]}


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
                        # This packet is committed in this repository, so Meaning Review can pin its real source bytes in CI.
                        theme_slug="ai-native-software-factories-and-vericoding",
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


RESTORED_RUN_ID = "e2e-restored-agentos-run"
RESTORED_LEGACY_RUN_ID = "e2e-restored-legacy-agentos-run"


def seed_restored_agent_job(db_path: Path) -> None:
    """Create a tenant-owned completed run whose backup is restored before API startup."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    from app.db.models import AgentRunJobRecord, DepartmentRun, WorkNodeRecord
    from app.services.agent_dag import PLANS, _canonical_digest

    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    context = {"max_run_wall_time_seconds": 120, "source_text": "synthetic restored fixture"}
    events = [
        {"event_type": "run_started"},
        {
            "event_type": "agent_job_queued", "job_attempt": 0,
            "execution_context_sha256": _canonical_digest(context),
        },
        {
            "event_type": "agent_job_claimed", "job_attempt": 1,
            "lease_expires_at": 0, "execution_context_sha256": _canonical_digest(context),
        },
        {
            "event_type": "agent_job_claimed", "job_attempt": 2,
            "recovered_from_attempt": 1, "lease_expires_at": 0,
            "execution_context_sha256": _canonical_digest(context),
        },
        {"event_type": "agent_job_completed", "job_attempt": 2, "run_status": "completed"},
    ]
    try:
        with Session(engine) as db:
            for run_id, creator, name in (
                (RESTORED_RUN_ID, "e2e.plan-author", "Restored AgentOS recovery fixture"),
                (RESTORED_LEGACY_RUN_ID, None, "Restored legacy actor fixture"),
            ):
                db.add(DepartmentRun(
                    id=run_id, tenant_id="legacy", created_by=creator,
                    name=name, blueprint_id="2027-watchlist-audit",
                    status="completed", events=list(events),
                ))
                db.flush()
                db.add(AgentRunJobRecord(
                    run_id=run_id, tenant_id="legacy", status="completed",
                    execution_context_json=context, context_sha256=_canonical_digest(context),
                    attempts=2, lease_expires_at=None, active_started_at=None,
                    active_wall_time_seconds=0.25, updated_at=time.time(), last_error=None,
                ))
                db.add_all([
                    WorkNodeRecord(
                        id=f"{run_id}:{step}", run_id=run_id,
                        tenant_id="legacy", step_order=index, role=step, reasoning_mode=mode,
                        depends_on_json=[], gate_type=gate, gate_spec="{}", status="passed",
                        retries=0, max_retries=1, output_json={"fixture": "restored"},
                        gate_log="Completed by deterministic restore fixture.",
                    )
                    for index, (step, mode, gate) in enumerate(PLANS["2027-watchlist-audit"])
                ])
            db.commit()
    finally:
        engine.dispose()

    from app.db.backups import create_backup, restore_backup

    backup_dir = db_path.parent / "restored-agentos-backup"
    restored_path = db_path.parent / "signal_desk_restored.db"
    create_backup(f"sqlite:///{db_path}", backup_dir)
    restore_backup(backup_dir, restored_path)
    db_path.unlink()
    restored_path.replace(db_path)


def test_decision_desk(
    page: Page,
    token_state: dict[str, str],
    http_errors: list[str],
    console_errors: list[str],
) -> None:
    print("-> [1/7] Testing / (Decision Desk)...")

    def connect_browser_reviewer(token: str, principal: str) -> None:
        token_state["token"] = token
        sign_out = page.get_by_role("button", name="Sign out")
        if sign_out.count():
            sign_out.click()
        page.get_by_label("Reviewer token").fill(token)
        page.get_by_role("button", name="Connect", exact=True).click()
        page.get_by_text(f"Reviewer · {principal}").wait_for()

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
        headers={"Authorization": f"Bearer {PLAN_REVIEWER_TOKEN}"},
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
    outcome_history_attempts = 0
    def fail_first_outcome_history(route) -> None:
        nonlocal outcome_history_attempts
        outcome_history_attempts += 1
        if route.request.method == "GET" and outcome_history_attempts == 1:
            route.fulfill(status=503, json={"detail": "Temporary outcome history outage"})
        else:
            route.continue_()

    page.route(f"**/api/v1/decisions/extraction/runs/{decision_id}/outcomes*", fail_first_outcome_history)
    with page.expect_response(
        lambda response: response.request.method == "GET"
        and response.url.endswith(f"/api/v1/decisions/extraction/runs/{decision_id}")
        and response.status == 200
    ) as opened_decision_run:
        with page.expect_response(
            lambda response: response.request.method == "GET"
            and f"/api/v1/decisions/extraction/runs/{decision_id}/outcomes" in response.url
            and response.status == 503
        ) as failed_outcome_history:
            page.goto(f"{FRONTEND_URL}/?run={decision_id}", wait_until="networkidle")
    assert opened_decision_run.value.status == 200
    assert page.url.endswith(f"/?run={decision_id}")
    page.get_by_text("Outcome history unavailable: Temporary outcome history outage", exact=True).wait_for()
    page.unroute(f"**/api/v1/decisions/extraction/runs/{decision_id}/outcomes*", fail_first_outcome_history)
    with page.expect_response(
        lambda response: response.request.method == "GET"
        and f"/api/v1/decisions/extraction/runs/{decision_id}/outcomes" in response.url
        and response.status == 200
    ) as retried_outcome_history:
        page.get_by_role("button", name="Retry outcome history").click()
    expected_503 = f"503 {failed_outcome_history.value.url}"
    if expected_503 in http_errors:
        http_errors.remove(expected_503)
    expected_console_503 = "[error] Failed to load resource: the server responded with a status of 503 (Service Unavailable)"
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)
    assert retried_outcome_history.value.status == 200
    page.get_by_role("heading", name="Reopen this decision").wait_for()
    page.get_by_text("Reopening condition met", exact=False).click()
    page.get_by_text("Additional evidence needed · Compare against an independent pinned source.").wait_for()

    # Selecting a different history record updates the URL and browser history restores the linked run.
    history_rows = authenticated_json("GET", "/decisions/extraction", PLAN_AUTHOR_TOKEN)["history"]
    other_decision_id = next(row["id"] for row in history_rows if row["id"] != decision_id)
    page.get_by_role("button", name=f"Open decision {other_decision_id}", exact=True).click()
    page.wait_for_url(f"**/?run={other_decision_id}")
    with page.expect_response(
        lambda response: response.request.method == "GET"
        and response.url.endswith(f"/api/v1/decisions/extraction/runs/{decision_id}")
        and response.status == 200
    ) as restored_decision_back:
        page.go_back(wait_until="networkidle")
    assert restored_decision_back.value.status == 200
    assert page.url.endswith(f"/?run={decision_id}")
    page.get_by_role("heading", name="Reopen this decision").wait_for()
    with page.expect_response(
        lambda response: response.request.method == "GET"
        and response.url.endswith(f"/api/v1/decisions/extraction/runs/{other_decision_id}")
        and response.status == 200
    ) as restored_decision_forward:
        page.go_forward(wait_until="networkidle")
    assert restored_decision_forward.value.status == 200
    assert page.url.endswith(f"/?run={other_decision_id}")
    expect(page.get_by_test_id("decision-run-id")).to_contain_text(other_decision_id[:8])

    linked_telemetry = {
        "runs_count": 1,
        "completed_runs": 1,
        "halted_runs": 0,
        "total_tokens_used": 20,
        "total_tokens_saved": 5,
        "total_fabric_ms_saved": 2.5,
        "flywheel_alerts": [{
            "run_id": "e2e-agent-run",
            "blueprint_id": "e2e-shadow-review",
            "role": "review",
            "gate_type": "shadow",
            "reason": "Synthetic link journey.",
            "decision_run_id": decision_id,
        }],
        "watchlist_audits": [],
    }
    page.route(
        "**/api/v1/departments/telemetry",
        lambda route: route.fulfill(status=200, json=linked_telemetry),
    )
    page.goto(f"{FRONTEND_URL}/overview", wait_until="networkidle")
    shadow_link = page.get_by_role("link", name=f"open {decision_id[:8]}")
    assert shadow_link.get_attribute("href") == f"/?run={decision_id}"
    shadow_link.click()
    page.wait_for_url(f"**/?run={decision_id}")
    page.get_by_role("heading", name="Reopen this decision").wait_for()
    page.unroute("**/api/v1/departments/telemetry")

    # Protected audit data must refetch and clear the previous tenant's details
    # when the reviewer changes in the shared workspace shell.
    with page.expect_response(
        lambda response: response.request.method == "GET"
        and response.url.endswith(f"/api/v1/decisions/extraction/runs/{decision_id}")
        and response.status == 404
    ) as hidden_decision_run:
        with page.expect_response(
            lambda response: response.request.method == "GET"
            and response.url.endswith("/api/v1/decisions/extraction")
            and response.status == 200
        ) as other_tenant_desk:
            connect_browser_reviewer(OTHER_TENANT_REVIEWER_TOKEN, "e2e.other-tenant-reviewer")
    assert other_tenant_desk.value.status == 200
    assert hidden_decision_run.value.status == 404, "A linked decision run must remain tenant-private"
    assert page.get_by_text("Reopening condition met", exact=False).count() == 0, "Outcome data from the previous reviewer remained visible"
    assert decision_id not in page.locator("body").inner_text(), "Decision details from the previous reviewer remained visible"
    expected_http_404 = f"404 {hidden_decision_run.value.url}"
    assert expected_http_404 in http_errors, f"Expected cross-tenant decision denial: {http_errors}"
    while expected_http_404 in http_errors:
        http_errors.remove(expected_http_404)
    expected_console_404 = "[error] Failed to load resource: the server responded with a status of 404 (Not Found)"
    while expected_console_404 in console_errors:
        console_errors.remove(expected_console_404)
    connect_browser_reviewer(PLAN_AUTHOR_TOKEN, "e2e.plan-author")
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

    # Require an independent reviewer to explicitly compare the pinned source
    # with the exact reopening requirement before it may shape a Fabric plan.
    connect_browser_reviewer(PLAN_REVIEWER_TOKEN, "e2e.independent-reviewer")
    page.get_by_text("Reopening condition met", exact=False).click()
    page.get_by_label("How does this source address the requirement?").fill(
        "The pinned source compares the independent result with the cited requirement span."
    )
    meaning_review_form = page.locator("form").filter(has=page.get_by_role("heading", name="Meaning Review"))
    meaning_review_form.get_by_label("Rationale").fill(
        "The exact source locator is relevant for planning a bounded local simulation."
    )
    with page.expect_response(
        lambda response: urllib.parse.unquote(response.url).endswith(f"/evidence-pins/{evidence_pin['id']}/reviews")
        and response.request.method == "POST"
    ) as meaning_review_response:
        meaning_review_form.get_by_role("button", name="Record review").click()
    assert meaning_review_response.value.status == 201, meaning_review_response.value.text()
    meaning_review = meaning_review_response.value.json()
    assert meaning_review["requirement_text"] == "Compare against an independent pinned source."
    assert meaning_review["requirement_sha256"]
    assert "pinned source compares" in meaning_review["requirement_assessment"]
    page.get_by_text("Reviewer comparison · The pinned source compares the independent result with the cited requirement span.").wait_for()

    plan_form = page.locator("form").filter(has=page.get_by_role("heading", name="Prepare revised Fabric plan"))
    with page.expect_response(
        lambda response: urllib.parse.unquote(response.url).endswith(f"/evidence-pins/{evidence_pin['id']}/fabric-plan")
        and response.request.method == "POST"
    ) as fabric_plan_response:
        plan_form.get_by_role("button", name="Create AgentOS plan review").click()
    assert fabric_plan_response.value.status == 201, fabric_plan_response.value.text()
    fabric_plan_run_id = fabric_plan_response.value.json()["id"]
    plan_run_url = f"{FRONTEND_URL}/api/v1/departments/runs/{fabric_plan_run_id}"
    plan_deadline = time.monotonic() + 15
    plan_state_response = api.get(plan_run_url, headers={"Authorization": f"Bearer {PLAN_REVIEWER_TOKEN}"})
    assert plan_state_response.status == 200, plan_state_response.text()
    plan_state = plan_state_response.json()
    import_node = next((node for node in plan_state["nodes"] if node["role"] == "import_plan" and node["status"] == "passed"), None)
    while import_node is None and time.monotonic() < plan_deadline:
        time.sleep(0.1)
        plan_state_response = api.get(plan_run_url, headers={"Authorization": f"Bearer {PLAN_REVIEWER_TOKEN}"})
        assert plan_state_response.status == 200, plan_state_response.text()
        plan_state = plan_state_response.json()
        import_node = next((node for node in plan_state["nodes"] if node["role"] == "import_plan" and node["status"] == "passed"), None)
    assert import_node is not None, "AgentOS did not import the revised evidence-bound Fabric plan"
    imported_claim = import_node["output_json"]["evidence_bundles"][0]["claims"][0]["text"]
    assert "Compare against an independent pinned source." in imported_claim
    assert "The pinned source compares the independent result" in imported_claim
    page.get_by_text("AgentOS plan review created").wait_for()

    connect_browser_reviewer(PLAN_AUTHOR_TOKEN, "e2e.plan-author")
    page.get_by_text("Reopening condition met", exact=False).click()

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
    page.goto(FRONTEND_URL, wait_until="domcontentloaded")
    reopening_card = page.locator("details").filter(has_text="Reopening condition met").first
    reopening_card.locator("summary").click()
    page.get_by_role("link", name="Inspect linked Atlas observation").click()
    page.wait_for_url(f"**/atlas?observation={observation_id}")
    page.get_by_role("heading", name="Watchlist signal evaluator").wait_for()
    page.get_by_text(f"{observation_id} · {signals[0]['id']}", exact=True).wait_for()
    page.goto(FRONTEND_URL, wait_until="domcontentloaded")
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


def test_reviewer_session_refresh(page: Page, token_state: dict[str, str | bool]) -> None:
    """Protected data recovers on the current route as soon as a reviewer signs in."""
    print("-> Testing reviewer session refresh on /evidence...")
    token_state["inject_auth"] = False
    sign_out = page.get_by_role("button", name="Sign out")
    if sign_out.count():
        sign_out.click()
    page.goto(f"{FRONTEND_URL}/evidence", wait_until="networkidle")
    page.locator(".panel[role='alert']").wait_for()
    assert "Reviewer session required" in page.locator(".panel[role='alert']").inner_text()
    expect(page.get_by_text("Use a token provisioned for your workspace.", exact=False)).to_be_visible()
    expect(page.get_by_text("make init-local", exact=True)).to_be_visible()
    expect(page.locator("#reviewer-token")).to_have_attribute("aria-describedby", "reviewer-token-help")
    page.get_by_label("Reviewer token").fill(PLAN_AUTHOR_TOKEN)
    page.get_by_role("button", name="Connect", exact=True).click()
    page.get_by_text("Reviewer · e2e.plan-author").wait_for()
    expect(page.get_by_text("Tenant · legacy", exact=True)).to_be_visible()
    page.get_by_text("Atlas access · 14 capabilities", exact=True).click()
    expect(page.get_by_text("evidence.submit", exact=True)).to_be_visible()
    expect(page.get_by_text("AgentOS operator permissions are configured separately.", exact=True)).to_be_visible()
    page.get_by_text("No bundles are retained for this reviewer yet.", exact=True).wait_for(timeout=10000)
    token_state["inject_auth"] = True
    print("   PASS: signing in refetched protected evidence data without navigating away")


def test_reviewer_scope_denial(page: Page, token_state: dict[str, str | bool]) -> None:
    """Show a useful, permission-aware message when a connected reviewer lacks scope."""
    print("-> Testing reviewer permission guidance on /evidence...")
    token_state["inject_auth"] = False
    if page.get_by_role("button", name="Sign out").count():
        page.get_by_role("button", name="Sign out").click()
    page.get_by_label("Reviewer token").fill(READ_ONLY_REVIEWER_TOKEN)
    page.get_by_role("button", name="Connect", exact=True).click()
    page.get_by_text("Reviewer · e2e.read-only-reviewer").wait_for()
    page.get_by_text("Atlas access · 2 capabilities", exact=True).click()
    expect(page.get_by_text("evidence.read", exact=True)).to_be_visible()
    expect(page.get_by_text("evidence.submit", exact=True)).to_have_count(0)
    with page.expect_response(
        lambda response: response.request.method == "POST"
        and response.url.endswith("/api/v1/atlas/hardware-evidence")
    ) as denied_response:
        page.get_by_label("Measurement bundle (.zip)").set_input_files({
            "name": "e2e-permission-check.zip", "mimeType": "application/zip", "buffer": _hardware_bundle_zip(),
        })
    assert denied_response.value.status == 403
    denial = page.locator(".panel[role='alert']").inner_text()
    assert "not allowed for the connected reviewer" in denial
    assert "lacks the required Atlas capability" in denial
    assert "evidence.submit" in denial
    assert "required permission" in denial
    page.get_by_role("button", name="Sign out").click()
    page.get_by_label("Reviewer token").fill(PLAN_AUTHOR_TOKEN)
    page.get_by_role("button", name="Connect", exact=True).click()
    page.get_by_text("Reviewer · e2e.plan-author").wait_for()
    token_state["token"] = PLAN_AUTHOR_TOKEN
    token_state["inject_auth"] = True
    print("   PASS: 403 explained the missing capability and restored normal access")


def _hardware_bundle_zip() -> bytes:
    run_id = "e2e-hardware-run"
    digest = lambda value: hashlib.sha256(value).hexdigest()
    stdout, stderr = b"fixture output\n", b""
    measurements = {
        "manifest_run_id": run_id,
        "summary": {
            "baseline": {"mean_elapsed_s": 2.0, "quality_passes": 1, "quality_failures": 0,
                         "successes": 1, "failures": 0, "attempts": 1},
            "speculative": {"mean_elapsed_s": 1.5, "quality_passes": 1, "quality_failures": 0,
                            "successes": 1, "failures": 0, "attempts": 1},
        },
        "runs": [{
            "condition": "baseline", "phase": "measured", "status": "ok",
            "stdout_path": "raw/measured-baseline-primary-001.stdout.txt",
            "stdout_sha256": digest(stdout),
            "stderr_path": "raw/measured-baseline-primary-001.stderr.txt",
            "stderr_sha256": digest(stderr),
        }],
    }
    manifest = {
        "schema_version": "signal-desk-hardware-run-v1", "run_id": run_id,
        "evidence_class": "unknown", "host_attestation": "unknown",
        "runtime": {"source_code": {"script_sha256": "a" * 64,
                    "repository_revision": None, "repository_clean": None}},
        "workload": {"source": {"sha256": "b" * 64}},
        "models": {"target": {"sha256": "c" * 64, "bytes": 10},
                   "draft": {"sha256": "d" * 64, "bytes": 11}},
    }
    members = {
        "manifest.json": json.dumps(manifest).encode(),
        "measurements.json": json.dumps(measurements).encode(),
        "raw/measured-baseline-primary-001.stdout.txt": stdout,
        "raw/measured-baseline-primary-001.stderr.txt": stderr,
    }
    index = {
        "schema_version": "signal-desk-artifact-index-v1", "manifest_run_id": run_id,
        "evidence_class": "unknown",
        "artifacts": {name: {"sha256": digest(value), "bytes": len(value)}
                      for name, value in members.items()},
    }
    members["artifact-index.json"] = json.dumps(index).encode()
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, value in members.items():
            archive.writestr(name, value)
    return output.getvalue()


def test_hardware_evidence_user_journey(page: Page, token_state: dict[str, str | bool]) -> None:
    """Exercise ZIP intake, independent review, and candidate creation through the UI."""
    print("-> Testing /evidence intake → independent review → Watchlist candidate...")
    token_state["inject_auth"] = False
    token_state["token"] = PLAN_AUTHOR_TOKEN
    if page.get_by_role("button", name="Sign out").count():
        page.get_by_role("button", name="Sign out").click()
    page.get_by_label("Reviewer token").fill(PLAN_AUTHOR_TOKEN)
    page.get_by_role("button", name="Connect", exact=True).click()
    page.get_by_text("Reviewer · e2e.plan-author").wait_for()
    bundle_attempts = 0
    def fail_first_bundle_list_request(route):
        nonlocal bundle_attempts
        bundle_attempts += 1
        if bundle_attempts == 1:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"detail": "Temporary evidence list outage"}),
            )
        else:
            route.continue_()

    page.route("**/api/v1/atlas/hardware-evidence?refresh=1", fail_first_bundle_list_request)
    with page.expect_response(lambda response: "/api/v1/atlas/hardware-evidence?refresh=1" in response.url) as failed_bundles:
        page.get_by_role("button", name="Refresh", exact=True).click()
    assert failed_bundles.value.status == 503
    page.get_by_role("heading", name="Hardware evidence", level=1).wait_for()
    page.get_by_text("Bundle list unavailable: Temporary evidence list outage Check your reviewer access, then retry.", exact=True).wait_for()
    page.unroute("**/api/v1/atlas/hardware-evidence?refresh=1", fail_first_bundle_list_request)
    with page.expect_response(lambda response: "/api/v1/atlas/hardware-evidence?refresh=1" in response.url) as retried_bundles:
        page.get_by_role("button", name="Retry retained bundles").click()
    assert retried_bundles.value.status == 200
    page.get_by_text("No bundles are retained for this reviewer yet.", exact=True).wait_for()
    archive = _hardware_bundle_zip()
    with page.expect_response(
        lambda response: response.request.method == "POST"
        and response.url.endswith("/api/v1/atlas/hardware-evidence")
    ) as upload_response:
        page.get_by_label("Measurement bundle (.zip)").set_input_files({
            "name": "e2e-hardware-bundle.zip", "mimeType": "application/zip", "buffer": archive,
        })
    assert upload_response.value.status == 200, upload_response.value.text()
    bundle = upload_response.value.json()
    page.get_by_text(bundle["id"], exact=True).wait_for()
    page.get_by_text("Verification: integrity_valid", exact=True).wait_for()

    page.get_by_role("button", name="Sign out").click()
    page.get_by_label("Reviewer token").fill(HARDWARE_REVIEWER_TOKEN)
    page.get_by_role("button", name="Connect", exact=True).click()
    page.get_by_text("Reviewer · e2e.hardware-independent-reviewer").wait_for()
    page.get_by_text(bundle["id"], exact=True).wait_for()
    page.get_by_label("Rationale", exact=True).fill("Inspected the digest-bound synthetic fixture bundle.")
    with page.expect_response(
        lambda response: response.request.method == "POST"
        and response.url.endswith(f"/api/v1/atlas/hardware-evidence/{bundle['id']}/reviews")
    ) as review_response:
        page.get_by_role("button", name="Record review").click()
    assert review_response.value.status == 200, review_response.value.text()
    assert review_response.value.json()["decision"] == "accept"

    signals = authenticated_json("GET", "/atlas/watchlist", PLAN_AUTHOR_TOKEN)
    assert signals, "Expected at least one seeded Watchlist signal for the evidence journey"
    signal_id = signals[0]["id"]
    page.get_by_label("Watchlist signal").select_option(signal_id)
    page.get_by_label("Candidate rationale").fill("Synthetic E2E check of a reviewed bundle metric.")
    with page.expect_response(
        lambda response: response.request.method == "POST"
        and response.url.endswith(f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates")
    ) as candidate_response:
        page.get_by_role("button", name="Create unverified candidate").click()
    assert candidate_response.value.status == 200, candidate_response.value.text()
    candidate = candidate_response.value.json()
    assert candidate["review_status"] == "candidate_unverified"
    page.get_by_text("Unverified Watchlist candidate created.").wait_for()
    inspect_candidate = page.get_by_role("link", name="Inspect this Watchlist candidate")
    inspect_candidate.wait_for()
    assert inspect_candidate.get_attribute("href") == f"/atlas?observation={candidate['id']}"
    token_state["inject_auth"] = True
    token_state["token"] = PLAN_AUTHOR_TOKEN
    print("   PASS: the reviewer UI persisted the verified bundle, independent review, and unverified candidate")


def test_blind_review(
    page: Page,
    token_state: dict[str, str],
    http_errors: list[str],
    console_errors: list[str],
) -> None:
    print("-> [2/7] Testing /blind (Blind Review)...")
    page.goto(f"{FRONTEND_URL}/blind", wait_until="networkidle")
    page.get_by_role("heading", name="Blinded extraction review").wait_for()
    start_btn = page.get_by_role("button", name="Start Blinded Cascade v4 Session")
    token_state["token"] = "invalid-blinded-review-token"
    page.reload(wait_until="networkidle")
    page.get_by_text("Reviewer session required", exact=False).wait_for(timeout=15000)
    expect(start_btn).to_be_disabled()
    # Invalid reviewer access is the expected denial this journey is asserting.
    expected_401 = f"401 {FRONTEND_URL}/api/v1/reviewer/identity"
    while expected_401 in http_errors:
        http_errors.remove(expected_401)
    expected_console_401 = "[error] Failed to load resource: the server responded with a status of 401 (Unauthorized)"
    while expected_console_401 in console_errors:
        console_errors.remove(expected_console_401)
    token_state["token"] = PLAN_AUTHOR_TOKEN
    page.reload(wait_until="networkidle")
    page.get_by_text("Signed in as e2e.plan-author; this account is recorded as the reviewer.", exact=True).wait_for(timeout=15000)
    assert not start_btn.is_disabled(), "Published blinded session should enable for the connected reviewer"
    start_btn.click()

    page.get_by_text("Question 1 of 60", exact=True).wait_for(timeout=15000)
    assert "run=" in page.url, "Published comparison ID was not saved in the session URL"
    page.get_by_role("button", name="Resume timed verification").click()
    accept = page.get_by_role("button", name="Accept as supplied")
    expect(accept).to_be_enabled(timeout=5000)
    accept.click()
    page.get_by_text("Question 2 of 60", exact=True).wait_for(timeout=15000)

    # A temporary outage while restoring a saved session must leave a direct retry action.
    def fail_saved_session_restore(route) -> None:
        if route.request.method == "GET":
            route.fulfill(status=503, json={"detail": "Temporary session-store outage"})
        else:
            route.continue_()

    page.route("**/api/v1/decisions/extraction/blind/*", fail_saved_session_restore)
    with page.expect_response(lambda response: "/blind/" in response.url and response.request.method == "GET" and response.status == 503):
        page.reload(wait_until="networkidle")
    page.get_by_role("alert").get_by_text("Temporary session-store outage").wait_for()
    page.get_by_role("button", name="Retry restoring saved review").wait_for()
    expected_restore_503 = next(error for error in http_errors if error.startswith("503 ") and "/decisions/extraction/blind/" in error)
    http_errors.remove(expected_restore_503)
    expected_console_503 = "[error] Failed to load resource: the server responded with a status of 503 (Service Unavailable)"
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)
    page.unroute("**/api/v1/decisions/extraction/blind/*", fail_saved_session_restore)
    with page.expect_response(lambda response: "/blind/" in response.url and response.request.method == "GET" and response.status == 200):
        page.get_by_role("button", name="Retry restoring saved review").click()
    page.get_by_text("Question 2 of 60", exact=True).wait_for(timeout=15000)
    page.get_by_role("progressbar", name="Review progress").wait_for()
    for completed in range(1, 60):
        page.get_by_role("button", name="Resume timed verification").click()
        if completed == 1:
            page.get_by_role("button", name="Pause timer").click()
            page.get_by_role("button", name="Resume timed verification").click()
        accept = page.get_by_role("button", name="Accept as supplied")
        expect(accept).to_be_enabled(timeout=5000)
        accept.click()
        if completed < 59:
            page.get_by_text(f"Question {completed + 2} of 60", exact=True).wait_for(timeout=15000)

    page.get_by_role("heading", name="Review complete").wait_for(timeout=15000)
    expect(page.get_by_text("60 judgments recorded.", exact=True)).to_be_visible()
    with page.expect_response(lambda response: "/blind/" in response.url and response.url.endswith("/receipt") and response.status == 200) as receipt_response:
        page.get_by_role("link", name="Open review receipt").click()
    receipt = receipt_response.value.json()
    assert len(receipt["judgments"]) == 60, "Completed blinded receipt did not contain every judgment"
    assert all("item" not in judgment for judgment in receipt["judgments"]), "Receipt exposed masked item tokens"
    print("   PASS: reviewer completed all 60 judgments, resumed after reload, and opened the blinded receipt")


def test_fabric(page: Page) -> None:
    print("-> [3/7] Testing /fabric (FabricOS)...")
    page.goto(f"{FRONTEND_URL}/fabric", wait_until="networkidle")
    page.get_by_role("heading", name="Inference & rollout fabric").wait_for()
    page.get_by_role("heading", name="Speculative decoding (0.5B→7B vs 1.5B→7B)").wait_for()
    page.get_by_role("img", name="Decode roofline, idealized model.").wait_for()
    page.get_by_role("img", name="KL guard across").wait_for()
    page.get_by_text("Inspect all KL guard values", exact=True).click()
    kl_table = page.get_by_role("table", name="KL guard curve values")
    assert kl_table.locator("tbody tr").count() >= 2, "KL curve data alternative is empty"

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
    planner = page.locator("section.panel", has=page.get_by_role("heading", name="Unified Pareto Cluster & Serving Planner"))
    expect(planner.locator(".tag")).not_to_have_text("Calculating", timeout=15000)
    ttft_sla = planner.locator("label").filter(has_text="TTFT SLA (ms)").locator('input[type="range"]')
    assert ttft_sla.input_value() == "3000"
    page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=FRONTEND_URL)
    with page.expect_response(
        lambda response: "/api/v1/fabric/plan" in response.url
        and response.request.method == "POST"
        and json.loads(response.request.post_data or "{}").get("ttft_sla_ms") == 50
    ) as plan_response:
        ttft_sla.press("Home")
    assert plan_response.value.status == 200, plan_response.value.text()
    plan_result = plan_response.value.json()
    assert plan_result["agent_os_planning_context"]["ttft_sla_ms"] == 50
    assert plan_result["total_candidates_evaluated"] > 0
    expect(planner.locator("span.tag")).to_have_text("SLA FAIL", timeout=15000)
    copy_button = planner.get_by_role("button", name="Copy planning context")
    copy_button.click()
    page.get_by_text("Planning context copied to clipboard.", exact=True).wait_for(timeout=5000)
    copied = json.loads(page.evaluate("() => navigator.clipboard.readText()"))
    assert copied == plan_result["agent_os_planning_context"], "Copied context did not match the selected planner inputs"
    planner.get_by_role("link", name="Review plan in AgentOS →").click()
    page.wait_for_url("**/agents?blueprint=roofline-plan-review*", timeout=15000)
    page.get_by_text("Fabric policy (simulated)", exact=False).wait_for(timeout=10000)
    atlas_select = page.get_by_label("Atlas evidence source")
    atlas_select.wait_for(state="visible", timeout=10000)
    page.wait_for_function(
        "() => document.querySelectorAll('select[aria-label=\"Atlas evidence source\"] option').length > 1",
        timeout=15000,
    )
    first_theme_value = atlas_select.locator("option").nth(1).get_attribute("value")
    assert first_theme_value, "Expected at least one Atlas theme option for Fabric plan review"
    with page.expect_response(
        lambda r: "/api/v1/atlas/contracts/evidence-bundles/" in r.url and r.status == 200
    ):
        atlas_select.select_option(first_theme_value)
    with page.expect_response(
        lambda r: "/api/v1/fabric/plan-review-contract" in r.url and r.request.method == "POST" and r.status == 200
    ):
        page.get_by_role("button", name="Build Fabric plan contract").click()
    page.get_by_text("Built digest-pinned simulated Fabric plan contract", exact=False).wait_for(timeout=10000)
    with page.expect_response(
        lambda r: "/api/v1/departments/runs" in r.url and r.request.method == "POST" and r.status == 201
    ) as launch_resp:
        page.get_by_role("button", name="Launch virtual department").click()
    launched_run_id = launch_resp.value.json()["id"]
    page.wait_for_url(f"**/agents?run={launched_run_id}", timeout=10000)
    dag_panel = page.locator("section.panel", has=page.get_by_role("heading", name="Department DAG"))
    try:
        expect(dag_panel.locator("span.tag").first).to_have_text("completed", timeout=20000)
    except Exception as exc:
        raise AssertionError(f"roofline-plan-review did not complete; DAG panel:\n{dag_panel.inner_text()}") from exc
    print(f"   PASS: /fabric -> /agents built digest-pinned contract and completed roofline-plan-review run {launched_run_id}; decode speedup={decode_card}, regime={regime_tag!r}")


def test_lab_worker_backpressure(page: Page, http_errors: list[str], console_errors: list[str]) -> None:
    print("-> [4/7] Testing /labs worker backpressure...")
    run_path = "**/api/v1/labs/*/*/run"
    responses = 0
    history_polls_after_submit = 0
    disposition_saved = False

    def return_history(route):
        nonlocal history_polls_after_submit
        events = []
        if responses >= 1:
            events.append({
                "execution_id": "fixture-rejected-run", "lab_id": "fixture-lab",
                "created_by": "e2e.plan-author", "status": "rejected",
                "reason": "Lab worker is at its local execution limit",
                "events": [
                    {"status": "running", "at": "2026-12-06T00:00:00+00:00", "reason": None},
                    {"status": "rejected", "at": "2026-12-06T00:00:01+00:00", "reason": "Lab worker is at its local execution limit"},
                ],
            })
        if responses >= 2:
            history_polls_after_submit += 1
            statuses = (
                ("queued", [{"status": "queued", "at": "2026-12-06T00:00:02+00:00", "reason": None}])
                if history_polls_after_submit == 1 else
                ("completed", [
                    {"status": "queued", "at": "2026-12-06T00:00:02+00:00", "reason": None},
                    {"status": "running", "at": "2026-12-06T00:00:03+00:00", "reason": None},
                    {"status": "completed", "at": "2026-12-06T00:00:04+00:00", "reason": None},
                ])
            )
            events.append({
                "execution_id": "fixture-completed-run", "lab_id": "fixture-lab",
                "created_by": "e2e.plan-author", "status": statuses[0], "reason": None,
                "events": statuses[1],
            })
            events.extend([
                {
                    "execution_id": "fixture-uncertain-source", "lab_id": "fixture-lab",
                    "created_by": "e2e.plan-author", "status": "failed", "reason": "Worker response lost; outcome unknown.",
                    "attempts": 3, "recovery_state": "terminal_outcome_unknown", "replay_of_execution_id": None,
                    "replay_children": [{"execution_id": "fixture-uncertain-replay", "status": "completed", "attempts": 1, "recovery_state": "resolved_after_retry"}],
                    "result": None, "events": [{"status": "failed", "at": "2026-12-06T00:00:05+00:00", "reason": "Worker response lost; outcome unknown."}],
                    "disposition": ({"id": "fixture-disposition", "replay_execution_id": "fixture-uncertain-replay",
                        "outcome": "replay_result_accepted", "rationale": "Synthetic final disposition browser fixture.",
                        "created_by": "e2e.plan-author", "created_at": "2026-12-06T00:00:07+00:00",
                        "source_metrics_sha256": None, "replay_metrics_sha256": "b" * 64} if disposition_saved else None),
                    "audit_packet_links": ([{
                        "link_id": "fixture-audit-disposition-link", "packet_id": "fixture-reviewed-packet",
                        "packet_sha256": "c" * 64, "payload_sha256": "d" * 64,
                        "manifest_sha256": "e" * 64, "review_decision_id": "fixture-independent-review",
                        "reviewer": "e2e.independent-reviewer", "review_decision_sha256": "f" * 64,
                        "disposition_id": "fixture-disposition", "disposition_sha256": "1" * 64,
                        "link_sha256": "2" * 64, "integrity_valid": True,
                        "evidence_class": "deterministic_local_lab_simulation",
                        "review_href": "/operations#lab-audit-packet-fixture-reviewed-packet",
                    }] if disposition_saved else []),
                },
                {
                    "execution_id": "fixture-uncertain-replay", "lab_id": "fixture-lab",
                    "created_by": "e2e.plan-author", "status": "completed", "reason": None,
                    "attempts": 1, "recovery_state": "resolved_after_retry", "replay_of_execution_id": "fixture-uncertain-source",
                    "replay_children": [], "result": {"metrics": {"quality": 0.97}, "takeaway": "Replay reproduced the fixture result.",
                        "evidence_class": "deterministic_local_lab_simulation"},
                    "events": [{"status": "completed", "at": "2026-12-06T00:00:06+00:00", "reason": None}], "disposition": None,
                },
            ])
        route.fulfill(status=200, json=events)

    def return_busy_once(route):
        nonlocal responses
        responses += 1
        if responses == 1:
            route.fulfill(
                status=429,
                headers={"Retry-After": "1"},
                json={"detail": "Lab worker is at its local execution limit"},
            )
        else:
            route.fulfill(
                status=202,
                json={
                    "execution_id": "fixture-completed-run",
                    "status": "queued",
                    "takeaway": "Synthetic browser retry fixture.",
                    "evidence_class": "deterministic_local_lab_simulation",
                },
            )

    page.route(run_path, return_busy_once)
    page.route("**/api/v1/labs/runs*", return_history)
    page.goto(f"{FRONTEND_URL}/labs", wait_until="networkidle")
    page.get_by_role("heading", name="Repository labs").wait_for()
    page.locator("svg[role='img'][aria-label*='phase sweep across']").wait_for()
    page.get_by_text("Inspect all phase-sweep values", exact=True).click()
    heatmap_table = page.get_by_role("table", name="values over")
    assert heatmap_table.locator("tbody tr").count() == 11, "Phase-sweep data alternative should expose every row"
    with page.expect_response(
        lambda response: response.request.method == "POST" and "/api/v1/labs/" in response.url
    ) as busy_response:
        page.get_by_role("button", name="Run lab").first.click()
    assert busy_response.value.status == 429
    alert = page.get_by_role("alert")
    alert.get_by_text("The lab worker is busy.", exact=False).wait_for()
    history = page.get_by_role("region", name="Lab execution history")
    history.get_by_text("rejected", exact=True).wait_for()
    expect(alert.get_by_role("button", name="Retry in a moment")).to_be_disabled()
    retry = alert.get_by_role("button", name="Retry lab run")
    expect(retry).to_be_enabled(timeout=3000)
    with page.expect_response(
        lambda response: response.request.method == "POST" and "/api/v1/labs/" in response.url
    ) as retry_response:
        retry.click()
    assert retry_response.value.status == 202
    page.get_by_text("Execution result").wait_for()
    history.get_by_text("queued", exact=True).wait_for()
    history.get_by_text("completed", exact=True).wait_for()
    history.get_by_text("Compare original with replay", exact=True).wait_for()
    history.locator("summary", has_text="Recorded result").click()
    history.get_by_text("Replay reproduced the fixture result.", exact=True).wait_for()
    def record_fixture_disposition(route):
        nonlocal disposition_saved
        body = json.loads(route.request.post_data or "{}")
        assert body == {"outcome": "replay_result_accepted", "rationale": "Replay result reproduced the local fixture."}
        disposition_saved = True
        route.fulfill(status=201, content_type="application/json", body=json.dumps({
            "id": "fixture-disposition", "source_execution_id": "fixture-uncertain-source",
            "replay_execution_id": "fixture-uncertain-replay", **body,
        }))
    page.route("**/api/v1/labs/fixture-uncertain-source/disposition", record_fixture_disposition)
    history.get_by_label("Outcome").select_option("replay_result_accepted")
    history.get_by_label("Rationale").fill("Replay result reproduced the local fixture.")
    with page.expect_response(lambda response: response.request.method == "POST" and response.url.endswith("/labs/fixture-uncertain-source/disposition")) as disposition_response:
        history.get_by_role("button", name="Record final disposition").click()
    assert disposition_response.value.status == 201
    history.get_by_text("Final disposition · replay result accepted", exact=True).wait_for()
    provenance = history.get_by_text("Verified audit packet provenance · integrity valid", exact=True)
    provenance.wait_for()
    provenance.click()
    assert history.get_by_role("link", name="Inspect reviewed packet fixture-reviewed-packet in Operations").get_attribute("href") == "/operations#lab-audit-packet-fixture-reviewed-packet"
    page.unroute("**/api/v1/labs/fixture-uncertain-source/disposition", record_fixture_disposition)
    assert responses == 2
    expected_429 = f"429 {busy_response.value.url}"
    if expected_429 in http_errors:
        http_errors.remove(expected_429)
    # Chromium also emits a console error for the expected HTTP 429. The test has
    # already asserted this exact response and the successful operator retry.
    expected_console_429 = "[error] Failed to load resource: the server responded with a status of 429 (Too Many Requests)"
    if expected_console_429 in console_errors:
        console_errors.remove(expected_console_429)
    page.unroute(run_path, return_busy_once)
    page.unroute("**/api/v1/labs/runs*", return_history)
    print("   PASS: /labs retried backpressure and compared a replay pair with a recorded final disposition")


def test_atlas_watchlist(page: Page, token_state: dict[str, str]) -> None:
    print("-> [5/7] Testing /atlas (AtlasOS)...")
    page.goto(f"{FRONTEND_URL}/atlas", wait_until="networkidle")
    page.get_by_role("heading", name="Evidence radar").wait_for()
    seeded_signals = authenticated_json("GET", "/atlas/watchlist", PLAN_AUTHOR_TOKEN)
    assert seeded_signals, "Expected an Atlas Watchlist source signal"
    seeded_themes = authenticated_json("GET", "/atlas/themes", PLAN_AUTHOR_TOKEN)
    themes_by_slug = {theme["slug"]: theme for theme in seeded_themes}
    first_signal = next(
        (signal for signal in seeded_signals if signal["theme_slug"] in themes_by_slug),
        None,
    )
    assert first_signal is not None, "Expected a Watchlist source signal linked to a seeded Atlas theme"
    signal_theme = themes_by_slug[first_signal["theme_slug"]]
    page.get_by_label("Review theme").select_option(signal_theme["id"])

    # Complete the review-to-Git-proposal path from the human review screen.
    page.get_by_role("heading", name="Meaning Review").wait_for()
    page.get_by_label("Reviewer", exact=True).fill("atlas-e2e-reviewer")
    page.get_by_label("Rationale").fill("E2E review-to-proposal check")
    with page.expect_response(
        lambda r: "/api/v1/atlas/reviews" in r.url and r.request.method == "POST"
    ) as review_resp:
        page.get_by_role("button", name="Submit meaning review").click()
    assert review_resp.value.status == 200, f"Meaning Review returned {review_resp.value.status}"
    meaning_review = review_resp.value.json()
    meaning_review_id = meaning_review["id"]
    meaning_review_theme_id = meaning_review["theme_id"]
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
    assert first_signal_id == first_signal["id"], "Watchlist signal order changed during Atlas test"
    original_status = page.get_by_label(f"Status {first_signal_id}").input_value()

    status_select = page.get_by_label("Evaluation status")
    status_select.select_option("confirmed")
    page.get_by_label("Observed value").fill("2.85")
    page.get_by_label("Observed unit").fill("tok/step")
    page.get_by_role("textbox", name="Evidence", exact=True).fill("E2E verification run")
    page.get_by_label("Evidence source URL").fill("https://example.test/e2e/watchlist")
    page.get_by_label("Evaluator name").fill("atlas-e2e")
    source_run_id = authenticated_json("POST", "/departments/runs", PLAN_AUTHOR_TOKEN, {
        "blueprint_id": "roofline-plan-review",
        "input_contract": revised_plan_input_for_e2e("watchlist-source"),
    })["id"]
    token_state["watchlist_source_run_id"] = source_run_id
    deadline = time.monotonic() + 30
    while True:
        source_run = authenticated_json("GET", f"/departments/runs/{source_run_id}", PLAN_AUTHOR_TOKEN)
        if source_run["status"] == "completed":
            break
        if time.monotonic() >= deadline:
            raise AssertionError(f"Watchlist source AgentOS run did not complete: {source_run['status']}")
        time.sleep(0.2)
    page.get_by_label("AgentOS run ID").fill(source_run_id)
    page.get_by_label("Meaning Review ID").fill(meaning_review_id)

    with page.expect_response(
        lambda r: "/api/v1/atlas/watchlist/evaluate" in r.url and r.request.method == "POST"
    ) as eval_resp:
        page.get_by_role("button", name="Record candidate observation").click()
    assert eval_resp.value.status == 200, f"watchlist/evaluate returned {eval_resp.value.status}"
    observation_id = eval_resp.value.json()["evaluation"]["id"]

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
    created_observation_card = page.locator(f'[id="watchlist-observation-{observation_id}"]')
    source_run_link = created_observation_card.get_by_role("link", name="Inspect linked AgentOS run")
    assert source_run_link.get_attribute("href") == f"/agents?run={source_run_id}"
    review_link = created_observation_card.get_by_role("link", name="Inspect accepted Meaning Review")
    assert review_link.get_attribute("href") == f"/atlas?theme={urllib.parse.quote(meaning_review_theme_id, safe='')}"
    assert created_observation_card.get_by_text(f"review {meaning_review_id}", exact=False).count() == 1

    # Reload and verify the candidate event persists without promoting its signal.
    page.reload(wait_until="networkidle")
    page.get_by_role("button", name="2027 watchlist").click()
    page.get_by_role("heading", name="Watchlist signal evaluator").wait_for()
    persisted_select = page.get_by_label(f"Status {first_signal_id}")
    persisted_select.wait_for(state="visible")
    assert persisted_select.input_value() == original_status, (
        f"Expected published status {original_status!r} after reload, got {persisted_select.input_value()!r}"
    )
    tenant_status = "on_track" if original_status != "on_track" else "watch"
    with page.expect_response(
        lambda r: f"/api/v1/atlas/watchlist/{first_signal_id}" in r.url and r.request.method == "PATCH"
    ) as status_resp:
        persisted_select.select_option(tenant_status)
    assert status_resp.value.status == 200, f"Tenant status override returned {status_resp.value.status}"
    assert persisted_select.input_value() == tenant_status
    owner_statuses = authenticated_json("GET", "/atlas/watchlist", PLAN_AUTHOR_TOKEN)
    other_statuses = authenticated_json("GET", "/atlas/watchlist", OTHER_TENANT_REVIEWER_TOKEN)
    assert next(row["status"] for row in owner_statuses if row["id"] == first_signal_id) == tenant_status
    assert next(row["status"] for row in other_statuses if row["id"] == first_signal_id) == original_status
    persisted_candidate = page.get_by_label("Recent candidate observations")
    persisted_candidate.get_by_text("E2E verification run", exact=True).wait_for()
    persisted_candidate.get_by_text("candidate unverified", exact=True).first.wait_for()
    owner_rows = authenticated_json("GET", f"/atlas/watchlist/observations?observation_id={observation_id}", PLAN_AUTHOR_TOKEN)
    assert [row["id"] for row in owner_rows] == [observation_id]
    other_rows = authenticated_json("GET", f"/atlas/watchlist/observations?observation_id={observation_id}", OTHER_TENANT_REVIEWER_TOKEN)
    assert other_rows == [], f"A different tenant could read private candidate {observation_id}"
    page.goto(f"{FRONTEND_URL}/atlas?observation={observation_id}", wait_until="networkidle")
    page.get_by_role("heading", name="Watchlist signal evaluator").wait_for()
    exact_observation = page.locator(f'[id="watchlist-observation-{observation_id}"]')
    exact_observation.wait_for(state="visible")
    exact_observation.get_by_text("E2E verification run", exact=True).wait_for()
    assert page.locator(f'[id="watchlist-observation-{observation_id}"]').count() == 1
    assert exact_observation.get_by_role("link", name="Inspect linked AgentOS run").get_attribute("href") == f"/agents?run={source_run_id}"
    observation_review_link = exact_observation.get_by_role("link", name="Inspect accepted Meaning Review")
    assert observation_review_link.get_attribute("href") == f"/atlas?theme={urllib.parse.quote(meaning_review_theme_id, safe='')}"
    observation_review_link.click()
    page.get_by_role("heading", name="Meaning Review").wait_for()
    assert page.get_by_label("Review theme").input_value() == meaning_review_theme_id
    page.goto(f"{FRONTEND_URL}/atlas?observation={observation_id}", wait_until="networkidle")
    exact_observation = page.locator(f'[id="watchlist-observation-{observation_id}"]')
    exact_observation.wait_for(state="visible")
    exact_observation.get_by_role("link", name="Inspect linked AgentOS run").click()
    assert page.url.endswith(f"/agents?run={source_run_id}")
    page.get_by_role("heading", name="Plan decision and local simulation").wait_for()
    page.get_by_role("region", name="Durable AgentOS job history").wait_for()
    # Freeze the exact candidate, then inspect the immutable proposal by tenant-scoped ID.
    page.goto(f"{FRONTEND_URL}/atlas?observation={observation_id}", wait_until="networkidle")
    proposal_button = page.get_by_role("button", name="Prepare PR proposal for 1 observations")
    proposal_button.wait_for(state="visible")
    with page.expect_response(
        lambda r: "/api/v1/atlas/watchlist/observations/proposals" in r.url and r.request.method == "POST"
    ) as watchlist_proposal_resp:
        proposal_button.click()
    assert watchlist_proposal_resp.value.status == 200, (
        f"watchlist proposal returned {watchlist_proposal_resp.value.status}"
    )
    watchlist_proposal = watchlist_proposal_resp.value.json()
    watchlist_proposal_id = watchlist_proposal["id"]
    proposal_detail = page.get_by_role("region", name="Frozen Watchlist proposal details")
    proposal_detail.wait_for(state="visible")
    proposal_detail.get_by_text(watchlist_proposal["record_sha256"], exact=False).wait_for()
    proposal_detail.get_by_role("link", name=f"Inspect observation {observation_id}").wait_for()
    assert watchlist_proposal["source_observation_ids"] == [observation_id]
    page.goto(f"{FRONTEND_URL}/atlas?proposal={watchlist_proposal_id}", wait_until="networkidle")
    proposal_detail = page.get_by_role("region", name="Frozen Watchlist proposal details")
    proposal_detail.wait_for(state="visible")
    proposal_detail.get_by_text(watchlist_proposal["payload_sha256"], exact=False).wait_for()
    delivery_path = f"/atlas/publication/watchlist_observation_candidates/{watchlist_proposal_id}/events"
    delivery = authenticated_json("POST", delivery_path, PLAN_AUTHOR_TOKEN, {
        "report_key": f"watchlist-e2e-{uuid4().hex}",
        "snapshot_sha256": watchlist_proposal["snapshot_sha256"],
        "base_revision": watchlist_proposal["base_revision"],
        # Synthetic publication coordinates let the local adapter exercise the
        # signed CI path; they do not refer to a real GitHub publication.
        "status": "published",
        "branch": "codex/e2e-watchlist-proposal",
        "commit": "d" * 40,
        "pull_request_url": "https://github.com/mehtama1234/frontier-signal-atlas/pull/999",
        "changed_paths": ["data/watchlist-observation-candidates.json"],
        "artifact_sha256": {"data/watchlist-observation-candidates.json": "a" * 64},
        "ci_status": "not_observed",
    })
    assert delivery["event"]["status"] == "published"
    owner_delivery_events = authenticated_json("GET", delivery_path, PLAN_AUTHOR_TOKEN)
    assert [item["id"] for item in owner_delivery_events] == [delivery["id"]]
    assert owner_delivery_events[0]["event_sha256"] == delivery["event_sha256"]
    webhook_result = signed_github_workflow({
        "repository": {"full_name": "mehtama1234/frontier-signal-atlas"},
        "workflow_run": {
            "id": 987654321,
            "name": "Synthetic Atlas delivery validation",
            "status": "completed",
            "event": "pull_request",
            "conclusion": "success",
            "head_sha": "d" * 40,
            "html_url": "https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/987654321",
            "updated_at": "2026-12-06T12:00:00Z",
            "head_repository": {"full_name": "mehtama1234/frontier-signal-atlas"},
            "pull_requests": [{
                "number": 999,
                "base": {"repo": {"full_name": "mehtama1234/frontier-signal-atlas"}},
                "head": {"sha": "d" * 40},
            }],
        },
    })
    assert webhook_result["recorded"] == 1 and webhook_result["ci_status"] == "success"
    owner_delivery_events = authenticated_json("GET", delivery_path, PLAN_AUTHOR_TOKEN)
    assert len(owner_delivery_events) == 2
    ci_event = next(item for item in owner_delivery_events if item["event"].get("source") == "github_signed_webhook")
    assert ci_event["event"]["observation"] == "github_hmac_authenticated_workflow_run"
    page.reload(wait_until="networkidle")
    delivery_history = page.get_by_role("region", name="Frozen proposal delivery history")
    delivery_history.get_by_text("published · CI not observed", exact=False).wait_for()
    delivery_history.get_by_text(delivery["event_sha256"], exact=False).wait_for()
    delivery_history.get_by_text("reported by e2e.plan-author", exact=False).wait_for()
    delivery_history.get_by_text("GitHub CI · CI success", exact=False).wait_for()
    delivery_history.get_by_role("link", name="Inspect workflow 987654321").wait_for()
    delivery_history.get_by_text(ci_event["event_sha256"], exact=False).wait_for()
    other_delivery_status, other_delivery_events = authenticated_status(
        "GET", delivery_path, OTHER_TENANT_REVIEWER_TOKEN
    )
    assert other_delivery_status == 404, (
        f"A different tenant could inspect delivery history: {other_delivery_status} {other_delivery_events}"
    )
    proposal_detail = page.get_by_role("region", name="Frozen Watchlist proposal details")
    proposal_detail.get_by_role("link", name=f"Inspect observation {observation_id}").click()
    assert page.url.endswith(f"/atlas?observation={observation_id}")
    page.locator(f'[id="watchlist-observation-{observation_id}"]').wait_for(state="visible")
    other_proposal_read_status, other_proposal_read = authenticated_status(
        "GET", f"/atlas/watchlist/observations/proposals/{watchlist_proposal_id}", OTHER_TENANT_REVIEWER_TOKEN
    )
    assert other_proposal_read_status == 404, (
        f"A different tenant could inspect frozen proposal: {other_proposal_read_status} {other_proposal_read}"
    )
    other_proposal_status, other_proposal = authenticated_status(
        "POST", "/atlas/watchlist/observations/proposals", OTHER_TENANT_REVIEWER_TOKEN,
        {"observation_ids": [observation_id]},
    )
    assert other_proposal_status == 404, f"A different tenant exported candidate: {other_proposal_status} {other_proposal}"
    print(f"   PASS: /atlas kept candidate writes private and isolated manual Watchlist status '{first_signal_id}' to its tenant")


def test_atlas_to_labs_handoff(page: Page) -> None:
    print("-> Testing Atlas theme to associated repository lab handoff...")
    catalog = authenticated_json("GET", "/labs", PLAN_AUTHOR_TOKEN)
    themes = authenticated_json("GET", "/atlas/themes", PLAN_AUTHOR_TOKEN)
    pair = next(
        ((theme, lab) for theme in themes for lab in catalog
         if theme["repo_id"] == lab["repo_id"] and lab["topic"] in (theme["title"], theme["slug"])),
        None,
    )
    assert pair is not None, "Expected a catalog lab associated with an Atlas theme"
    theme, lab = pair
    detail = authenticated_json("GET", f"/atlas/themes/{urllib.parse.quote(theme['id'], safe='')}", PLAN_AUTHOR_TOKEN)
    assert any(item["id"] == lab["id"] for item in detail["labs"]), "Theme detail must expose its associated lab"

    page.goto(f"{FRONTEND_URL}/atlas", wait_until="networkidle")
    page.locator(".grid .card.click").filter(has_text=theme["title"]).click()
    page.get_by_role("dialog", name="Theme evidence").wait_for()
    page.get_by_role("link", name=f"Open {lab['topic'] or lab['lab_id']} in Repository labs →").click()
    page.wait_for_url(f"**/labs?repo={urllib.parse.quote(lab['repo_id'])}&lab={urllib.parse.quote(lab['lab_id'])}#repository-lab-**")
    row = page.locator(f"#repository-lab-{urllib.parse.quote(lab['repo_id'], safe='')}-{urllib.parse.quote(lab['lab_id'], safe='')}")
    expect(row).to_have_class("linked-lab")
    page.get_by_text("Opened from Atlas. The associated lab is highlighted below; review its repository and topic before running it.", exact=True).wait_for()
    expect(row.get_by_role("button", name="Run lab")).to_be_enabled()


def test_atlas_workspace_navigation(page: Page) -> None:
    print("-> Testing Atlas workspace deep links and browser history...")
    page.goto(f"{FRONTEND_URL}/atlas?view=claims", wait_until="networkidle")
    claims_tab = page.get_by_role("button", name="Red-team claim audit")
    claims_tab.wait_for()
    assert claims_tab.get_attribute("aria-pressed") == "true"

    page.get_by_role("button", name="Paper findings").click()
    page.wait_for_url("**/atlas?view=papers")
    assert page.get_by_role("button", name="Paper findings").get_attribute("aria-pressed") == "true"
    page.reload(wait_until="networkidle")
    assert page.get_by_role("button", name="Paper findings").get_attribute("aria-pressed") == "true"

    page.go_back(wait_until="networkidle")
    page.wait_for_url("**/atlas?view=claims")
    assert page.get_by_role("button", name="Red-team claim audit").get_attribute("aria-pressed") == "true"

    page.get_by_role("button", name="Themes & 3-lens matrix").click()
    repo_filter = page.get_by_label("Repository")
    repo_filter.wait_for()
    repo_filter.select_option(index=1)
    repo_value = repo_filter.input_value()
    assert page.evaluate("new URLSearchParams(location.search).get('repo')") == repo_value
    page.get_by_role("button", name="information", exact=True).click()
    assert page.evaluate("new URLSearchParams(location.search).get('limit')") == "information"
    search = page.get_by_label("Search themes")
    search.fill("agent")
    assert page.evaluate("new URLSearchParams(location.search).get('q')") == "agent"
    page.reload(wait_until="networkidle")
    assert repo_filter.input_value() == repo_value
    assert page.get_by_role("button", name="information", exact=True).get_attribute("aria-pressed") == "true"
    assert page.get_by_label("Search themes").input_value() == "agent"

    page.go_back(wait_until="networkidle")
    assert page.evaluate("new URLSearchParams(location.search).get('repo')") == repo_value
    assert page.evaluate("new URLSearchParams(location.search).get('limit')") is None
    assert page.get_by_label("Search themes").input_value() == ""
    page.go_forward(wait_until="networkidle")
    assert page.get_by_label("Search themes").input_value() == "agent"
    print("   PASS: Atlas workspaces and repository, limit, and search filters survive reload and browser history")


def test_agents(page: Page, token_state: dict[str, str], provider_stub: dict) -> str:
    print("-> [6/7] Testing /agents (AgentOS)...")
    stream_requests = []
    page.on(
        "request",
        lambda request: stream_requests.append(request)
        if request.url.endswith(f"/api/v1/departments/runs/{RESTORED_RUN_ID}/stream")
        else None,
    )
    page.goto(f"{FRONTEND_URL}/agents?run={RESTORED_RUN_ID}", wait_until="networkidle")
    assert stream_requests, "AgentOS run detail did not open its live event stream"
    assert stream_requests[-1].headers.get("authorization") == f"Bearer {PLAN_AUTHOR_TOKEN}", (
        "AgentOS live event stream must use the connected workspace reviewer token"
    )
    restored_history = page.get_by_role("region", name="Durable AgentOS job history")
    restored_history.get_by_text("Run created by · e2e.plan-author", exact=True).wait_for(timeout=15000)
    restored_history.get_by_text("Job status · completed", exact=True).wait_for(timeout=15000)
    restored_history.get_by_text("Attempts · 2", exact=True).wait_for()
    restored_history.get_by_text("agent job claimed · attempt 1", exact=False).wait_for()
    restored_history.get_by_text("agent job claimed · attempt 2 · recovered after attempt 1", exact=False).wait_for()
    restored_history.get_by_text("agent job completed · attempt 2", exact=False).wait_for()
    restored_history.get_by_text("Event history integrity · verified", exact=True).wait_for()
    restored_history.get_by_text("run started", exact=False).wait_for()
    restored_history.get_by_text("agent job queued", exact=False).wait_for()
    restored_history.get_by_text("Ledger sequence 0 · event SHA-256", exact=False).wait_for()
    restored_history.get_by_text("Ledger sequence 1 · event SHA-256", exact=False).wait_for()
    restored_history.get_by_text("Ledger sequence 2 · event SHA-256", exact=False).wait_for()
    restored_history.get_by_text("Ledger sequence 3 · event SHA-256", exact=False).wait_for()
    restored_history.get_by_text("Ledger sequence 4 · event SHA-256", exact=False).wait_for()
    page.goto(f"{FRONTEND_URL}/agents?run={RESTORED_LEGACY_RUN_ID}", wait_until="networkidle")
    legacy_history = page.get_by_role("region", name="Durable AgentOS job history")
    legacy_history.get_by_text("Run created by · unknown legacy actor", exact=True).wait_for(timeout=15000)
    print("   PASS: tenant-scoped AgentOS detail inspected a completed run restored from a fresh SQLite backup")
    print("   PASS: restored run history preserves unknown legacy actor attribution without guessing")
    page.goto(f"{FRONTEND_URL}/agents", wait_until="networkidle")
    page.get_by_role("heading", name="Virtual departments").wait_for()

    # A durable Watchlist audit must navigate to the exact shared signal in Atlas.
    audit_select = page.locator("select").first
    audit_select.select_option("2027-watchlist-audit")
    with page.expect_response(
        lambda r: "/api/v1/departments/runs" in r.url and r.request.method == "POST"
    ) as audit_launch:
        page.get_by_role("button", name="Launch virtual department").click()
    assert audit_launch.value.status in (200, 201), f"Watchlist audit launch returned {audit_launch.value.status}"
    audit_run_id = audit_launch.value.json()["id"]
    audit_dag = page.locator("section.panel", has_text="Department DAG")
    audit_dag.locator("span.tag", has_text="completed").wait_for(timeout=30000)
    page.goto(f"{FRONTEND_URL}/agents?run={audit_run_id}", wait_until="networkidle")
    audit_detail = authenticated_json("GET", f"/departments/runs/{audit_run_id}", PLAN_AUTHOR_TOKEN)
    audit_ids = audit_detail["watchlist_audits"][0]["watchlist_signal_ids"]
    assert audit_ids, "Watchlist audit should reference at least one signal"
    audit_history = page.locator("section.panel", has_text="2027 Watchlist audit")
    signal_link = audit_history.get_by_role("link", name=audit_ids[0], exact=True)
    signal_href = signal_link.get_attribute("href")
    assert signal_href == f"/atlas?signal={audit_ids[0]}"
    signal_link.click()
    page.get_by_role("heading", name="Watchlist signal evaluator").wait_for()
    page.locator(f'select[aria-label="Evaluate signal"] option[value="{audit_ids[0]}"]').wait_for(state="attached")
    assert page.get_by_label("Evaluate signal").input_value() == audit_ids[0]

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
    job_history = page.get_by_role("region", name="Durable AgentOS job history")
    durable_detail = authenticated_json("GET", f"/departments/runs/{agent_run_id}", PLAN_AUTHOR_TOKEN)
    job_history.get_by_text("Job status · completed", exact=True).wait_for(timeout=15000)
    assert durable_detail["agent_job"]["attempts"] >= 1
    job_history.get_by_text(f"Attempts · {durable_detail['agent_job']['attempts']}", exact=True).wait_for(timeout=15000)
    job_history.get_by_text("agent job claimed · attempt 1", exact=False).wait_for(timeout=15000)
    job_history.get_by_text("agent job completed · attempt 1", exact=False).wait_for(timeout=15000)
    job_history.get_by_text("Event history integrity · verified", exact=True).wait_for()
    print("   PASS: /agents resumed the linked research-paper-to-mml run from its deep link")

    # Exercise cancellation against a deliberately slow local OpenAI-compatible provider.
    provider_stub["started"].clear()
    provider_stub["requests"] = 0
    agent_detail_requests = []
    cancellable = authenticated_json("POST", "/departments/runs", PLAN_AUTHOR_TOKEN, {
        "blueprint_id": "research-paper-to-mml", "router_mode": "openai_compat",
        "max_provider_calls_per_run": 1,
        "source_text": "A pinned source contains a short claim for local cancellation testing.",
    })
    cancellation_run_id = cancellable["id"]
    assert provider_stub["started"].wait(20), "The slow local provider did not receive the run request"
    def track_agent_detail_request(request) -> None:
        if request.method == "GET" and request.url.endswith(f"/api/v1/departments/runs/{cancellation_run_id}"):
            agent_detail_requests.append(request.url)

    page.on("request", track_agent_detail_request)
    # A live authenticated SSE response stays open until the run settles, so wait for
    # document navigation here and interact with the run while its stream is active.
    page.goto(f"{FRONTEND_URL}/agents?run={cancellation_run_id}", wait_until="domcontentloaded")
    cancel_button = page.get_by_role("button", name="Request run cancellation")
    cancel_button.wait_for(state="visible", timeout=15000)
    with page.expect_response(lambda r: r.url.endswith(f"/departments/runs/{cancellation_run_id}/cancel") and r.request.method == "POST") as cancel_resp:
        cancel_button.click()
        page.get_by_role("button", name="Confirm cancellation").click()
    assert cancel_resp.value.status == 202, f"Cancel returned {cancel_resp.value.status}"
    page.get_by_role("status").get_by_text("Cancellation requested by e2e.plan-author").wait_for(timeout=10000)
    page.locator("section.panel", has_text="Department DAG").locator("span.tag", has_text="aborted").wait_for(timeout=15000)
    cancelled_detail = authenticated_json("GET", f"/departments/runs/{cancellation_run_id}", PLAN_AUTHOR_TOKEN)
    assert cancelled_detail["status"] == "aborted"
    assert cancelled_detail["cancellation_requested_by"] == "e2e.plan-author"
    assert provider_stub["requests"] == 1, f"Expected one local provider request, got {provider_stub['requests']}"
    page.wait_for_timeout(2000)
    settled_poll_count = len(agent_detail_requests)
    page.wait_for_timeout(2000)
    assert len(agent_detail_requests) == settled_poll_count, "AgentOS kept polling a terminal aborted run"
    page.remove_listener("request", track_agent_detail_request)
    print("   PASS: /agents requested cancellation in flight and showed the attributed aborted run")

    # Exercise the reviewed Atlas -> Fabric plan -> AgentOS local simulation UI.
    sys.path.insert(0, str(BACKEND_DIR))
    from types import SimpleNamespace
    from app.routers.outcomes import RevisedFabricPlanInput
    from app.services.outcome_replan_planner import build_revised_fabric_plan

    requirement = "Compare this pinned source with the opening requirement."
    plan_input = build_revised_fabric_plan(
        SimpleNamespace(id="e2e-decision-run"),
        SimpleNamespace(sample_id="e2e-opening", payload={
            "additional_evidence_required": requirement
        }),
        {
            "id": "atlas:outcome-evidence:e2e", "producer": {
                "system": "signal_desk", "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": "fixture",
            }, "source_reference": "https://example.test/evidence", "source_revision": "fixture-r1",
            "locator": "section 2", "excerpt_sha256": "a" * 64, "created_at": "2026-12-05T00:00:00Z",
        },
        {
            "id": "atlas:outcome-evidence-review:e2e", "contract_version": "1.5.0",
            "reviewer_id": "e2e.evidence-reviewer", "requirement_text": requirement,
            "requirement_sha256": hashlib.sha256(requirement.encode()).hexdigest(),
            "requirement_assessment": "The source span directly addresses this recorded requirement.",
        },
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
    page.get_by_role("button", name="Connect", exact=True).click()
    page.get_by_text("Reviewer · e2e.independent-reviewer", exact=True).wait_for()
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
    return plan_run_id


def test_atlas_feedback_journey(page: Page, token_state: dict[str, str], operator_jwt: str, curator_jwt: str) -> None:
    print("-> Testing AgentOS run → Atlas curator feedback journey...")
    sys.path.insert(0, str(BACKEND_DIR / "tests"))
    from test_agent_verifier_gates import _roofline_plan_input
    run = authenticated_json("POST", "/departments/runs", PLAN_AUTHOR_TOKEN, {
        "blueprint_id": "roofline-plan-review", "input_contract": _roofline_plan_input(),
    })
    run_id = run["id"]
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        detail = authenticated_json("GET", f"/departments/runs/{run_id}", PLAN_AUTHOR_TOKEN)
        if detail["status"] == "completed":
            break
        if detail["status"] in {"failed", "aborted", "rejected"}:
            raise AssertionError(f"Atlas feedback fixture run ended as {detail['status']}")
        time.sleep(0.25)
    else:
        raise AssertionError("Atlas feedback fixture run did not complete")
    token_state["preserve_feedback_auth"] = True  # preserve curator bearer only on these dedicated routes
    try:
        token_state["token"] = PLAN_AUTHOR_TOKEN
        page.goto(f"{FRONTEND_URL}/agents?run={run_id}", wait_until="networkidle")
        page.get_by_label("Reviewer token").fill(PLAN_AUTHOR_TOKEN)
        page.get_by_role("button", name="Connect", exact=True).click()
        page.get_by_text("Reviewer · e2e.plan-author", exact=True).wait_for()
        page.get_by_label("Atlas proposal bearer token").fill(operator_jwt)
        with page.expect_response(lambda response: f"/platform/feedback/runs/{run_id}/proposals" in response.url and response.request.method == "POST") as proposal_response:
            page.get_by_role("button", name="Submit to Atlas curator queue").click()
        assert proposal_response.value.status == 201
        created = proposal_response.value.json()
        assert created["proposal"]["source"]["agentos_run_id"] == run_id
        assert created["proposal"]["claims_allowed"] is False
        assert created["proposal"]["atlas_promotion_authorized"] is False
        page.get_by_text("Proposal submitted for independent curator review", exact=False).wait_for()
        token_state["token"] = PLAN_REVIEWER_TOKEN
        page.goto(f"{FRONTEND_URL}/atlas", wait_until="networkidle")
        page.get_by_label("Reviewer token").fill(PLAN_REVIEWER_TOKEN)
        page.get_by_role("button", name="Connect", exact=True).click()
        page.get_by_text("Reviewer · e2e.independent-reviewer", exact=True).wait_for()
        workspace_reviewer = page.locator(".reviewer-status").inner_text()
        page.get_by_role("button", name="Feedback proposals").click()
        page.get_by_label("Atlas curator bearer token").fill(curator_jwt)
        page.get_by_role("button", name="Connect curator identity").click()
        page.get_by_text("Curator identity connected for this page.").wait_for()
        queue_item = page.locator("article.feedback-proposal").first
        queue_item.wait_for(timeout=15000)
        queue_item.get_by_role("button", name="Record curator decision").wait_for()
        queue_item.get_by_label(f"Rationale for {created['id']}").fill(
            "Reviewed the pinned source, held run receipt, and evidence boundaries; accept for research follow-up only."
        )
        with page.expect_response(lambda response: f"/platform/feedback/proposals/{created['id']}/reviews" in response.url and response.request.method == "POST") as review_response:
            queue_item.get_by_role("button", name="Record curator decision").click()
        assert review_response.value.status == 201
        page.get_by_role("button", name="Decisions recorded (1)").click()
        page.wait_for_url("**/atlas?view=feedback&review=recorded")
        assert page.get_by_role("button", name="Decisions recorded (1)").get_attribute("aria-pressed") == "true"
        queue_item = page.locator("article.feedback-proposal").first
        queue_item.get_by_text("Accepted for research follow-up", exact=True).wait_for(timeout=15000)
        page.go_back(wait_until="networkidle")
        page.wait_for_url("**/atlas?view=feedback")
        assert page.get_by_role("button", name="Awaiting review (0)").get_attribute("aria-pressed") == "true"
        page.go_forward(wait_until="networkidle")
        page.wait_for_url("**/atlas?view=feedback&review=recorded")
        assert page.get_by_role("button", name="Decisions recorded (1)").get_attribute("aria-pressed") == "true"
        page.locator("article.feedback-proposal").first.get_by_text("Accepted for research follow-up", exact=True).wait_for()
        assert page.locator(".reviewer-status").inner_text() == workspace_reviewer, "Curator login must not replace the workspace reviewer session"
        verified = authenticated_json("GET", "/platform/feedback/proposals?refresh=verification", curator_jwt)
        reviewed = next(item for item in verified if item["proposal"]["id"] == created["id"])
        assert reviewed["review"]["reviewed_by"] == "e2e.feedback-curator"
        assert reviewed["review"]["claims_allowed"] is False
        assert reviewed["review"]["atlas_promotion_authorized"] is False
        print("   PASS: signed curator identity reviewed a run proposal in Atlas without changing workspace auth or promotion boundaries")
    finally:
        token_state["preserve_feedback_auth"] = False
        token_state["token"] = PLAN_REVIEWER_TOKEN


def test_lab_worker_operations(page: Page, token_state: dict[str, str]) -> None:
    print("-> Testing Operations lab-worker visibility...")
    token_state["token"] = FOLLOWUP_REVIEWER_TOKEN
    page.goto(f"{FRONTEND_URL}/operations", wait_until="domcontentloaded")
    section = page.get_by_role("region", name="Lab worker operations")
    section.get_by_text("Worker · not configured", exact=True).wait_for()
    section.get_by_text("The backend leases up to", exact=False).wait_for()
    section.get_by_text("No queued lab jobs for this tenant.", exact=True).wait_for()
    recovery_link = section.get_by_role("link", name="Inspect history and retry a lab")
    assert recovery_link.get_attribute("href") == "/labs"
    section.get_by_role("button", name="Drain lab queue").click()
    section.get_by_role("status").get_by_text("Lab queue drained.", exact=False).wait_for()
    section.get_by_role("button", name="Resume lab claims").click()
    section.get_by_text("Queue · serving", exact=True).wait_for()
    token_state["token"] = PLAN_AUTHOR_TOKEN
    print("   PASS: Operations shows worker configuration and links to lab recovery")


def test_operations(page: Page, token_state: dict[str, str]) -> None:
    print("-> [7/7] Testing /operations (tenant-scoped operations)...")
    token_state["token"] = FOLLOWUP_REVIEWER_TOKEN
    def inject_recovery_queue(route):
        response = route.fetch(headers={**route.request.headers, "authorization": f"Bearer {token_state['token']}"})
        payload = response.json()
        payload["agent_jobs"]["expired_leases"] = 1
        payload["agent_jobs"]["expired_lease_recovery_queue"] = [{
            "run_id": "e2e-expired-recovery-run",
            "run_name": "Recovery rehearsal run",
            "created_by": "e2e.followup-reviewer",
            "attempts": 1,
            "expired_for_seconds": 42,
            "latest_event_type": "agent_job_claimed",
            "latest_event_sequence": 2,
            "latest_event_sha256": "a" * 64,
        }]
        payload["agent_jobs"]["expired_lease_recovery_queue_truncated"] = False
        payload["can_manage_lab_queue"] = True
        payload["lab_worker"]["queue"]["recovery_items"] = [{
            "execution_id": "e2e-lab-response-lost",
            "lab_id": "frontier-signal-atlas:lab01_verifiable_reasoning_flywheels",
            "attempts": 2,
            "failure_class": "worker_response_lost",
            "decision": "terminal_outcome_unknown",
            "reason": "Worker response was lost; the previous sandbox may have completed. A bounded at-least-once retry is scheduled.",
            "available_in_seconds": None,
            "replay_of_execution_id": None,
            "replay_available": True,
        }]
        payload["lab_worker"]["queue"]["replay_disposition_items"] = [{
            "source_execution_id": "e2e-lab-response-lost",
            "lab_id": "frontier-signal-atlas:lab01_verifiable_reasoning_flywheels",
            "source_status": "failed", "replay_execution_id": "e2e-lab-operator-replay",
            "replay_status": "completed", "decision_status": "recorded",
            "outcome": "replay_result_accepted", "rationale": "Synthetic operations review fixture.",
            "recorded_by": "e2e.followup-reviewer", "recorded_at": "2026-12-06T00:00:07+00:00",
            "source_metrics_sha256": None, "replay_metrics_sha256": "b" * 64,
            "review_href": "/labs#lab-run-e2e-lab-response-lost",
        }]
        route.fulfill(response=response, body=json.dumps(payload))

    audit_packet_payload = {"format": "signal-desk-lab-audit-payload-v1", "schema_version": 1,
                            "tenant_id": "legacy", "evidence_class": "deterministic_local_lab_simulation", "entries": []}
    audit_packet_canonical = lambda value: json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    audit_packet_digest = lambda value: hashlib.sha256(audit_packet_canonical(value)).hexdigest()
    audit_packet_manifest_core = {"format": "signal-desk-lab-audit-manifest-v1", "digest_algorithm": "sha256",
        "canonicalization": "utf8-json-sort-keys-compact-v1", "payload_sha256": audit_packet_digest(audit_packet_payload),
        "entries_sha256": audit_packet_digest([]), "included_execution_count": 0, "total_tenant_execution_count": 0,
        "included_event_count": 0, "total_tenant_event_count": 0, "included_disposition_count": 0,
        "total_tenant_disposition_count": 0, "truncated": False, "execution_limit": 500}
    audit_packet_archive = {"payload": audit_packet_payload,
        "manifest": {**audit_packet_manifest_core, "manifest_sha256": audit_packet_digest(audit_packet_manifest_core)},
        "generated_at": "2026-12-06T00:00:07+00:00"}
    audit_packet = None
    def handle_audit_packet(route):
        nonlocal audit_packet
        path = route.request.url.split("/api/v1", 1)[-1]
        if path.endswith("/archive"):
            route.fulfill(status=200, content_type="application/json", body=json.dumps(audit_packet_archive))
        elif path.endswith("/review"):
            body = json.loads(route.request.post_data or "{}")
            audit_packet["latest_review"] = {"reviewer": "e2e.independent-reviewer", "decision": body["decision"],
                "rationale": body["rationale"], "created_at": "2026-12-06T00:00:08+00:00"}
            audit_packet["review_history"].append({"id": "e2e-packet-review", **audit_packet["latest_review"]})
            route.fulfill(status=200, content_type="application/json", body=json.dumps(audit_packet))
        elif path.endswith("/link"):
            audit_packet["linked_dispositions"].append({"link_id": "e2e-audit-disposition-link",
                "source_execution_id": "e2e-lab-response-lost", "replay_execution_id": "e2e-lab-operator-replay",
                "disposition_id": "e2e-lab-disposition", "outcome": "replay_result_accepted",
                "link_sha256": "c" * 64, "disposition_sha256": "d" * 64,
                "review_decision_sha256": "e" * 64, "integrity_valid": True})
            route.fulfill(status=201, content_type="application/json", body=json.dumps(audit_packet))
        elif route.request.method == "POST":
            assert json.loads(route.request.post_data)["archive"] == audit_packet_archive
            audit_packet = {"id": "e2e-lab-audit-packet", "created_at": "2026-12-06T00:00:07+00:00",
                "uploaded_by": "e2e.packet-author", "can_review": True, "archive_sha256": "a" * 64,
                "payload_sha256": audit_packet_archive["manifest"]["payload_sha256"],
                "manifest_sha256": audit_packet_archive["manifest"]["manifest_sha256"], "report_sha256": "b" * 64,
                "report": {"valid": True, "evidence_class": "deterministic_local_lab_simulation", "errors": []},
                "evidence_class": "deterministic_local_lab_simulation", "entry_count": 0, "truncated": False,
                "latest_review": None, "review_history": [], "linked_dispositions": [],
                "limits": ["Packet review does not promote synthetic lab results into measurements or public claims."]}
            route.fulfill(status=201, content_type="application/json", body=json.dumps(audit_packet))
        else:
            route.fulfill(status=200, content_type="application/json", body=json.dumps([audit_packet] if audit_packet else []))

    page.route("**/api/v1/operations/labs/audit-packets**", handle_audit_packet)
    page.route("**/api/v1/operations/summary*", inject_recovery_queue)
    page.goto(f"{FRONTEND_URL}/operations", wait_until="domcontentloaded")
    page.get_by_role("heading", name="Operations", exact=True, level=1).wait_for()
    page.get_by_text("tenant_scoped_operational_snapshot", exact=True).wait_for()
    page.get_by_role("heading", name="AgentOS work queue").wait_for()
    jump_nav = page.get_by_role("navigation", name="Operations sections")
    expect(jump_nav.get_by_role("link", name="Local KPIs")).to_be_visible()
    jump_nav.get_by_role("link", name="Local KPIs").click()
    expect(page).to_have_url(f"{FRONTEND_URL}/operations#local-kpi-rules")
    page.get_by_role("heading", name="Tenant local KPI rules and outcomes").wait_for()
    lab_worker = page.get_by_role("region", name="Lab worker operations")
    lab_worker.get_by_text("Worker · not configured", exact=True).wait_for()
    recovery_decisions = lab_worker.get_by_role("region", name="Lab RPC recovery decisions")
    recovery_decisions.get_by_text("Worker response was lost", exact=False).wait_for()
    recovery_decisions.get_by_text("previous sandbox may have completed", exact=False).wait_for()
    replay_requests = []
    def accept_operator_replay(route):
        replay_requests.append(json.loads(route.request.post_data or "{}"))
        route.fulfill(status=202, content_type="application/json", body=json.dumps({
            "execution_id": "e2e-lab-operator-replay", "replay_of_execution_id": "e2e-lab-response-lost",
            "status": "queued", "possible_duplicate_acknowledged": True,
        }))
    page.route("**/api/v1/operations/labs/e2e-lab-response-lost/replay", accept_operator_replay)
    page.on("dialog", lambda dialog: dialog.accept())
    page.get_by_role("button", name="Acknowledge duplicate risk and replay").click()
    assert replay_requests == [{"acknowledge_possible_duplicate": True}]
    disposition_review = page.get_by_role("region", name="Lab replay disposition review")
    disposition_review.get_by_text("recorded", exact=True).wait_for()
    disposition_review.get_by_text("Synthetic operations review fixture.", exact=True).wait_for()
    assert disposition_review.get_by_role("link", name="Review frontier-signal-atlas:lab01_verifiable_reasoning_flywheels").get_attribute("href") == "/labs#lab-run-e2e-lab-response-lost"
    def return_lab_audit(route):
        payload = {
            "format": "signal-desk-lab-audit-payload-v1", "schema_version": 1,
            "tenant_id": "e2e-followup-reviewer", "evidence_class": "deterministic_local_lab_simulation", "entries": [],
        }
        canonical = lambda value: json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
        manifest_core = {
            "format": "signal-desk-lab-audit-manifest-v1", "digest_algorithm": "sha256",
            "canonicalization": "utf8-json-sort-keys-compact-v1",
            "payload_sha256": hashlib.sha256(canonical(payload)).hexdigest(),
            "entries_sha256": hashlib.sha256(canonical(payload["entries"])).hexdigest(),
            "included_execution_count": 0, "total_tenant_execution_count": 0,
            "included_event_count": 0, "total_tenant_event_count": 0,
            "included_disposition_count": 0, "total_tenant_disposition_count": 0,
            "truncated": False, "execution_limit": 500,
        }
        manifest = {**manifest_core, "manifest_sha256": hashlib.sha256(canonical(manifest_core)).hexdigest()}
        export = {"payload": payload, "manifest": manifest, "generated_at": "2026-12-06T00:00:00+00:00"}
        route.fulfill(
            status=200,
            headers={"Content-Type": "application/json", "Content-Disposition": f'attachment; filename="lab-audit-{manifest["payload_sha256"][:16]}.json"'},
            body=json.dumps(export),
        )
    page.route("**/api/v1/operations/labs/audit-export", return_lab_audit)
    with page.expect_download() as audit_download:
        lab_worker.get_by_role("button", name="Download tenant lab audit").click()
    downloaded = audit_download.value
    assert downloaded.suggested_filename.startswith("lab-audit-")
    downloaded_export = json.loads(Path(downloaded.path()).read_text(encoding="utf-8"))
    assert downloaded_export["manifest"]["payload_sha256"] == hashlib.sha256(json.dumps(
        downloaded_export["payload"], sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")).hexdigest()
    packet_section = page.get_by_role("region", name="Lab audit review packets")
    packet_section.get_by_label("Upload audit archive for review").set_input_files({
        "name": "lab-audit-fixture.json", "mimeType": "application/json",
        "buffer": json.dumps(audit_packet_archive).encode("utf-8"),
    })
    packet_section.get_by_text("e2e-lab-audi", exact=False).wait_for()
    packet_section.get_by_label("Independent review rationale").fill("Pinned archive digest and tenant scope checked for review.")
    packet_section.get_by_role("button", name="Accept for internal review").click()
    packet_section.get_by_text("Latest decision: accept_for_internal_review by e2e.independent-reviewer", exact=True).wait_for()
    packet_section.get_by_label("Recorded tenant replay disposition").select_option("e2e-lab-response-lost")
    packet_section.get_by_role("button", name="Link reviewed packet to disposition").click()
    packet_section.get_by_text("Linked resolution e2e-lab-response-lost → e2e-lab-operator-replay", exact=False).wait_for()
    with page.expect_download() as retained_packet_download:
        packet_section.get_by_role("button", name="Download retained archive").click()
    assert json.loads(Path(retained_packet_download.value.path()).read_text(encoding="utf-8")) == audit_packet_archive
    print("   PASS: Operations retained a verified audit packet, recorded an independent review, and linked it to a lab disposition")
    lab_recovery_link = lab_worker.get_by_role("link", name="Inspect history and retry a lab")
    assert lab_recovery_link.get_attribute("href") == "/labs"
    recovery = page.get_by_role("region", name="Expired AgentOS lease recovery queue")
    recovery.get_by_text("agent_job_claimed · sequence 2", exact=False).wait_for()
    recovery_link = recovery.get_by_role("link", name="Recovery rehearsal run")
    recovery_link.wait_for()
    assert recovery_link.get_attribute("href") == "/agents?run=e2e-expired-recovery-run"
    page.unroute("**/api/v1/operations/summary*", inject_recovery_queue)
    page.unroute("**/api/v1/operations/labs/e2e-lab-response-lost/replay", accept_operator_replay)
    page.unroute("**/api/v1/operations/labs/audit-export", return_lab_audit)
    page.unroute("**/api/v1/operations/labs/audit-packets**", handle_audit_packet)
    # Exercise the real KPI-to-packet API and Operations control after the earlier
    # packet-review mock has been removed. The UI principal differs from both review actors.
    retained_packet = authenticated_json("POST", "/operations/labs/audit-packets", PLAN_AUTHOR_TOKEN, {
        "archive": audit_packet_archive,
    })
    retained_packet_id = retained_packet["id"]
    accepted_packet = authenticated_json("POST", f"/operations/labs/audit-packets/{retained_packet_id}/review",
        PLAN_REVIEWER_TOKEN, {
            "decision": "accept_for_internal_review",
            "rationale": "The digest-verified synthetic archive is suitable for internal provenance inspection.",
        })
    assert accepted_packet["latest_review"]["decision"] == "accept_for_internal_review"
    kpi_state_before_link = authenticated_json("GET", "/operations/local-kpis", FOLLOWUP_REVIEWER_TOKEN)
    linkable_outcome = next(item for item in kpi_state_before_link["outcomes"]
                            if item["review_status"] == "accept_for_internal_followup")
    page.reload(wait_until="networkidle")
    linkable_outcome_card = page.locator(f'[id="outcome-{linkable_outcome["id"]}"]')
    linkable_outcome_card.get_by_label("Attach accepted lab provenance").select_option(retained_packet_id)
    with page.expect_response(lambda response: "/lab-provenance-links" in response.url and response.request.method == "POST") as provenance_link_response:
        linkable_outcome_card.get_by_role("button", name="Link provenance").click()
    assert provenance_link_response.value.status == 201, f"KPI lab provenance link returned {provenance_link_response.value.status}: {provenance_link_response.value.text()}"
    kpi_state_after_link = authenticated_json("GET", "/operations/local-kpis", FOLLOWUP_REVIEWER_TOKEN)
    linked_outcome = next(item for item in kpi_state_after_link["outcomes"] if item["id"] == linkable_outcome["id"])
    linked_provenance = linked_outcome["lab_provenance_links"][0]
    assert linked_provenance["integrity_valid"] is True
    assert all(linked_provenance.get(key) for key in ("packet_sha256", "packet_review_sha256", "outcome_review_sha256", "link_sha256")), linked_provenance
    linkable_outcome_card.get_by_text("Lab provenance ·", exact=False).wait_for()
    provenance_packet_link = linkable_outcome_card.get_by_role("link", name="inspect accepted lab packet")
    assert provenance_packet_link.get_attribute("href") == f"#lab-audit-packet-{retained_packet_id}"
    linkable_outcome_card.get_by_text("lab evidence deterministic_local_lab_simulation", exact=False).wait_for()
    linkable_outcome_card.get_by_text("KPI evidence local_measured_unattested", exact=False).wait_for()
    assert linked_provenance["packet_id"] == retained_packet_id
    print("   PASS: Operations linked separately reviewed lab and KPI evidence through the digest-verified provenance path")
    page.get_by_text("Tenant concurrency cap · disabled").wait_for()
    page.get_by_role("heading", name="Publication flow").wait_for()
    page.get_by_role("heading", name="Shared review ledger activity").wait_for()
    page.get_by_text("These counts show only proposals created by your mapped principal", exact=False).wait_for()
    page.get_by_role("heading", name="Evidence freshness and links").wait_for()
    page.get_by_role("heading", name="Tenant local KPI rules and outcomes").wait_for()
    page.get_by_text("Local planner latency E2E", exact=True).wait_for()
    page.get_by_text("Interpretation policy 1.0.0", exact=False).wait_for()
    page.get_by_text("breach ·", exact=False).wait_for()
    page.get_by_text("Evaluated with interpretation policy v1.0.0", exact=False).wait_for()
    source_run_link = page.get_by_role("link", name="Inspect source AgentOS run").first
    source_run_link.wait_for()
    assert source_run_link.get_attribute("href",).startswith("/agents?run=")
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
    page.goto(f"{FRONTEND_URL}/operations", wait_until="domcontentloaded")
    page.get_by_role("button", name="Authorize and run repeat measurement").wait_for()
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
    proposal_nav = resolution_lineage.get_by_role("link", name="Inspect reviewed follow-up proposal")
    proposal_anchor = proposal_nav.get_attribute("href")
    assert proposal_anchor and proposal_anchor.startswith("#proposal-")
    proposal_nav.click()
    proposal_card = page.locator(f'[id="{proposal_anchor[1:]}"]')
    proposal_card.get_by_role("link", name="Open AgentOS work plan").wait_for()
    source_outcome_link = proposal_card.get_by_role("link", name="Inspect originating outcome")
    source_outcome_href = source_outcome_link.get_attribute("href")
    assert source_outcome_href and page.locator(f'[id="{source_outcome_href[1:]}"]').count() == 1
    resolution_lineage.get_by_text("Repeat measurement · agentos:local-kpi-followup-measurement:", exact=False).wait_for()
    resolution_lineage.get_by_text("Repeat measurement origin · AgentOS follow-up measurement", exact=False).wait_for()
    repeat_run_link = resolution_lineage.get_by_role("link", name="Inspect repeat measurement AgentOS run")
    repeat_run_link.wait_for()
    assert repeat_run_link.get_attribute("href").startswith("/agents?run=")
    repeat_benchmark_link = resolution_lineage.get_by_role("link", name="Inspect pinned local benchmark")
    repeat_benchmark_href = repeat_benchmark_link.get_attribute("href")
    assert repeat_benchmark_href and page.locator(f'[id="{repeat_benchmark_href[1:]}"]').count() == 1
    repeat_benchmark_card = page.locator(f'[id="{repeat_benchmark_href[1:]}"]')
    repeat_plan_link = repeat_benchmark_card.get_by_role("link", name="Inspect reviewed Fabric plan and gates")
    repeat_plan_href = repeat_plan_link.get_attribute("href")
    assert repeat_plan_href and page.locator(f'[id="{repeat_plan_href[1:]}"]').count() == 1
    resolution_lineage.get_by_text("Repeat benchmark ·", exact=False).wait_for()
    resolution_lineage.get_by_text("public claims disabled", exact=False).wait_for()
    resolution_lineage.get_by_text("Continuation proposal · agentos:local-kpi-followup:", exact=False).wait_for()
    print("   PASS: Operations authorized a bounded repeat measurement and independently reviewed its KPI outcome")

    # Build the reopened state in this same isolated SQLite database via the real API,
    # then drive the actual persisted proposal through the Operations browser.
    initial_kpis = authenticated_json("GET", "/operations/local-kpis", FOLLOWUP_REVIEWER_TOKEN)
    initial_benchmark_id = next(row["id"] for row in initial_kpis["benchmarks"] if row["measurement_kind"] == "initial_measurement")
    fixture = seed_reopened_replan_scenario(initial_benchmark_id)
    page.reload(wait_until="networkidle")
    reopened_card = page.locator("article.card").filter(has_text="Reopened KPI outcome · prior resolution")
    reopened_card.wait_for()
    prior_outcome_link = reopened_card.get_by_role("link", name="Inspect prior resolved outcome")
    later_outcome_link = reopened_card.get_by_role("link", name="Inspect later breach outcome")
    prior_outcome_href = prior_outcome_link.get_attribute("href")
    later_outcome_href = later_outcome_link.get_attribute("href")
    assert prior_outcome_href and page.locator(f'[id="{prior_outcome_href[1:]}"]').count() == 1
    assert later_outcome_href and page.locator(f'[id="{later_outcome_href[1:]}"]').count() == 1

    def connect_reviewer(token: str, principal: str) -> None:
        token_state["token"] = token
        sign_out = page.get_by_role("button", name="Sign out")
        if sign_out.count():
            sign_out.click()
        page.get_by_label("Reviewer token").fill(token)
        page.get_by_role("button", name="Connect", exact=True).click()
        page.get_by_text(f"Reviewer · {principal}", exact=True).wait_for()

    connect_reviewer(REPLAN_PROPOSAL_REVIEWER_TOKEN, "e2e.replan-proposal-reviewer")
    reopened_card.get_by_role("button", name="Record independent proposal review").click()
    reopened_card.get_by_text("Reviewed by e2e.replan-proposal-reviewer", exact=False).wait_for()
    connect_reviewer(PLAN_REVIEWER_TOKEN, "e2e.independent-reviewer")
    reopened_card.get_by_role("button", name="Record independent replan decision").click()
    reopened_card.get_by_text("AgentOS replan · accept replan", exact=False).wait_for()
    reopened_card.get_by_text("authenticated actor e2e.independent-reviewer", exact=False).wait_for()
    connect_reviewer(REPLAN_FABRIC_AUTHOR_TOKEN, "e2e.replan-fabric-author")
    reopened_card.get_by_role("button", name="Generate pinned simulated Fabric plan").click()
    reopened_card.get_by_text("Fabric PlanBundle ·", exact=False).wait_for()
    connect_reviewer(REPLAN_MEANING_REVIEWER_TOKEN, "e2e.replan-meaning-reviewer")
    reopened_card.get_by_role("button", name="Record independent Fabric plan review").click()
    reopened_card.get_by_text("Plan Meaning Review · accept plan meaning", exact=False).wait_for()
    reopened_card.get_by_text("authenticated actor e2e.replan-meaning-reviewer", exact=False).wait_for()
    connect_reviewer(REPLAN_SIMULATION_REVIEWER_TOKEN, "e2e.replan-simulation-reviewer")
    candidate_select = reopened_card.get_by_label("Candidate for one local simulation")
    candidate_select.select_option(candidate_select.locator("option").nth(1).get_attribute("value"))
    with page.expect_response(lambda response: "/replan-fabric-simulations" in response.url and response.request.method == "POST") as simulation_response:
        reopened_card.get_by_role("button", name="Authorize and run local simulation").click()
    assert simulation_response.value.status == 201, f"Replan simulation returned {simulation_response.value.status}: {simulation_response.value.text()}"
    simulation_state = authenticated_json("GET", "/operations/local-kpis", REPLAN_SIMULATION_REVIEWER_TOKEN)
    persisted_proposal = next(row for row in simulation_state["follow_up_proposals"] if row["id"] == fixture["proposal_id"])
    assert persisted_proposal["replan_experiment"], f"Simulation response was not reflected in the persisted proposal: {simulation_response.value.text()}"
    assert persisted_proposal["replan_experiment"]["status"] == "passed", persisted_proposal["replan_experiment"]
    page.reload(wait_until="networkidle")
    reopened_card = page.locator("article.card").filter(has_text="Reopened KPI outcome · prior resolution")
    reopened_card.get_by_text("Local Fabric simulation · passed", exact=False).wait_for()
    reopened_card.get_by_text("authenticated actor e2e.replan-simulation-reviewer", exact=False).wait_for()
    connect_reviewer(REPLAN_MEASUREMENT_REVIEWER_TOKEN, "e2e.replan-measurement-reviewer")
    with page.expect_response(lambda response: "/replan-fabric-measurements" in response.url and response.request.method == "POST") as measurement_response:
        reopened_card.get_by_role("button", name="Authorize and measure local planner").click()
    assert measurement_response.value.status == 201, f"Replan measurement returned {measurement_response.value.status}: {measurement_response.value.text()}"
    reopened_card.get_by_text("Local planner measurement · median 0.001 ms", exact=False).wait_for()
    reopened_card.get_by_text("authenticated actor e2e.replan-measurement-reviewer", exact=False).wait_for()
    measured_state = authenticated_json("GET", "/operations/local-kpis", REPLAN_MEASUREMENT_REVIEWER_TOKEN)
    replan_benchmark = next(row for row in measured_state["benchmarks"] if row["measurement_kind"] == "replan_measurement")
    rule_card = page.locator("article.card").filter(has_text="Reopened replan browser fixture").first
    rule_card.get_by_label("Verified local benchmark").select_option(replan_benchmark["id"])
    with page.expect_response(lambda response: "/rules/" in response.url and response.url.endswith("/evaluate") and response.request.method == "POST") as evaluation_response:
        rule_card.get_by_role("button", name="Evaluate local KPI").click()
    assert evaluation_response.value.status == 201, f"Replan KPI evaluation returned {evaluation_response.value.status}: {evaluation_response.value.text()}"
    page.reload(wait_until="networkidle")
    evaluated_state = authenticated_json("GET", "/operations/local-kpis", REPLAN_MEASUREMENT_REVIEWER_TOKEN)
    replan_outcome = next(row for row in evaluated_state["outcomes"] if row["benchmark_ref"] == replan_benchmark["id"])
    browser_state = page.evaluate("async () => (await fetch('/api/v1/operations/local-kpis')).json()")
    browser_outcome_ids = [row["id"] for row in browser_state.get("outcomes", [])]
    assert replan_outcome["id"] in browser_outcome_ids, f"Browser API response did not return {replan_outcome['id']}"
    outcome_card = page.locator(f'[id="outcome-{replan_outcome["id"]}"]')
    assert outcome_card.count() > 0, f"Operations did not render outcome for benchmark {replan_benchmark['id']}"
    connect_reviewer(REPLAN_OUTCOME_REVIEWER_TOKEN, "e2e.replan-outcome-reviewer")
    outcome_card.get_by_label("Outcome review").select_option("accept_as_resolved")
    outcome_card.get_by_role("button", name="Record independent outcome review").click()
    outcome_card.get_by_text("Verified follow-up resolution · resolved", exact=False).wait_for()
    print("   PASS: Operations browser drove the persisted same-rule reopening through Fabric replan, local KPI resolution, and an independent resolution review")


def test_restored_run_tenant_isolation(page: Page, token_state: dict[str, str]) -> None:
    """Exercise the expected tenant-scoped 404 before recording browser errors."""
    page.goto(f"{FRONTEND_URL}/agents?run={RESTORED_RUN_ID}", wait_until="networkidle")
    page.get_by_role("region", name="Durable AgentOS job history").get_by_text(
        "Job status · completed", exact=True,
    ).wait_for(timeout=15000)
    token_state["token"] = OTHER_TENANT_REVIEWER_TOKEN
    page.goto(f"{FRONTEND_URL}/agents?run={RESTORED_RUN_ID}", wait_until="networkidle")
    page.get_by_text("Unknown run", exact=False).wait_for(timeout=15000)
    assert page.get_by_role("region", name="Durable AgentOS job history").count() == 0
    token_state["token"] = PLAN_AUTHOR_TOKEN
    page.goto(FRONTEND_URL, wait_until="networkidle")
    page.get_by_role("heading", name="Can we route routine extraction to a cheaper model?").wait_for()
    print("PASS: the restored run is visible to its tenant and hidden from a different tenant")


def test_responsive_navigation(
    page: Page,
    token_state: dict[str, str | bool],
    http_errors: list[str],
    console_errors: list[str],
) -> None:
    """Check route orientation, responsive layout, and basic accessible controls."""
    token_state["token"] = REPLAN_OUTCOME_REVIEWER_TOKEN
    token_state["inject_auth"] = True
    overview_attempts = 0
    overview_operations_attempts = 0

    def fail_first_overview_request(route):
        nonlocal overview_attempts
        overview_attempts += 1
        if overview_attempts == 1:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"detail": "Temporary overview outage"}),
            )
        else:
            route.continue_()

    def fail_first_overview_operations_request(route):
        nonlocal overview_operations_attempts
        overview_operations_attempts += 1
        if overview_operations_attempts == 1:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"detail": "Temporary overview operations outage"}),
            )
        else:
            response = route.fetch(headers={
                **route.request.headers,
                "authorization": f"Bearer {token_state['token']}",
            })
            route.fulfill(response=response)

    page.route("**/api/v1/atlas/overview", fail_first_overview_request)
    page.route("**/api/v1/operations/summary**", fail_first_overview_operations_request)
    with page.expect_response(lambda response: response.url.endswith("/api/v1/atlas/overview")) as failed_overview:
        with page.expect_response(lambda response: "/api/v1/operations/summary" in response.url) as failed_overview_operations:
            page.goto(f"{FRONTEND_URL}/overview", wait_until="domcontentloaded")
    assert failed_overview.value.status == 503
    page.get_by_role("heading", name="Workspace overview").wait_for()
    page.get_by_text("Overview metrics unavailable: Temporary overview outage", exact=True).wait_for()
    with page.expect_response(lambda response: response.url.endswith("/api/v1/atlas/overview")) as retried_overview:
        page.get_by_role("button", name="Retry overview metrics").click()
    assert retried_overview.value.status == 200
    page.wait_for_function("""() => {
      const value = document.querySelector('.kpis .card .big');
      return value && value.textContent.trim() !== '—';
    }""")
    page.unroute("**/api/v1/atlas/overview", fail_first_overview_request)
    expected_http_503 = f"503 {failed_overview.value.url}"
    assert expected_http_503 in http_errors, f"Expected the simulated overview outage to be recorded: {http_errors}"
    http_errors.remove(expected_http_503)
    expected_console_503 = "[error] Failed to load resource: the server responded with a status of 503 (Service Unavailable)"
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)

    page.get_by_text("Tenant operations unavailable: Temporary overview operations outage", exact=True).wait_for()
    with page.expect_response(lambda response: "/api/v1/operations/summary" in response.url) as retried_overview_operations:
        page.get_by_role("button", name="Retry tenant operations").click()
    assert retried_overview_operations.value.status == 200
    page.get_by_role("heading", name="Tenant operations").wait_for()
    operations_status = page.get_by_test_id("overview-operations-status")
    expect(operations_status).to_be_visible()
    expect(operations_status).to_contain_text("tenant snapshot")
    assert page.locator(".attention-state").count() == 3
    page.unroute("**/api/v1/operations/summary**", fail_first_overview_operations_request)
    expected_http_503 = f"503 {failed_overview_operations.value.url}"
    assert expected_http_503 in http_errors, f"Expected the simulated overview operations outage to be recorded: {http_errors}"
    http_errors.remove(expected_http_503)
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)

    operations_attempts = 0
    def fail_first_operations_request(route):
        nonlocal operations_attempts
        operations_attempts += 1
        if operations_attempts == 1:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"detail": "Temporary operations outage"}),
            )
        else:
            route.continue_()

    page.route("**/api/v1/operations/summary**", fail_first_operations_request)
    with page.expect_response(lambda response: "/api/v1/operations/summary" in response.url) as failed_operations:
        page.get_by_role("link", name="Open Operations").click()
    assert failed_operations.value.status == 503
    page.get_by_role("heading", name="Operations", exact=True, level=1).wait_for()
    page.get_by_text("Operations access unavailable: Temporary operations outage", exact=True).wait_for()
    page.unroute("**/api/v1/operations/summary**", fail_first_operations_request)
    with page.expect_response(lambda response: "/api/v1/operations/summary" in response.url) as retried_operations:
        page.get_by_role("button", name="Retry operations data").click()
    assert retried_operations.value.status == 200
    page.get_by_text("AgentOS work queue", exact=True).wait_for()
    expected_http_503 = f"503 {failed_operations.value.url}"
    assert expected_http_503 in http_errors, f"Expected the simulated Operations outage to be recorded: {http_errors}"
    http_errors.remove(expected_http_503)
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)

    blueprint_attempts = 0
    def fail_first_blueprint_request(route):
        nonlocal blueprint_attempts
        blueprint_attempts += 1
        if blueprint_attempts == 1:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"detail": "Temporary blueprint outage"}),
            )
        else:
            route.continue_()

    page.route("**/api/v1/departments/blueprints", fail_first_blueprint_request)
    with page.expect_response(lambda response: response.url.endswith("/api/v1/departments/blueprints")) as failed_blueprints:
        page.goto(f"{FRONTEND_URL}/agents", wait_until="domcontentloaded")
    assert failed_blueprints.value.status == 503
    page.get_by_role("heading", name="Virtual departments").wait_for()
    page.get_by_text("Blueprint catalog unavailable: Temporary blueprint outage", exact=True).wait_for()
    page.unroute("**/api/v1/departments/blueprints", fail_first_blueprint_request)
    with page.expect_response(lambda response: response.url.endswith("/api/v1/departments/blueprints")) as retried_blueprints:
        page.get_by_role("button", name="Retry blueprint catalog").click()
    assert retried_blueprints.value.status == 200
    blueprint_options = page.get_by_label("Blueprint").locator("option")
    blueprint_options.first.wait_for(state="attached")
    assert blueprint_options.count() > 0
    expected_http_503 = f"503 {failed_blueprints.value.url}"
    assert expected_http_503 in http_errors, f"Expected the simulated AgentOS outage to be recorded: {http_errors}"
    http_errors.remove(expected_http_503)
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)

    theme_attempts = 0
    def fail_first_theme_list_request(route):
        nonlocal theme_attempts
        theme_attempts += 1
        if theme_attempts == 1:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"detail": "Temporary themes outage"}),
            )
        else:
            route.continue_()

    page.route("**/api/v1/atlas/themes?repo_id=**", fail_first_theme_list_request)
    with page.expect_response(lambda response: "/api/v1/atlas/themes?repo_id=" in response.url) as failed_theme_list:
        page.goto(f"{FRONTEND_URL}/atlas", wait_until="domcontentloaded")
    assert failed_theme_list.value.status == 503
    page.get_by_role("heading", name="Evidence radar").wait_for()
    page.get_by_text("Theme list unavailable: Temporary themes outage", exact=True).wait_for()
    page.unroute("**/api/v1/atlas/themes?repo_id=**", fail_first_theme_list_request)
    with page.expect_response(lambda response: "/api/v1/atlas/themes?repo_id=" in response.url) as retried_theme_list:
        page.get_by_role("button", name="Retry theme list").click()
    assert retried_theme_list.value.status == 200
    page.locator(".grid .card.click").first.wait_for()
    expected_http_503 = f"503 {failed_theme_list.value.url}"
    assert expected_http_503 in http_errors, f"Expected the simulated Atlas outage to be recorded: {http_errors}"
    http_errors.remove(expected_http_503)
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)

    labs_attempts = 0
    def fail_first_lab_catalog_request(route):
        nonlocal labs_attempts
        labs_attempts += 1
        if labs_attempts == 1:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"detail": "Temporary lab catalog outage"}),
            )
        else:
            route.continue_()

    page.route("**/api/v1/labs", fail_first_lab_catalog_request)
    with page.expect_response(lambda response: response.url.endswith("/api/v1/labs")) as failed_lab_catalog:
        page.goto(f"{FRONTEND_URL}/labs", wait_until="domcontentloaded")
    assert failed_lab_catalog.value.status == 503
    page.get_by_role("heading", name="Phase-transition sandbox").wait_for()
    page.get_by_text("Lab catalog unavailable: Temporary lab catalog outage", exact=True).wait_for()
    page.unroute("**/api/v1/labs", fail_first_lab_catalog_request)
    with page.expect_response(lambda response: response.url.endswith("/api/v1/labs")) as retried_lab_catalog:
        page.get_by_role("button", name="Retry lab catalog").click()
    assert retried_lab_catalog.value.status == 200
    page.get_by_role("button", name="Run lab").first.wait_for()
    expected_http_503 = f"503 {failed_lab_catalog.value.url}"
    assert expected_http_503 in http_errors, f"Expected the simulated Labs outage to be recorded: {http_errors}"
    http_errors.remove(expected_http_503)
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)

    roofline_attempts = 0
    def fail_first_roofline_request(route):
        nonlocal roofline_attempts
        roofline_attempts += 1
        if roofline_attempts == 1:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"detail": "Temporary Fabric outage"}),
            )
        else:
            route.continue_()

    page.route("**/api/v1/fabric/roofline/simulate", fail_first_roofline_request)
    with page.expect_response(
        lambda response: response.request.method == "POST"
        and response.url.endswith("/api/v1/fabric/roofline/simulate")
    ) as failed_roofline:
        page.goto(f"{FRONTEND_URL}/fabric", wait_until="domcontentloaded")
    assert failed_roofline.value.status == 503
    page.get_by_role("heading", name="Inference & rollout fabric").wait_for()
    page.get_by_text("Decode roofline unavailable: Temporary Fabric outage", exact=True).wait_for()
    page.unroute("**/api/v1/fabric/roofline/simulate", fail_first_roofline_request)
    with page.expect_response(
        lambda response: response.request.method == "POST"
        and response.url.endswith("/api/v1/fabric/roofline/simulate")
    ) as retried_roofline:
        page.get_by_role("button", name="Retry decode roofline").click()
    assert retried_roofline.value.status == 200
    page.locator("svg[aria-label^='Decode roofline']").wait_for()
    expected_http_503 = f"503 {failed_roofline.value.url}"
    assert expected_http_503 in http_errors, f"Expected the simulated Fabric outage to be recorded: {http_errors}"
    http_errors.remove(expected_http_503)
    if expected_console_503 in console_errors:
        console_errors.remove(expected_console_503)

    page.goto(f"{FRONTEND_URL}/overview", wait_until="networkidle")
    page.get_by_role("heading", name="Move evidence toward action").wait_for()
    page.get_by_role("heading", name="Tenant operations").wait_for()
    for name, href in (("Open AtlasOS", "/atlas"), ("Open FabricOS", "/fabric"),
                       ("Open AgentOS", "/agents"), ("Open Operations", "/operations")):
        assert page.get_by_role("link", name=name).get_attribute("href") == href
    for name, href in (("Review AgentOS recovery", "/operations#expired-leases"),
                       ("Review lab recovery", "/operations#lab-worker-recovery"),
                       ("Review publication activity", "/operations#publication-flow")):
        assert page.get_by_role("link", name=name).get_attribute("href") == href
    for name, href in (("Open evidence review", "/evidence"), ("Open phase labs", "/labs")):
        assert page.get_by_role("link", name=name).get_attribute("href") == href
    telemetry = authenticated_json("GET", "/departments/telemetry", str(token_state["token"]))
    if telemetry["flywheel_alerts"]:
        alert = telemetry["flywheel_alerts"][0]
        run_link = page.get_by_role("link", name=f"Inspect {alert['blueprint_id']} run")
        expect(run_link).to_have_attribute("href", f"/agents?run={urllib.parse.quote(alert['run_id'])}")
    if telemetry["watchlist_audits"]:
        audit = telemetry["watchlist_audits"][0]
        expect(page.get_by_role("link", name="Inspect source AgentOS run")).to_have_attribute(
            "href", f"/agents?run={urllib.parse.quote(audit['run_id'])}"
        )
        for signal_id in audit["watchlist_signal_ids"][:3]:
            expect(page.get_by_role("link", name=signal_id, exact=True)).to_have_attribute(
                "href", f"/atlas?signal={urllib.parse.quote(signal_id)}"
            )

    triage_snapshot = {
        "agent_jobs": {"expired_leases": 0, "failed": 0},
        "lab_worker": {"status": "healthy", "queue": {"recovery_items": []}},
        "publication": {
            "proposals_without_delivery_report": 0,
            "publisher_failures": 0,
            "ci_pending": 0,
            "ci_failures": 0,
            "event_integrity_failures": 0,
            "shared_review_ledger_proposals_without_tenant_delivery_report": 0,
            "shared_review_ledger_publisher_failures": 0,
            "shared_review_ledger_ci_pending": 0,
            "shared_review_ledger_ci_failures": 0,
            "shared_review_ledger_event_integrity_failures": 0,
        },
    }

    def serve_overview_triage(route):
        route.fulfill(status=200, content_type="application/json", body=json.dumps(triage_snapshot))

    page.route("**/api/v1/operations/summary*", serve_overview_triage)
    page.goto(f"{FRONTEND_URL}/overview", wait_until="networkidle")
    expect(page.get_by_test_id("overview-operations-status")).to_have_text(
        "No recovery items or failed publication checks in this tenant snapshot."
    )
    assert page.locator(".attention-state").all_text_contents() == ["Clear", "Healthy", "Clear"]

    triage_snapshot["publication"]["ci_pending"] = 1
    page.reload(wait_until="networkidle")
    expect(page.get_by_test_id("overview-operations-status")).to_have_text(
        "No recovery or failed publication checks. 1 CI check is still in progress."
    )
    assert page.locator(".attention-state").all_text_contents() == ["Clear", "Healthy", "In progress"]

    triage_snapshot["agent_jobs"]["expired_leases"] = 1
    triage_snapshot["lab_worker"]["status"] = "unavailable"
    triage_snapshot["lab_worker"]["queue"]["recovery_items"] = [{"execution_id": "e2e-recovery"}]
    triage_snapshot["publication"]["ci_failures"] = 1
    page.reload(wait_until="networkidle")
    expect(page.get_by_test_id("overview-operations-status")).to_have_text(
        "3 of 3 areas need review in this tenant snapshot."
    )
    assert page.locator(".attention-state").all_text_contents() == ["Needs review"] * 3
    page.unroute("**/api/v1/operations/summary*", serve_overview_triage)
    page.goto(f"{FRONTEND_URL}/overview", wait_until="networkidle")

    page.keyboard.press("Tab")
    skip_link = page.get_by_role("link", name="Skip to workspace content")
    assert skip_link.evaluate("el => el === document.activeElement"), "Keyboard skip link is not first"
    page.keyboard.press("Enter")
    assert page.locator("#workspace-content").evaluate("el => el === document.activeElement"), "Skip link did not focus workspace"
    first_journey_link = page.locator(".journey-map .journey-step").first
    for _ in range(4):
        page.keyboard.press("Tab")
        if first_journey_link.evaluate("el => el === document.activeElement"):
            break
    assert first_journey_link.evaluate("el => el === document.activeElement"), "Keyboard focus did not continue to the first journey action"
    focus_outline = first_journey_link.evaluate("el => getComputedStyle(el).outlineStyle")
    assert focus_outline != "none", "The focused journey action has no visible keyboard indicator"
    routes = ("/", "/overview", "/atlas", "/evidence", "/blind", "/fabric", "/agents", "/labs", "/operations")
    page_titles = {
        "/": "Decision desk", "/overview": "Overview", "/atlas": "AtlasOS",
        "/evidence": "Hardware evidence", "/blind": "Blinded review",
        "/fabric": "FabricOS", "/agents": "AgentOS", "/labs": "Phase labs",
        "/operations": "Operations",
    }
    for width in (360, 768, 1440):
        page.set_viewport_size({"width": width, "height": 900})
        for route in routes:
            page.goto(f"{FRONTEND_URL}{route}", wait_until="networkidle")
            page.locator("article h1").wait_for()
            assert page.title() == f"{page_titles[route]} · Signal-Desk Studio", f"Page title missing route context at {route}"
            active = page.locator("nav a[aria-current='page']")
            expected_active = route if route != "/" else "/"
            assert active.get_attribute("href") == expected_active, f"Navigation context missing at {route} / {width}px"
            page.get_by_role("link", name="Blinded review", exact=True).wait_for(state="visible")
            if width == 1440:
                accessibility_issues = page.evaluate("""() => {
                  const visible = el => {
                    const style = getComputedStyle(el);
                    const rect = el.getBoundingClientRect();
                    return style.visibility !== 'hidden' && style.display !== 'none' &&
                      rect.width > 0 && rect.height > 0 && el.getAttribute('aria-hidden') !== 'true';
                  };
                  const nameOf = el => {
                    const labelledBy = el.getAttribute('aria-labelledby');
                    const referenced = labelledBy && labelledBy.split(/\\s+/)
                      .map(id => document.getElementById(id)?.textContent || '').join(' ');
                    const labelText = el.labels ? [...el.labels].map(label => label.textContent || '').join(' ') : '';
                    return (el.getAttribute('aria-label') || referenced || labelText ||
                      el.getAttribute('alt') || el.getAttribute('title') || el.innerText ||
                      el.value || el.textContent || '').trim();
                  };
                  return [...document.querySelectorAll('a, button, input:not([type=hidden]), select, textarea, [role=button]')]
                    .filter(visible).filter(el => !nameOf(el))
                    .map(el => `${el.tagName.toLowerCase()}${el.id ? `#${el.id}` : ''}${el.className ? `.${String(el.className).split(' ').join('.')}` : ''}`);
                }""")
                assert not accessibility_issues, f"Unnamed interactive controls at {route}: {accessibility_issues}"
            document_width = page.evaluate("document.documentElement.scrollWidth")
            if document_width > width:
                offenders = page.evaluate("""() => [...document.body.querySelectorAll('*')]
                    .filter(el => el.scrollWidth > el.clientWidth + 2)
                    .map(el => ({tag: el.tagName, className: String(el.className),
                      text: (el.innerText || '').slice(0, 100), client: el.clientWidth,
                      scroll: el.scrollWidth, rect: Math.round(el.getBoundingClientRect().width)}))
                    .sort((a, b) => b.scroll - a.scroll).slice(0, 8)""")
                outside = page.evaluate("""() => [...document.body.querySelectorAll('*')]
                    .map(el => ({tag: el.tagName, className: String(el.className),
                      right: Math.round(el.getBoundingClientRect().right),
                      text: (el.innerText || '').slice(0, 70)}))
                    .filter(el => el.right > innerWidth).slice(0, 8)""")
                assert False, f"{route} overflows horizontally at {width}px: {document_width}px; offenders={offenders}; outside={outside}"
    print("PASS: all nine routes fit without page overflow at 360, 768, and 1440px")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="signal_desk_e2e_") as tmpdir:
        db_path = Path(tmpdir) / "signal_desk_e2e.db"
        backend_log = Path(tmpdir) / "uvicorn.log"
        frontend_log = Path(tmpdir) / "next.log"

        provider_stub = {"started": threading.Event(), "requests": 0}

        class SlowProviderHandler(BaseHTTPRequestHandler):
            def do_POST(self):  # noqa: N802
                provider_stub["requests"] += 1
                provider_stub["started"].set()
                time.sleep(20)
                body = json.dumps({"choices": [{"message": {"content": "ABSENT"}}]}).encode()
                try:
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def log_message(self, fmt, *args):
                return

        provider_server = ThreadingHTTPServer(("127.0.0.1", 0), SlowProviderHandler)
        provider_thread = threading.Thread(target=provider_server.serve_forever, daemon=True)
        provider_thread.start()

        identity_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        identity_private_pem = identity_key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption(),
        ).decode()
        identity_public_pem = identity_key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode()
        identity_issuer, identity_audience = "https://identity.atlas.test", "agentos-test"

        def issue_identity(subject: str, roles: list[str], scopes: list[str]) -> str:
            now = datetime.now(timezone.utc)
            return jwt.encode({
                "iss": identity_issuer, "aud": identity_audience, "sub": subject,
                "tenant_id": "legacy", "roles": roles, "scopes": scopes,
                "iat": now, "exp": now + timedelta(minutes=30),
            }, identity_private_pem, algorithm="RS256")

        feedback_proposer_jwt = issue_identity(
            "e2e.feedback-proposer", ["operator", "agent_service"],
            ["atlas:feedback:propose", "atlas:feedback:read"],
        )
        feedback_curator_jwt = issue_identity(
            "e2e.feedback-curator", ["atlas_curator"],
            ["atlas:feedback:review:read", "atlas:feedback:review:record"],
        )

        backend_env = os.environ.copy()
        backend_env["DATABASE_URL"] = f"sqlite:///{db_path}"
        backend_env["OPENAI_COMPAT_BASE_URL"] = f"http://127.0.0.1:{provider_server.server_port}/v1"
        backend_env["GITHUB_WEBHOOK_SECRET"] = E2E_GITHUB_WEBHOOK_SECRET
        backend_env["LAB_WORKER_URL"] = ""
        backend_env["LAB_WORKER_TOKEN"] = ""
        # This server is an isolated throwaway test instance; production remains fail-closed.
        backend_env["ALLOW_UNAUTHENTICATED_REVIEWER_ACTIONS"] = "false"
        backend_env["PLATFORM_ENVIRONMENT"] = "test"
        backend_env["PLATFORM_AUTH_ISSUER"] = identity_issuer
        backend_env["PLATFORM_AUTH_AUDIENCE"] = identity_audience
        backend_env["PLATFORM_AUTH_PUBLIC_KEY_PEM"] = identity_public_pem
        backend_env.pop("PLATFORM_AUTH_PUBLIC_KEYS_JSON", None)
        backend_env.pop("PLATFORM_AUTH_JWKS_URL", None)
        backend_env["ATLAS_ACCESS_POLICY_JSON"] = json.dumps({
            "version": 2,
            "principals": {
                "e2e.plan-author": {"token": PLAN_AUTHOR_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.independent-reviewer": {"token": PLAN_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.followup-reviewer": {"token": FOLLOWUP_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.agent-dag-approver": {"token": DAG_APPROVER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.measurement-approver": {"token": MEASUREMENT_APPROVER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-kpi-author": {"token": REPLAN_KPI_AUTHOR_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-fabric-author": {"token": REPLAN_FABRIC_AUTHOR_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-meaning-reviewer": {"token": REPLAN_MEANING_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-simulation-reviewer": {"token": REPLAN_SIMULATION_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-measurement-reviewer": {"token": REPLAN_MEASUREMENT_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-resolution-reviewer": {"token": REPLAN_RESOLUTION_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-trigger-evaluator": {"token": REPLAN_TRIGGER_EVALUATOR_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-proposal-reviewer": {"token": REPLAN_PROPOSAL_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.replan-outcome-reviewer": {"token": REPLAN_OUTCOME_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.other-tenant-reviewer": {"token": OTHER_TENANT_REVIEWER_TOKEN, "tenant_id": "e2e-isolated-tenant", "capabilities": ATLAS_CAPABILITIES},
                "e2e.hardware-independent-reviewer": {"token": HARDWARE_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ATLAS_CAPABILITIES},
                "e2e.read-only-reviewer": {"token": READ_ONLY_REVIEWER_TOKEN, "tenant_id": "legacy", "capabilities": ["evidence.read", "candidate.read"]},
            },
        })
        backend_env["PYTHONPATH"] = os.pathsep.join([
            str(Path(__file__).resolve().parent), str(BACKEND_DIR), backend_env.get("PYTHONPATH", "")
        ]).rstrip(os.pathsep)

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
            seed_restored_agent_job(db_path)
            backend_env["DATABASE_URL"] = f"sqlite:///{db_path}"
            print(f"Starting uvicorn on {BACKEND_URL} with temp DB {db_path}...")
            with backend_log.open("w") as blog, frontend_log.open("w") as flog:
                backend_proc = subprocess.Popen(
                    [
                        sys.executable,
                        "-m",
                        "uvicorn",
                        "e2e_app:app",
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
                    if token_state.get("preserve_feedback_auth") and "/platform/feedback/" in route.request.url:
                        route.continue_()
                        return
                    if token_state.get("inject_auth", True) is False:
                        route.continue_()
                        return
                    headers = dict(route.request.headers)
                    headers["authorization"] = f"Bearer {token_state['token']}"
                    route.continue_(headers=headers)
                context.route("**/api/v1/**", inject_test_reviewer)
                page = context.new_page()
                page.goto(FRONTEND_URL, wait_until="networkidle")
                page.get_by_label("Reviewer token").fill(PLAN_AUTHOR_TOKEN)
                page.get_by_role("button", name="Connect", exact=True).click()
                page.get_by_text("Reviewer · e2e.plan-author").wait_for()
                test_restored_run_tenant_isolation(page, token_state)
                test_reviewer_session_refresh(page, token_state)
                test_reviewer_scope_denial(page, token_state)
                test_hardware_evidence_user_journey(page, token_state)
                console_errors, page_errors, http_errors = attach_error_listeners(page)

                test_decision_desk(page, token_state, http_errors, console_errors)
                test_blind_review(page, token_state, http_errors, console_errors)
                test_fabric(page)
                test_lab_worker_backpressure(page, http_errors, console_errors)
                test_atlas_watchlist(page, token_state)
                test_atlas_to_labs_handoff(page)
                test_atlas_workspace_navigation(page)
                test_lab_worker_operations(page, token_state)
                test_agents(page, token_state, provider_stub)
                test_atlas_feedback_journey(page, token_state, feedback_proposer_jwt, feedback_curator_jwt)
                test_operations(page, token_state)
                test_responsive_navigation(page, token_state, http_errors, console_errors)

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
            print("\nALL 7 SURFACES PASSED WITH 0 CONSOLE/PAGE/NETWORK ERRORS.")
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
            provider_server.shutdown()
            provider_server.server_close()
            provider_thread.join(timeout=2)


if __name__ == "__main__":
    raise SystemExit(main())
