import time

from sqlalchemy import text

from app.db.models import AgentRunJobRecord, AgentTenantJobCoordinatorRecord, DepartmentRun, WatchlistSignal, verified_agent_run_events
from app.services.agent_jobs import _claim_fair_queue_job, _tenant_semaphore, execute_agent_job, execute_next_fair_agent_job, enqueue_agent_job, quarantine_untracked_running_runs
from app.services.agent_jobs import _canonical_digest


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
    assert detail["agent_job"]["active_started_at"] is None
    assert detail["agent_job"]["active_wall_time_seconds"] > 0
    assert len(detail["agent_job"]["context_sha256"]) == 64
    assert any(event.get("event_type") == "agent_job_claimed" for event in detail["events"])
    assert any(event.get("event_type") == "agent_job_completed" for event in detail["events"])
    ledger = detail["event_ledger"]
    assert [entry["sequence"] for entry in ledger] == list(range(len(ledger)))
    assert [entry["event_json"] for entry in ledger] == detail["events"]
    assert all(len(entry["event_sha256"]) == 64 and len(entry["previous_sha256"]) == 64 for entry in ledger)
    assert ledger[0]["previous_sha256"] == "0" * 64
    event_types = [entry["event_json"].get("event_type") for entry in ledger if entry["event_json"].get("event_type")]
    assert {"run_started", "agent_job_queued", "agent_job_claimed", "agent_job_completed"} <= set(event_types)


def test_operator_run_reads_reject_corrupt_compatibility_timeline(client):
    run_id = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "2027-watchlist-audit",
    }).json()["id"]
    with client.sessions() as db:
        db.execute(text("UPDATE department_runs SET events='[{\"event_type\":\"forged\"}]' WHERE id=:run_id"),
                   {"run_id": run_id})
        db.commit()

    assert client.get(f"/api/v1/departments/runs/{run_id}").status_code == 409
    assert client.get("/api/v1/departments/telemetry").status_code == 409
    stream = client.get(f"/api/v1/departments/runs/{run_id}/stream")
    assert stream.status_code == 200
    assert "event: integrity_error" in stream.text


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
        job.active_started_at = time.time() - 3
        job.active_wall_time_seconds = 0.25
        run.status = "running"
        db.commit()

    assert execute_agent_job(run_id, client.sessions)
    state = client.get(f"/api/v1/departments/runs/{run_id}").json()
    assert state["status"] == "completed"
    assert state["agent_job"]["status"] == "completed"
    assert state["agent_job"]["attempts"] == 2
    assert state["agent_job"]["active_wall_time_seconds"] >= 3.25
    assert state["agent_job"]["active_started_at"] is None
    assert [node["status"] for node in state["nodes"]] == ["passed"] * 4
    with client.sessions() as db:
        events = verified_agent_run_events(db, db.get(DepartmentRun, run_id))
    recovered_claim = next(event for event in events if event.get("event_type") == "agent_job_claimed" and event.get("job_attempt") == 2)
    assert recovered_claim["recovered_from_attempt"] == 1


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
            tenant_id="legacy",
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


def test_fair_dispatch_rotates_tenants_and_preserves_each_tenants_fifo(client):
    # Keep these synthetic jobs younger than the recovery worker's age cutoff
    # so it cannot consume the queue while this test drives claims manually.
    now = time.time()
    with client.sessions() as db:
        for tenant, run_ids in {
            "alpha": ["alpha-01", "alpha-02", "alpha-03"],
            "beta": ["beta-01", "beta-02"],
        }.items():
            for index, run_id in enumerate(run_ids):
                db.add(DepartmentRun(
                    id=run_id, tenant_id=tenant, name="fixture", blueprint_id="2027-watchlist-audit",
                    status="running", events=[],
                ))
                db.flush()
                context = {"inject": None, "source_text": None, "router_mode": "local_replay"}
                db.add(AgentRunJobRecord(
                    run_id=run_id, tenant_id=tenant, status="queued", execution_context_json=context,
                    context_sha256=_canonical_digest(context), attempts=0, lease_expires_at=None,
                    updated_at=now + index, last_error=None,
                ))
        db.commit()

    dispatched = [_claim_fair_queue_job(client.sessions) for _ in range(5)]
    assert dispatched == ["alpha-01", "beta-01", "alpha-02", "beta-02", "alpha-03"]


def test_fair_dispatch_skips_tenant_at_local_concurrency_ceiling(client, monkeypatch):
    from app.config import settings
    from app.services import agent_jobs

    monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 3)
    monkeypatch.setattr(settings, "agentos_tenant_concurrency_limit", 1)
    now = time.time() + 5
    with client.sessions() as db:
        for tenant in ("alpha", "beta"):
            run_id = f"quota-{tenant}"
            db.add(DepartmentRun(
                id=run_id, tenant_id=tenant, name="quota-fixture",
                blueprint_id="2027-watchlist-audit", status="running", events=[],
            ))
            db.flush()
            enqueue_agent_job(db, run_id, {"source_text": None, "router_mode": "local_replay"})
            job = db.get(AgentRunJobRecord, run_id)
            job.updated_at = now
        db.commit()
    from app import main
    from app.services.agent_jobs import ensure_agent_job_coordinator_slots
    ensure_agent_job_coordinator_slots(main.engine)

    # Simulate an older running API process whose local setting was not yet
    # updated during rollout. The persisted shared policy must govern inserts.
    monkeypatch.setattr(settings, "agentos_tenant_concurrency_limit", 3)
    with client.sessions() as db:
        run_id = "quota-alpha-stale-config"
        db.add(DepartmentRun(
            id=run_id, tenant_id="alpha", name="stale-config-fixture",
            blueprint_id="2027-watchlist-audit", status="running", events=[],
        ))
        db.flush()
        enqueue_agent_job(db, run_id, {"source_text": None, "router_mode": "local_replay"})
        db.commit()

    monkeypatch.setattr(settings, "agentos_tenant_concurrency_limit", 1)
    alpha_slot = _tenant_semaphore("alpha")
    assert alpha_slot is not None and alpha_slot.acquire(blocking=False)
    monkeypatch.setattr(agent_jobs, "_execute_agent_job_with_lease", lambda run_id, *_args, **_kwargs: True)
    try:
        assert execute_next_fair_agent_job(client.sessions)
        with client.sessions() as db:
            alpha = db.get(AgentRunJobRecord, "quota-alpha")
            beta = db.get(AgentRunJobRecord, "quota-beta")
            assert alpha.status == "queued"
            assert beta.status == "running"
            slots = db.query(AgentTenantJobCoordinatorRecord).order_by(
                AgentTenantJobCoordinatorRecord.tenant_id,
                AgentTenantJobCoordinatorRecord.lock_id,
            ).all()
            assert [(slot.tenant_id, slot.lock_id) for slot in slots] == [("alpha", 1), ("beta", 1)]
            assert db.get(AgentRunJobRecord, "quota-alpha-stale-config").status == "queued"
            assert db.get(AgentRunJobRecord, "quota-alpha-stale-config").status == "queued"
    finally:
        alpha_slot.release()


def test_agent_runs_and_cancellation_are_tenant_scoped(client, monkeypatch):
    import json

    from app.config import settings
    from app.routers import agents as agents_router
    from app.services.reviewer_auth import authenticated_reviewer

    tokens = {
        "alpha": "agent-tenant-alpha-token-is-long-and-unique-000000000",
        "beta": "agent-tenant-beta-token-is-long-and-unique-0000000000",
    }
    policy = {"version": 2, "principals": {
        tenant: {
            "token": token, "tenant_id": tenant,
            "capabilities": ["agent.run", "agent.read", "agent.cancel"],
        }
        for tenant, token in tokens.items()
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    monkeypatch.setattr(settings, "agentos_operator_token", None)
    monkeypatch.setattr(agents_router, "execute_next_fair_agent_job", lambda *_args, **_kwargs: False)
    client.app.dependency_overrides.pop(authenticated_reviewer, None)

    def headers(tenant):
        return {"Authorization": f"Bearer {tokens[tenant]}"}

    runs = {}
    for tenant in ("alpha", "beta"):
        response = client.post(
            "/api/v1/departments/runs",
            json={"blueprint_id": "2027-watchlist-audit"},
            headers=headers(tenant),
        )
        assert response.status_code == 201, response.text
        runs[tenant] = response.json()["id"]
        assert response.json()["created_by"] == tenant

    assert client.get(f"/api/v1/departments/runs/{runs['alpha']}", headers=headers("beta")).status_code == 404
    assert client.post(f"/api/v1/departments/runs/{runs['alpha']}/replay", headers=headers("beta")).status_code == 404
    assert client.post(f"/api/v1/departments/runs/{runs['alpha']}/cancel", headers=headers("beta")).status_code == 404
    assert client.get("/api/v1/departments/telemetry", headers=headers("alpha")).json()["runs_count"] == 1
    assert client.get("/api/v1/departments/telemetry", headers=headers("beta")).json()["runs_count"] == 1
    cancelled = client.post(f"/api/v1/departments/runs/{runs['alpha']}/cancel", headers=headers("alpha"))
    assert cancelled.status_code == 202
    assert cancelled.json()["requested_by"] == "alpha"
    assert client.post(f"/api/v1/departments/runs/{runs['alpha']}/cancel", headers=headers("alpha")).json()["requested_by"] == "alpha"
    detail = client.get(f"/api/v1/departments/runs/{runs['alpha']}", headers=headers("alpha")).json()
    assert detail["created_by"] == "alpha"
    assert detail["cancellation_requested_by"] == "alpha"

    with client.sessions() as db:
        run = db.get(DepartmentRun, runs["alpha"])
        job = db.get(AgentRunJobRecord, runs["alpha"])
        assert run.tenant_id == job.tenant_id == "alpha"
        assert run.created_by == "alpha"
