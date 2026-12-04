"""Optional integration check for database-backed restart recovery."""

import os
import subprocess
import sys
from pathlib import Path
import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app import main
from app.db.models import AgentRunJobRecord, DepartmentRun, WatchlistSignal
from app.routers import agents


pytestmark = pytest.mark.skipif(
    not os.environ.get("TEST_POSTGRES_URL"),
    reason="TEST_POSTGRES_URL must point to a disposable PostgreSQL database",
)


def _ensure_signal(session_factory):
    with session_factory() as db:
        if db.scalar(select(WatchlistSignal.id).limit(1)) is None:
            db.add(WatchlistSignal(
                id="POSTGRES-RECOVERY-CI-SIGNAL",
                theme_slug="postgres-recovery-ci",
                kpi="fixture_kpi",
                baseline_dec_2026="10%",
                bull_confirmation_2027=">= 20%",
                bear_disproof_2027="< 10%",
                cadence="monthly",
            ))
            db.commit()


def test_expired_agent_job_lease_recovers_after_worker_process_kill(monkeypatch, tmp_path):
    """Kill a worker after lease claim, then recover its PostgreSQL job."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    execute = agents.execute_agent_job
    monkeypatch.setattr(agents, "execute_agent_job", lambda *_args, **_kwargs: False)

    with TestClient(main.app) as client:
        _ensure_signal(main.Session)
        response = client.post("/api/v1/departments/runs", json={
            "blueprint_id": "2027-watchlist-audit",
        })
        assert response.status_code == 201, response.text
        run_id = response.json()["id"]

    monkeypatch.setattr(agents, "execute_agent_job", execute)

    marker = tmp_path / "worker-entered-advance"
    worker_code = """
import sys, time
from pathlib import Path
from app.db.session import Session
from app.services import agent_jobs
def block_advance(*_args, **_kwargs):
    Path(sys.argv[2]).write_text('entered', encoding='utf-8')
    time.sleep(60)
agent_jobs.advance = block_advance
agent_jobs.execute_agent_job(sys.argv[1], Session)
"""
    env = os.environ.copy()
    worker = subprocess.Popen(
        [sys.executable, "-c", worker_code, run_id, str(marker)],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not marker.exists():
            if worker.poll() is not None:
                pytest.fail(f"worker exited before acquiring the job lease: {worker.stderr.read()}")
            time.sleep(0.05)
        assert marker.exists(), "worker did not enter DAG advancement after claiming its lease"
        worker.kill()
        worker.wait(timeout=5)
    finally:
        if worker.poll() is None:
            worker.kill()
            worker.wait(timeout=5)

    # The worker process is gone. Expire its lease to exercise the restart path
    # without waiting for the production 90-second lease duration.
    with main.Session() as db:
        job = db.get(AgentRunJobRecord, run_id)
        run = db.get(DepartmentRun, run_id)
        assert job.status == "running"
        job.lease_expires_at = time.time() - 1
        job.updated_at = time.time() - 2
        run.status = "running"
        db.commit()

    recovered = False
    deadline = time.monotonic() + 12
    with TestClient(main.app) as client:
        while time.monotonic() < deadline:
            detail = client.get(f"/api/v1/departments/runs/{run_id}").json()
            if detail["status"] in {"completed", "halted"}:
                recovered = True
                break
            time.sleep(0.1)

    assert recovered, "recovery worker did not claim the expired PostgreSQL lease"
    assert detail["status"] == "completed", detail
    assert detail["agent_job"]["status"] == "completed"
    assert detail["agent_job"]["attempts"] == 2
    assert [node["status"] for node in detail["nodes"]] == ["passed"] * 4
