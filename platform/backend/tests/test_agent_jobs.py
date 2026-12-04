import time

from app.db.models import AgentRunJobRecord, DepartmentRun, WatchlistSignal
from app.services.agent_jobs import execute_agent_job, quarantine_untracked_running_runs


def _ensure_watchlist_fixture(client):
    """Keep this execution test independent of optional sibling repository data."""
    with client.sessions() as db:
        if db.query(WatchlistSignal).first() is None:
            db.add(WatchlistSignal(
                id="AGENT-JOBS-CI-SIGNAL",
                theme_slug="agent-jobs-ci",
                kpi="fixture_kpi",
                baseline_dec_2026="10%",
                bull_confirmation_2027=">= 20%",
                bear_disproof_2027="< 10%",
                cadence="monthly",
            ))
            db.commit()


def test_run_launch_persists_context_and_job_lease_state(client):
    _ensure_watchlist_fixture(client)
    created = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "2027-watchlist-audit",
    })
    run_id = created.json()["id"]
    detail = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert detail["status"] == "completed", (detail["agent_job"], detail["events"][-5:])
    assert detail["agent_job"]["status"] == "completed"
    assert detail["agent_job"]["attempts"] == 1
    assert len(detail["agent_job"]["context_sha256"]) == 64
    assert any(event.get("event_type") == "agent_job_claimed" for event in detail["events"])
    assert any(event.get("event_type") == "agent_job_completed" for event in detail["events"])


def test_expired_job_lease_resumes_from_persisted_node_checkpoints(client):
    _ensure_watchlist_fixture(client)
    run_id = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "2027-watchlist-audit",
    }).json()["id"]
    with client.sessions() as db:
        job = db.get(AgentRunJobRecord, run_id)
        run = db.get(DepartmentRun, run_id)
        job.status = "running"
        job.lease_expires_at = time.time() - 1
        run.status = "running"
        db.commit()

    assert execute_agent_job(run_id, client.sessions)
    state = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert state["status"] == "completed"
    assert state["agent_job"]["status"] == "completed"
    assert state["agent_job"]["attempts"] == 2
    assert [node["status"] for node in state["nodes"]] == ["passed"] * 4


def test_corrupt_execution_context_fails_closed(client):
    run_id = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "2027-watchlist-audit",
    }).json()["id"]
    with client.sessions() as db:
        job = db.get(AgentRunJobRecord, run_id)
        job.status = "queued"
        context = dict(job.execution_context_json)
        context["router_mode"] = "openai_compat"
        job.execution_context_json = context
        db.commit()

    assert execute_agent_job(run_id, client.sessions)
    state = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert state["status"] == "halted"
    assert state["agent_job"]["status"] == "failed"
    assert "context digest mismatch" in state["agent_job"]["last_error"]


def test_untracked_legacy_running_rows_are_quarantined(client):
    run_id = "legacy-running-without-job"
    with client.sessions() as db:
        db.add(DepartmentRun(
            id=run_id,
            name="legacy",
            blueprint_id="2027-watchlist-audit",
            status="running",
            events=[],
        ))
        db.commit()

    assert quarantine_untracked_running_runs(client.sessions) == 1
    state = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert state["status"] == "halted"
    assert state["agent_job"] is None
    assert state["events"][-1]["event_type"] == "agent_job_missing_context"
