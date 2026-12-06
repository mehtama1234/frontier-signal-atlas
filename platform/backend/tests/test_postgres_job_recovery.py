"""Optional integration check for database-backed restart recovery."""

import asyncio
import os
import subprocess
import sys
import threading
from pathlib import Path
import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, event, func, select, text, update

from app import main
from app.config import settings
from app.db.models import (
    AgentRunJobRecord,
    AgentSchedulerStateRecord,
    DepartmentRun,
    LabDefinition,
    LabExecutionEvent,
    LabExecutionJobRecord,
    LabExecutionQueueStateRecord,
    PlatformContractRecord,
    ProviderCallAttemptRecord,
    ProviderCallResultRecord,
    WatchlistSignal,
    WorkNodeRecord,
    verified_agent_run_events,
)
from app.routers import agents


pytestmark = pytest.mark.skipif(
    not os.environ.get("TEST_POSTGRES_URL"),
    reason="TEST_POSTGRES_URL must point to a disposable PostgreSQL database",
)


def test_capacity_reduction_waits_for_jobs_holding_removed_slots(monkeypatch):
    """A lower shared cap drains active excess slots before reconciling."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from app.config import settings
    from app.services.agent_jobs import ensure_agent_job_coordinator_slots

    monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 2)
    ensure_agent_job_coordinator_slots(main.engine)
    with main.engine.connect() as active_job:
        transaction = active_job.begin()
        active_job.execute(text(
            "SELECT lock_id FROM agent_job_coordinator WHERE lock_id = 2 FOR UPDATE"
        )).scalar_one()
        monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 1)
        delete_started = threading.Event()
        finished = threading.Event()

        def observe_delete(_connection, _cursor, statement, _parameters, _context, _executemany):
            if statement.lstrip().upper().startswith("DELETE FROM AGENT_JOB_COORDINATOR"):
                delete_started.set()

        def reduce_capacity():
            ensure_agent_job_coordinator_slots(main.engine)
            finished.set()

        event.listen(main.engine, "before_cursor_execute", observe_delete)
        reducer = threading.Thread(target=reduce_capacity, daemon=True)
        reducer.start()
        try:
            assert delete_started.wait(timeout=2), "reduction did not attempt to remove the excess slot"
            assert not finished.wait(timeout=0.25), "reduction did not wait for the active slot lock"
            transaction.commit()
            reducer.join(timeout=5)
            assert not reducer.is_alive(), "capacity reconciliation did not finish after slot release"
            assert finished.is_set()
        finally:
            event.remove(main.engine, "before_cursor_execute", observe_delete)
            if reducer.is_alive():
                transaction.rollback()
                reducer.join(timeout=5)

    with main.engine.connect() as connection:
        slot_ids = connection.scalars(text(
            "SELECT lock_id FROM agent_job_coordinator ORDER BY lock_id"
        )).all()
    assert slot_ids == [1]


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


def _ensure_lab(session_factory):
    """Install one allowlisted source for isolated PostgreSQL queue tests."""
    from app.db.session import ROOT

    repo_id, lab_id = "frontier-signal-atlas", "lab01_verifiable_reasoning_flywheels"
    with session_factory() as db:
        lab = db.get(LabDefinition, f"{repo_id}:{lab_id}")
        if lab is None:
            db.add(LabDefinition(
                id=f"{repo_id}:{lab_id}", repo_id=repo_id, lab_id=lab_id,
                file_path=str(ROOT / repo_id / "labs" / f"{lab_id}.py"),
                topic=None, fundamental_limit=None, last_metrics_json=None, last_takeaway=None,
            ))
            db.commit()
        return db.get(LabDefinition, f"{repo_id}:{lab_id}")


def _reset_lab_queue(db):
    """Give each PostgreSQL queue test an isolated, serving queue state."""
    db.execute(delete(LabExecutionJobRecord))
    state = db.get(LabExecutionQueueStateRecord, 1)
    state.drain_mode = "serving"
    state.drain_requested_at = None
    state.drain_requested_by = None
    state.last_served_tenant_id = None


def test_postgres_lab_queue_serializes_workers_fences_stale_finish_and_recovers_expired_lease(monkeypatch):
    """Competing PostgreSQL workers claim once; fencing and restart recovery hold."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from concurrent.futures import ThreadPoolExecutor
    from uuid import uuid4
    from app.db.migrations import upgrade_database
    from app.services import lab_jobs

    upgrade_database(main.engine)
    lab = _ensure_lab(main.Session)
    tenant = "pg-lab-queue-" + uuid4().hex
    job_id = str(uuid4())
    now = time.time()
    created = time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(now))
    with main.Session() as db:
        _reset_lab_queue(db)
        db.add(LabExecutionJobRecord(
            id=job_id, lab_id=lab.id, tenant_id=tenant, created_by="pg-test-operator",
            created_at=created, status="queued", attempts=0, available_at=now - 1,
            lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
        ))
        db.add(LabExecutionEvent(
            id=str(uuid4()), execution_id=job_id, lab_id=lab.id, tenant_id=tenant,
            created_by="pg-test-operator", created_at=created, status="queued", reason=None,
        ))
        db.commit()

    entered = threading.Event()
    release = threading.Event()

    def block_executor(_path):
        entered.set()
        assert release.wait(timeout=5), "test did not release the claimed PostgreSQL worker"
        return {"metrics": {"pg_fixture": 1}, "takeaway": "synthetic PostgreSQL queue fixture"}

    monkeypatch.setattr(lab_jobs, "execute", block_executor)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(lab_jobs.process_one_lab_job, main.Session)
        assert entered.wait(timeout=5), "first PostgreSQL worker did not claim the job"
        assert lab_jobs.process_one_lab_job(main.Session) is False
        with main.Session() as db:
            claimed = db.get(LabExecutionJobRecord, job_id)
            assert claimed.status == "running"
            token = claimed.lease_token
        assert not lab_jobs._finish(
            main.Session,
            {"id": job_id, "lease_token": "stale-worker-token"},
            status="completed", result={"metrics": {"stale": 1}},
        )
        release.set()
        assert first.result(timeout=5) is True

    with main.Session() as db:
        completed = db.get(LabExecutionJobRecord, job_id)
        assert completed.status == "completed"
        assert completed.attempts == 1
        assert completed.lease_token is None

    # Simulate a process death by persisting an expired running lease. The
    # recovery worker must claim attempt two and add a new append-only event.
    recovered_id = str(uuid4())
    with main.Session() as db:
        _reset_lab_queue(db)
        db.add(LabExecutionJobRecord(
            id=recovered_id, lab_id=lab.id, tenant_id=tenant, created_by="pg-test-operator",
            created_at=created, status="running", attempts=1, available_at=now - 10,
            lease_expires_at=now - 1, lease_token="dead-process-token",
            updated_at=now - 1, last_error=None,
        ))
        db.add(LabExecutionEvent(
            id=str(uuid4()), execution_id=recovered_id, lab_id=lab.id, tenant_id=tenant,
            created_by="pg-test-operator", created_at=created, status="running", reason=None,
        ))
        db.commit()

    monkeypatch.setattr(lab_jobs, "execute", lambda _path: {
        "metrics": {"recovered": 1}, "takeaway": "recovered synthetic fixture",
    })
    assert lab_jobs.process_one_lab_job(main.Session) is True
    with main.Session() as db:
        recovered = db.get(LabExecutionJobRecord, recovered_id)
        assert recovered.status == "completed"
        assert recovered.attempts == 2
        events = db.scalars(select(LabExecutionEvent).where(
            LabExecutionEvent.execution_id == recovered_id,
        ).order_by(LabExecutionEvent.created_at, LabExecutionEvent.id)).all()
        assert [item.status for item in events] == ["running", "running", "completed"]
    assert "previous execution outcome is unknown" in events[1].reason
    assert "replayed at least once" in events[1].reason
    with main.Session() as db:
        recovered = db.get(LabExecutionJobRecord, recovered_id)
        assert recovered.last_failure_class == "backend_lost_during_execution"
        assert recovered.recovery_state == "resolved_after_retry"


def test_postgres_lab_queue_admission_serializes_tenant_capacity():
    """Two PostgreSQL submitters cannot both consume the final tenant slot."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from uuid import uuid4
    from app.db.migrations import upgrade_database
    from app.services.lab_jobs import MAX_QUEUE_PER_TENANT, enqueue_lab_job

    upgrade_database(main.engine)
    lab = _ensure_lab(main.Session)
    tenant = "pg-lab-admission-" + uuid4().hex
    now = time.time()
    created = time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(now))
    with main.Session() as db:
        for index in range(MAX_QUEUE_PER_TENANT - 1):
            job = LabExecutionJobRecord(
                id=str(uuid4()), lab_id=lab.id, tenant_id=tenant, created_by="pg-test-operator",
                created_at=created, status="queued", attempts=0, available_at=now + 3600,
                lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
            )
            db.add(job)
            db.add(LabExecutionEvent(
                id=str(uuid4()), execution_id=job.id, lab_id=lab.id, tenant_id=tenant,
                created_by="pg-test-operator", created_at=created, status="queued", reason=None,
            ))
        db.commit()

    gate = Barrier(2)

    def submit(actor):
        from fastapi import HTTPException

        gate.wait(timeout=5)
        with main.Session() as db:
            try:
                enqueue_lab_job(db, lab=lab, tenant_id=tenant, actor=actor)
                return "accepted"
            except HTTPException as exc:
                assert exc.status_code == 429
                return "full"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(submit, ["pg-operator-a", "pg-operator-b"]))
    assert sorted(outcomes) == ["accepted", "full"]
    with main.Session() as db:
        count = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
            LabExecutionJobRecord.tenant_id == tenant,
            LabExecutionJobRecord.status.in_(["queued", "running"]),
        ))
    assert count == MAX_QUEUE_PER_TENANT


def test_postgres_lab_queue_respects_configured_multi_slot_capacity(monkeypatch):
    """The singleton scheduler lock bounds concurrent leases across workers."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from uuid import uuid4
    from app.db.migrations import upgrade_database
    from app.services import lab_jobs

    monkeypatch.setattr(settings, "lab_execution_concurrency_limit", 2)
    upgrade_database(main.engine)
    lab = _ensure_lab(main.Session)
    suffix = uuid4().hex
    now = time.time()
    with main.Session() as db:
        _reset_lab_queue(db)
        for index in range(3):
            job_id = f"pg-slot-{suffix}-{index}"
            tenant = f"pg-slot-tenant-{index}"
            created = f"2026-12-06T00:00:0{index}+00:00"
            db.add(LabExecutionJobRecord(
                id=job_id, lab_id=lab.id, tenant_id=tenant, created_by="pg-slot-test",
                created_at=created, status="queued", attempts=0, available_at=now - 1,
                lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
            ))
            db.add(LabExecutionEvent(
                id=str(uuid4()), execution_id=job_id, lab_id=lab.id, tenant_id=tenant,
                created_by="pg-slot-test", created_at=created, status="queued", reason=None,
            ))
        db.commit()

    first = lab_jobs._claim_one(main.Session)
    second = lab_jobs._claim_one(main.Session)
    assert first is not None and second is not None
    assert first["id"] != second["id"]
    assert lab_jobs._claim_one(main.Session) is None
    with main.Session() as db:
        active = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
            LabExecutionJobRecord.status == "running",
            LabExecutionJobRecord.lease_expires_at > time.time(),
        ))
    assert active == 2


def test_postgres_lab_queue_drain_prevents_claims_until_operator_resumes():
    """Drain state is durable across DB sessions and serializes against every claimant."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from uuid import uuid4
    from app.db.migrations import upgrade_database
    from app.services import lab_jobs

    upgrade_database(main.engine)
    lab = _ensure_lab(main.Session)
    job_id = f"pg-drain-{uuid4().hex}"
    now = time.time()
    with main.Session() as db:
        db.execute(delete(LabExecutionJobRecord))
        state = db.get(LabExecutionQueueStateRecord, 1)
        state.drain_mode = "draining"
        state.drain_requested_at = now
        state.drain_requested_by = "pg-drain-operator"
        db.add(LabExecutionJobRecord(
            id=job_id, lab_id=lab.id, tenant_id="pg-drain-tenant", created_by="pg-drain-operator",
            created_at="2026-12-06T00:00:00+00:00", status="queued", attempts=0,
            available_at=now - 1, lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
        ))
        db.add(LabExecutionEvent(
            id=str(uuid4()), execution_id=job_id, lab_id=lab.id, tenant_id="pg-drain-tenant",
            created_by="pg-drain-operator", created_at="2026-12-06T00:00:00+00:00", status="queued", reason=None,
        ))
        db.commit()

    assert lab_jobs._claim_one(main.Session) is None
    lab_jobs.set_lab_queue_mode(main.Session, mode="serving", actor="pg-resume-operator")
    claim = lab_jobs._claim_one(main.Session)
    assert claim and claim["id"] == job_id


def test_postgres_lab_operator_replay_persists_single_tenant_owned_lineage():
    """A replay link and duplicate guard survive independent PostgreSQL sessions."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from uuid import uuid4
    from fastapi import HTTPException
    from app.db.migrations import upgrade_database
    from app.services.lab_jobs import enqueue_lab_job

    upgrade_database(main.engine)
    lab = _ensure_lab(main.Session)
    suffix = uuid4().hex
    source_id = f"pg-replay-source-{suffix}"
    with main.Session() as db:
        db.execute(delete(LabExecutionJobRecord))
        source = LabExecutionJobRecord(
            id=source_id, lab_id=lab.id, tenant_id=f"pg-replay-tenant-{suffix}",
            created_by="pg-replay-worker", created_at="2026-12-06T00:00:00+00:00",
            status="failed", attempts=3, available_at=time.time(), lease_expires_at=None,
            lease_token=None, updated_at=time.time(), last_error="Worker response lost",
            last_failure_class="worker_response_lost", recovery_state="terminal_outcome_unknown",
            replay_of_execution_id=None,
        )
        db.add(source)
        db.commit()

    tenant = f"pg-replay-tenant-{suffix}"
    with main.Session() as db:
        child = enqueue_lab_job(
            db, lab=lab, tenant_id=tenant, actor="pg-replay-operator",
            replay_of_execution_id=source_id,
        )
        child_id = child.id
    with main.Session() as db:
        child = db.get(LabExecutionJobRecord, child_id)
        assert child and child.replay_of_execution_id == source_id
        assert child.tenant_id == tenant and child.created_by == "pg-replay-operator"
        event_row = db.scalar(select(LabExecutionEvent).where(LabExecutionEvent.execution_id == child_id))
        assert event_row and source_id in event_row.reason and "may duplicate work" in event_row.reason
        with pytest.raises(HTTPException) as duplicate:
            enqueue_lab_job(db, lab=lab, tenant_id=tenant, actor="pg-replay-operator-2", replay_of_execution_id=source_id)
        assert duplicate.value.status_code == 409
        with pytest.raises(HTTPException) as cross_tenant:
            enqueue_lab_job(db, lab=lab, tenant_id="another-tenant", actor="other", replay_of_execution_id=source_id)
        assert cross_tenant.value.status_code == 404


def test_postgres_lab_queue_dispatch_rotates_tenants_and_preserves_fifo():
    """The persistent tenant cursor rotates eligible tenants across claims."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from uuid import uuid4
    from app.db.migrations import upgrade_database
    from app.services import lab_jobs

    upgrade_database(main.engine)
    lab = _ensure_lab(main.Session)
    suffix = uuid4().hex
    tenants = (f"pg-fair-a-{suffix}", f"pg-fair-b-{suffix}")
    jobs = [(f"{tenants[0]}-1", tenants[0]), (f"{tenants[0]}-2", tenants[0]),
            (f"{tenants[0]}-3", tenants[0]), (f"{tenants[1]}-1", tenants[1]),
            (f"{tenants[1]}-2", tenants[1])]
    now = time.time()
    with main.Session() as db:
        db.execute(delete(LabExecutionJobRecord))
        state = db.get(LabExecutionQueueStateRecord, 1)
        state.last_served_tenant_id = None
        for index, (job_id, tenant) in enumerate(jobs):
            created = f"2026-12-06T00:00:{index:02d}+00:00"
            db.add(LabExecutionJobRecord(
                id=job_id, lab_id=lab.id, tenant_id=tenant, created_by="pg-fair-test",
                created_at=created, status="queued", attempts=0, available_at=now - 1,
                lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
            ))
            db.add(LabExecutionEvent(
                id=str(uuid4()), execution_id=job_id, lab_id=lab.id, tenant_id=tenant,
                created_by="pg-fair-test", created_at=created, status="queued", reason=None,
            ))
        db.commit()

    order = []
    for _ in jobs:
        claim = lab_jobs._claim_one(main.Session)
        assert claim is not None
        order.append(claim["id"])
        assert lab_jobs._finish(main.Session, claim, status="completed")
    assert order == [jobs[0][0], jobs[3][0], jobs[1][0], jobs[4][0], jobs[2][0]]


def test_expired_agent_job_lease_recovers_after_worker_process_kill(monkeypatch, tmp_path):
    """Kill a worker after lease claim, then recover its PostgreSQL job."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", True)

    execute = agents.execute_next_fair_agent_job
    monkeypatch.setattr(agents, "execute_next_fair_agent_job", lambda *_args, **_kwargs: False)

    with TestClient(main.app) as client:
        _ensure_signal(main.Session)
        response = client.post("/api/v1/departments/runs", json={
            "blueprint_id": "2027-watchlist-audit",
        })
        assert response.status_code == 201, response.text
        run_id = response.json()["id"]

    monkeypatch.setattr(agents, "execute_next_fair_agent_job", execute)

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
        interrupted_events = verified_agent_run_events(db, run)
        assert [item["job_attempt"] for item in interrupted_events
                if item.get("event_type") == "agent_job_claimed"] == [1]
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
    with main.Session() as db:
        recovered_run = db.get(DepartmentRun, run_id)
        recovered_events = verified_agent_run_events(db, recovered_run)
    assert [item["job_attempt"] for item in recovered_events
            if item.get("event_type") == "agent_job_claimed"] == [1, 2]
    recovered_claim = next(item for item in recovered_events
                           if item.get("event_type") == "agent_job_claimed" and item.get("job_attempt") == 2)
    assert recovered_claim["recovered_from_attempt"] == 1
    assert [item["job_attempt"] for item in recovered_events
            if item.get("event_type") == "agent_job_completed"] == [2]


def test_provider_call_process_kill_escalates_without_retry(monkeypatch, tmp_path):
    """An uncheckpointed provider reservation must not be repeated after a kill."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    execute = agents.execute_next_fair_agent_job
    monkeypatch.setattr(agents, "execute_next_fair_agent_job", lambda *_args, **_kwargs: False)
    with TestClient(main.app) as client:
        response = client.post("/api/v1/departments/runs", json={
            "blueprint_id": "research-paper-to-mml",
            "router_mode": "openai_compat",
            "max_provider_calls_per_run": 2,
            "source_text": "A pinned test source paragraph for provider recovery.",
        })
        assert response.status_code == 201, response.text
        run_id = response.json()["id"]

    monkeypatch.setattr(agents, "execute_next_fair_agent_job", execute)
    marker = tmp_path / "provider-call-reserved"
    worker_code = """
import sys, time
from pathlib import Path
from uuid import uuid4
from app.db.session import Session
from app.db.models import DepartmentRun, PlatformContractRecord, ProviderCallAttemptRecord, WorkNodeRecord
from app.services import agent_jobs
def block_after_provider_reservation(run_id, **_kwargs):
    with Session() as db:
        run = db.get(DepartmentRun, run_id)
        extract = db.get(WorkNodeRecord, f'{run_id}:extract')
        contract = db.query(PlatformContractRecord).filter_by(
            run_id=run_id, contract_type='AgentProviderBudget'
        ).one()
        extract.status = 'verifying'
        db.add(ProviderCallAttemptRecord(
            id=str(uuid4()), run_id=run_id, tenant_id=run.tenant_id,
            budget_contract_sha256=contract.sha256, attempt_index=1,
        ))
        db.commit()
    Path(sys.argv[2]).write_text('reserved', encoding='utf-8')
    time.sleep(60)
agent_jobs.advance = block_after_provider_reservation
agent_jobs.execute_agent_job(sys.argv[1], Session)
"""
    worker = subprocess.Popen(
        [sys.executable, "-c", worker_code, run_id, str(marker)],
        cwd=Path(__file__).resolve().parents[1],
        env=os.environ.copy(),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not marker.exists():
            if worker.poll() is not None:
                pytest.fail(f"worker exited before reserving provider call: {worker.stderr.read()}")
            time.sleep(0.05)
        assert marker.exists(), "worker did not persist its provider attempt reservation"
        worker.kill()
        worker.wait(timeout=5)
    finally:
        if worker.poll() is None:
            worker.kill()
            worker.wait(timeout=5)

    with main.Session() as db:
        job = db.get(AgentRunJobRecord, run_id)
        run = db.get(DepartmentRun, run_id)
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

    assert recovered, "recovery worker did not inspect the interrupted provider attempt"
    assert detail["status"] == "halted"
    assert detail["agent_job"]["status"] == "completed"
    assert detail["nodes"][1]["status"] == "escalated"
    assert any(event.get("event_type") == "provider_call_recovery_escalated" for event in detail["events"])
    with main.Session() as db:
        attempts = list(db.query(ProviderCallAttemptRecord).filter_by(run_id=run_id))
        results = list(db.query(ProviderCallResultRecord).filter_by(run_id=run_id))
    assert len(attempts) == 1
    assert results == []


def test_global_postgres_gate_limits_concurrent_worker_processes(monkeypatch, tmp_path):
    """Two API processes cannot exceed the global PostgreSQL worker limit."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    execute = agents.execute_next_fair_agent_job
    monkeypatch.setattr(agents, "execute_next_fair_agent_job", lambda *_args, **_kwargs: False)
    with TestClient(main.app) as client:
        _ensure_signal(main.Session)
        run_ids = []
        for _ in range(2):
            response = client.post("/api/v1/departments/runs", json={
                "blueprint_id": "2027-watchlist-audit",
            })
            assert response.status_code == 201, response.text
            run_ids.append(response.json()["id"])

    monkeypatch.setattr(agents, "execute_next_fair_agent_job", execute)
    marker = tmp_path / "global-worker-entered-advance"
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
    first = subprocess.Popen(
        [sys.executable, "-c", worker_code, run_ids[0], str(marker)],
        cwd=Path(__file__).resolve().parents[1],
        env=os.environ.copy(),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not marker.exists():
            if first.poll() is not None:
                pytest.fail(f"first worker failed before entering its job: {first.stderr.read()}")
            time.sleep(0.05)
        assert marker.exists(), "first worker did not acquire the global PostgreSQL gate"

        result_file = tmp_path / "second-worker-result"
        second_code = """
import sys
from pathlib import Path
from app.db.session import Session
from app.services.agent_jobs import execute_agent_job
claimed = execute_agent_job(sys.argv[1], Session)
Path(sys.argv[2]).write_text(str(claimed), encoding='utf-8')
"""
        second = subprocess.run(
            [sys.executable, "-c", second_code, run_ids[1], str(result_file)],
            cwd=Path(__file__).resolve().parents[1],
            env=os.environ.copy(),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert second.returncode == 0, second.stderr
        assert result_file.read_text(encoding="utf-8") == "False"
        with main.Session() as db:
            second_job = db.get(AgentRunJobRecord, run_ids[1])
            assert second_job.status == "queued"
            assert second_job.attempts == 0
        with TestClient(main.app) as client:
            telemetry = client.get("/api/v1/departments/telemetry").json()
            assert telemetry["agent_jobs_global_concurrency_limit"] == 1
            assert telemetry["agent_jobs_global_concurrency_scope"] == "postgresql_database"
    finally:
        if first.poll() is None:
            first.kill()
            first.wait(timeout=5)

    with main.Session() as db:
        first_job = db.get(AgentRunJobRecord, run_ids[0])
        first_job.lease_expires_at = time.time() - 1
        first_job.updated_at = time.time() - 2
        db.commit()

    deadline = time.monotonic() + 15
    with TestClient(main.app) as client:
        while time.monotonic() < deadline:
            details = [
                client.get(f"/api/v1/departments/runs/{run_id}").json()
                for run_id in run_ids
            ]
            if all(detail["status"] in {"completed", "halted"} for detail in details):
                break
            time.sleep(0.1)

    assert [detail["status"] for detail in details] == ["completed", "completed"]
    assert [detail["agent_job"]["attempts"] for detail in details] == [2, 1]


def test_configured_postgres_capacity_allows_two_worker_processes(monkeypatch, tmp_path):
    """Two workers may run at once when two shared coordinator slots are configured."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from app.config import settings

    monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 2)

    async def no_recovery(_session_factory):
        await asyncio.Event().wait()

    monkeypatch.setattr(main, "recovery_worker", no_recovery)
    execute = agents.execute_next_fair_agent_job
    monkeypatch.setattr(agents, "execute_next_fair_agent_job", lambda *_args, **_kwargs: False)
    with TestClient(main.app) as client:
        _ensure_signal(main.Session)
        run_ids = []
        for _ in range(2):
            response = client.post("/api/v1/departments/runs", json={
                "blueprint_id": "2027-watchlist-audit",
            })
            assert response.status_code == 201, response.text
            run_ids.append(response.json()["id"])
        telemetry = client.get("/api/v1/departments/telemetry").json()
        assert telemetry["agent_jobs_global_concurrency_limit"] == 2
        assert telemetry["agent_jobs_queue_policy"] == "tenant_round_robin_then_fifo_then_run_id"

    monkeypatch.setattr(agents, "execute_next_fair_agent_job", execute)
    release = tmp_path / "release-workers"
    markers = [tmp_path / f"worker-{index}-entered" for index in range(2)]
    worker_code = """
import sys, time
from pathlib import Path
from app.db.session import Session
from app.services import agent_jobs
marker, release = Path(sys.argv[2]), Path(sys.argv[3])
def block_advance(*_args, **_kwargs):
    marker.write_text('entered', encoding='utf-8')
    deadline = time.monotonic() + 12
    while not release.exists() and time.monotonic() < deadline:
        time.sleep(0.02)
agent_jobs.advance = block_advance
agent_jobs.execute_agent_job(sys.argv[1], Session)
"""
    worker_env = os.environ.copy()
    worker_env["AGENTOS_GLOBAL_CONCURRENCY_LIMIT"] = "2"
    workers = [
        subprocess.Popen(
            [sys.executable, "-c", worker_code, run_id, str(marker), str(release)],
            cwd=Path(__file__).resolve().parents[1],
            env=worker_env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        for run_id, marker in zip(run_ids, markers, strict=True)
    ]
    try:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not all(marker.exists() for marker in markers):
            for worker in workers:
                if worker.poll() is not None:
                    pytest.fail(f"worker exited before acquiring a coordinator slot: {worker.stderr.read()}")
            time.sleep(0.05)
        assert all(marker.exists() for marker in markers), "configured capacity did not admit both workers"
    finally:
        release.touch()
        for worker in workers:
            if worker.poll() is None:
                worker.wait(timeout=8)
            assert worker.returncode == 0, worker.stderr.read()


def test_postgres_tenant_limit_is_shared_and_does_not_block_other_tenants(monkeypatch, tmp_path):
    """A tenant cap spans processes while another tenant can use global capacity."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from uuid import uuid4
    from app.config import settings
    from app.services.agent_jobs import enqueue_agent_job

    monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 2)
    monkeypatch.setattr(settings, "agentos_tenant_concurrency_limit", 1)

    async def no_recovery(_session_factory):
        await asyncio.Event().wait()

    monkeypatch.setattr(main, "recovery_worker", no_recovery)
    monkeypatch.setattr(agents, "execute_next_fair_agent_job", lambda *_args, **_kwargs: False)
    suffix = uuid4().hex
    run_ids = [f"quota-alpha-{suffix}-{n}" for n in (1, 2)] + [f"quota-beta-{suffix}-1"]
    with TestClient(main.app):
        with main.Session() as db:
            for run_id, tenant in zip(run_ids, ("quota-alpha", "quota-alpha", "quota-beta"), strict=True):
                db.add(DepartmentRun(
                    id=run_id, tenant_id=tenant, name="tenant-quota-fixture",
                    blueprint_id="2027-watchlist-audit", status="running", events=[],
                ))
                db.flush()
                enqueue_agent_job(db, run_id, {"source_text": None, "router_mode": "local_replay"})
            db.commit()

    release = tmp_path / "release-tenant-workers"
    alpha_marker = tmp_path / "alpha-worker-entered"
    beta_marker = tmp_path / "beta-worker-entered"
    result_file = tmp_path / "second-alpha-result"
    worker_code = """
import sys, time
from pathlib import Path
from app.db.session import Session
from app.services import agent_jobs
marker, release = Path(sys.argv[2]), Path(sys.argv[3])
def block_advance(*_args, **_kwargs):
    marker.write_text('entered', encoding='utf-8')
    deadline = time.monotonic() + 12
    while not release.exists() and time.monotonic() < deadline:
        time.sleep(0.02)
agent_jobs.advance = block_advance
claimed = agent_jobs.execute_agent_job(sys.argv[1], Session)
if len(sys.argv) > 4:
    Path(sys.argv[4]).write_text(str(claimed), encoding='utf-8')
"""
    worker_env = os.environ.copy()
    worker_env["AGENTOS_GLOBAL_CONCURRENCY_LIMIT"] = "2"
    worker_env["AGENTOS_TENANT_CONCURRENCY_LIMIT"] = "1"
    worker_a = subprocess.Popen(
        [sys.executable, "-c", worker_code, run_ids[0], str(alpha_marker), str(release)],
        cwd=Path(__file__).resolve().parents[1], env=worker_env,
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
    )
    worker_beta = None
    try:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not alpha_marker.exists():
            if worker_a.poll() is not None:
                pytest.fail(f"alpha worker exited before claim: {worker_a.stderr.read()}")
            time.sleep(0.05)
        assert alpha_marker.exists(), "first alpha worker did not acquire its tenant slot"
        second_alpha = subprocess.run(
            [sys.executable, "-c", worker_code, run_ids[1], str(tmp_path / "alpha-second-entered"), str(release), str(result_file)],
            cwd=Path(__file__).resolve().parents[1], env=worker_env,
            capture_output=True, text=True, timeout=10, check=False,
        )
        assert second_alpha.returncode == 0, second_alpha.stderr
        assert result_file.read_text(encoding="utf-8") == "False"
        worker_beta = subprocess.Popen(
            [sys.executable, "-c", worker_code, run_ids[2], str(beta_marker), str(release)],
            cwd=Path(__file__).resolve().parents[1], env=worker_env,
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
        )
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not beta_marker.exists():
            if worker_beta.poll() is not None:
                pytest.fail(f"beta worker exited before claim: {worker_beta.stderr.read()}")
            time.sleep(0.05)
        assert beta_marker.exists(), "beta worker could not use remaining global capacity"
    finally:
        release.touch()
        for worker in (worker_a, worker_beta):
            if worker is not None and worker.poll() is None:
                worker.wait(timeout=8)
            if worker is not None:
                assert worker.returncode == 0, worker.stderr.read()


def test_postgres_fair_dispatch_serializes_tenant_turns_across_workers(monkeypatch, tmp_path):
    """Independent processes claim different tenant turns through one locked cursor."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from app.config import settings
    from app.services.agent_jobs import _canonical_digest, ensure_agent_job_coordinator_slots
    from uuid import uuid4

    monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 2)
    ensure_agent_job_coordinator_slots(main.engine)
    async def no_recovery(_session_factory):
        await asyncio.Event().wait()
    monkeypatch.setattr(main, "recovery_worker", no_recovery)
    monkeypatch.setattr(agents, "execute_next_fair_agent_job", lambda *_args, **_kwargs: False)

    base = time.time() - 20
    suffix = uuid4().hex
    run_ids = (f"fair-alpha-{suffix}-01", f"fair-alpha-{suffix}-02", f"fair-beta-{suffix}-01", f"fair-beta-{suffix}-02")
    tenants = ("alpha", "alpha", "beta", "beta")
    with TestClient(main.app):
        with main.Session() as db:
            db.execute(update(AgentRunJobRecord).where(AgentRunJobRecord.status == "queued").values(status="completed"))
            for index, (run_id, tenant) in enumerate(zip(run_ids, tenants, strict=True)):
                context = {"inject": None, "source_text": None, "router_mode": "local_replay"}
                db.add(DepartmentRun(
                    id=run_id, tenant_id=tenant, name="fairness-fixture",
                    blueprint_id="2027-watchlist-audit", status="running", events=[],
                ))
                db.flush()
                db.add(AgentRunJobRecord(
                    run_id=run_id, tenant_id=tenant, status="queued", execution_context_json=context,
                    context_sha256=_canonical_digest(context), attempts=0, lease_expires_at=None,
                    updated_at=base + index, last_error=None,
                ))
            state = db.get(AgentSchedulerStateRecord, 1)
            state.last_tenant_id = None
            state.updated_at = base
            db.commit()

    worker_code = """
import sys, time
from pathlib import Path
from app.db.session import Session
from app.services import agent_jobs
def mark_claim(run_id, **_kwargs):
    Path(sys.argv[1]).write_text(run_id, encoding='utf-8')
    time.sleep(1.0)
agent_jobs.advance = mark_claim
if not agent_jobs.execute_next_fair_agent_job(Session):
    raise SystemExit('fair dispatcher did not claim a job')
"""
    env = os.environ.copy()
    env["AGENTOS_GLOBAL_CONCURRENCY_LIMIT"] = "2"
    markers = [tmp_path / "fair-worker-a", tmp_path / "fair-worker-b"]
    workers = [
        subprocess.Popen(
            [sys.executable, "-c", worker_code, str(marker)],
            cwd=Path(__file__).resolve().parents[1], env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
        )
        for marker in markers
    ]
    for worker in workers:
        stdout, stderr = worker.communicate(timeout=15)
        assert worker.returncode == 0, f"{stdout}\n{stderr}"
    selected = [marker.read_text(encoding="utf-8") for marker in markers]
    with main.Session() as db:
        selected_tenants = {
            db.get(DepartmentRun, run_id).tenant_id for run_id in selected
        }
        assert selected_tenants == {"alpha", "beta"}
        cursor = db.get(AgentSchedulerStateRecord, 1)
        assert cursor.last_tenant_id in selected_tenants
        queued_by_tenant = {
            tenant: db.scalar(select(AgentRunJobRecord.run_id).where(
                AgentRunJobRecord.tenant_id == tenant,
                AgentRunJobRecord.status == "queued",
            ))
            for tenant in ("alpha", "beta")
        }
        assert all(queued_by_tenant.values())


def test_postgres_webhook_delivery_claim_recovers_after_worker_kill(tmp_path):
    """A second process can reclaim a durable webhook lease after its owner dies."""
    if not main.engine.url.drivername.startswith("postgresql"):
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")

    from uuid import uuid4
    from app.db.models import GitHubWorkflowDeliveryRecord
    from app.routers.atlas import _claim_github_workflow_delivery

    delivery_id = str(uuid4())
    payload_sha256 = "a" * 64
    markers = [tmp_path / "webhook-claim-state-a", tmp_path / "webhook-claim-state-b"]
    worker_code = """
import sys, time
from pathlib import Path
from app.db.session import Session
from app.routers.atlas import _claim_github_workflow_delivery
with Session() as db:
    state, _, _ = _claim_github_workflow_delivery(db, sys.argv[1], sys.argv[2])
Path(sys.argv[3]).write_text(state, encoding='utf-8')
if state == 'claimed':
    time.sleep(60)
"""
    with TestClient(main.app):
        pass
    workers = [
        subprocess.Popen(
            [sys.executable, "-c", worker_code, delivery_id, payload_sha256, str(marker)],
            cwd=Path(__file__).resolve().parents[1], env=os.environ.copy(),
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
        )
        for marker in markers
    ]
    try:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not all(marker.exists() for marker in markers):
            for worker in workers:
                if worker.poll() is not None:
                    pytest.fail(f"webhook claim worker exited early: {worker.stderr.read()}")
            time.sleep(0.05)
        assert all(marker.exists() for marker in markers), "webhook workers did not persist claim results"
        states = [marker.read_text(encoding="utf-8") for marker in markers]
        assert sorted(states) == ["claimed", "processing"]
        for worker, state in zip(workers, states, strict=True):
            if state == "claimed":
                worker.kill()
            worker.wait(timeout=5)
    finally:
        for worker in workers:
            if worker.poll() is None:
                worker.kill()
                worker.wait(timeout=5)

    with TestClient(main.app):
        with main.Session() as db:
            delivery = db.get(GitHubWorkflowDeliveryRecord, delivery_id)
            assert delivery.status == "processing" and delivery.attempts == 1
            delivery.lease_expires_at = 0
            db.commit()
        with main.Session() as db:
            state, _, _ = _claim_github_workflow_delivery(db, delivery_id, payload_sha256)
            assert state == "claimed"
        with main.Session() as db:
            delivery = db.get(GitHubWorkflowDeliveryRecord, delivery_id)
            assert delivery.status == "processing" and delivery.attempts == 2
