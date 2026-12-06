import asyncio
import os
import shutil
import time

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.mark.parametrize(
    "model,x,y,expected",
    [
        ("rsi", 0.5, 1.75, 1 / (0.5 / 50 + 0.5 / 1.75)),
        ("hpma", 25, 0.95, (1 - 0.06 * (0.05 + 0.95 * 0.06)) ** 25),
        ("spot_compute", 5, 5, 2.5),
        ("kelly_survival", 0, 0.65, 100),
    ],
)
def test_reference_cell(client, model, x, y, expected):
    result = client.post(
        "/api/v1/labs/phase-sweep", json=dict(model=model, x_values=[x], y_values=[y])
    ).json()
    assert result["matrix"][0][0] == pytest.approx(expected)


def test_live_lab(client, monkeypatch):
    from app.services import lab_jobs

    monkeypatch.setattr(lab_jobs, "execute", lambda _path: {
        "metrics": {"fixture": 1}, "takeaway": "Synthetic API queue fixture.",
    })
    lab = next(
        l
        for l in client.get("/api/v1/labs").json()
        if l["repo_id"] == "frontier-signal-atlas"
    )
    response = client.post("/api/v1/labs/{repo_id}/{lab_id}/run".format(**lab))
    assert response.status_code == 202, response.text
    actual = response.json()
    assert actual["status"] == "queued"
    assert actual["execution_id"]
    deadline = time.monotonic() + 3
    saved_run = None
    while time.monotonic() < deadline:
        saved_run = next((item for item in client.get("/api/v1/labs/runs").json()
                          if item["execution_id"] == actual["execution_id"]), None)
        if saved_run and saved_run["status"] == "completed":
            break
        time.sleep(0.05)
    assert saved_run and saved_run["status"] == "completed"
    latest = next(l for l in client.get("/api/v1/labs").json() if l["id"] == lab["id"])
    assert latest["last_metrics_json"] == {"fixture": 1}
    assert latest["last_execution_by"] == "ci-reviewer"
    history = client.get("/api/v1/labs/runs").json()
    saved_run = next(item for item in history if item["execution_id"] == actual["execution_id"])
    assert saved_run["status"] == "completed"
    assert [event["status"] for event in saved_run["events"]] == ["queued", "running", "completed"]
    assert client.post("/api/v1/labs/no/missing/run").status_code == 404


@pytest.mark.parametrize(
    "transport_error,expected_class,expected_phrase",
    [
        ("connect", "connection_failed", "before execution was confirmed"),
        ("read", "worker_response_lost", "outcome is unknown"),
    ],
)
def test_lab_runner_classifies_worker_connection_and_lost_response(monkeypatch, tmp_path, transport_error, expected_class, expected_phrase):
    import httpx
    from fastapi import HTTPException
    from app.config import settings
    from app.services import lab_runner

    monkeypatch.setattr(settings, "lab_worker_url", "http://worker.invalid")
    monkeypatch.setattr(settings, "lab_worker_token", "worker-test-token")
    source = tmp_path / "lab.py"
    source.write_text("pass\n")
    exception = httpx.ConnectError("fixture") if transport_error == "connect" else httpx.ReadTimeout("fixture")

    def fail_rpc(*_args, **_kwargs):
        raise exception

    monkeypatch.setattr(lab_runner.httpx, "post", fail_rpc)
    with pytest.raises(HTTPException) as captured:
        lab_runner.execute(source)
    assert captured.value.status_code == 503
    assert captured.value.headers["X-Lab-Recovery-Class"] == expected_class
    assert expected_phrase in captured.value.detail


def test_lab_execution_results_are_private_to_authenticated_tenant(client, monkeypatch):
    from app.config import settings
    from app.services import reviewer_auth
    from app.services import lab_jobs

    principals = {
        "team-a-operator": {"tenant_id": "team-a", "token": "a" * 40, "capabilities": ["api.mutate"]},
        "team-b-operator": {"tenant_id": "team-b", "token": "b" * 40, "capabilities": ["api.mutate"]},
    }
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(reviewer_auth, "_access_policy", lambda: (2, principals))
    client.app.dependency_overrides.pop(reviewer_auth.authenticated_reviewer, None)
    monkeypatch.setattr(lab_jobs, "execute", lambda _path: {"metrics": {"score": 17}, "takeaway": "fixture"})
    header_a = {"Authorization": "Bearer " + "a" * 40}
    header_b = {"Authorization": "Bearer " + "b" * 40}
    lab = client.get("/api/v1/labs", headers=header_a).json()[0]
    assert lab["last_metrics_json"] is None
    run = client.post(f"/api/v1/labs/{lab['repo_id']}/{lab['lab_id']}/run", headers=header_a)
    assert run.status_code == 202, run.text
    deadline = time.monotonic() + 3
    own_history = []
    while time.monotonic() < deadline:
        own_history = client.get("/api/v1/labs/runs", headers=header_a).json()
        if own_history and own_history[0]["status"] == "completed":
            break
        time.sleep(0.05)
    execution_id = run.json()["execution_id"]
    assert any(item["execution_id"] == execution_id and item["status"] == "completed" for item in own_history)
    own = next(item for item in client.get("/api/v1/labs", headers=header_a).json() if item["id"] == lab["id"])
    other = next(item for item in client.get("/api/v1/labs", headers=header_b).json() if item["id"] == lab["id"])
    assert own["last_metrics_json"] == {"score": 17}
    assert own["last_execution_by"] == "team-a-operator"
    assert other["last_metrics_json"] is None
    assert other["last_execution_by"] is None
    own_history = client.get("/api/v1/labs/runs", headers=header_a).json()
    other_history = client.get("/api/v1/labs/runs", headers=header_b).json()
    assert any(item["execution_id"] == run.json()["execution_id"] for item in own_history)
    assert not other_history


def test_lab_worker_rejection_is_persisted_as_tenant_private_event(client, monkeypatch):
    from fastapi import HTTPException
    from app.config import settings
    from app.services import reviewer_auth
    from app.services import lab_jobs

    principals = {
        "team-a-operator": {"tenant_id": "team-a", "token": "a" * 40, "capabilities": ["api.mutate"]},
        "team-b-operator": {"tenant_id": "team-b", "token": "b" * 40, "capabilities": ["api.mutate"]},
    }
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(reviewer_auth, "_access_policy", lambda: (2, principals))
    client.app.dependency_overrides.pop(reviewer_auth.authenticated_reviewer, None)
    def busy(_path):
        raise HTTPException(429, "Isolated lab execution failed", headers={"Retry-After": "1"})
    monkeypatch.setattr(lab_jobs, "execute", busy)
    header_a = {"Authorization": "Bearer " + "a" * 40}
    header_b = {"Authorization": "Bearer " + "b" * 40}
    lab = client.get("/api/v1/labs", headers=header_a).json()[0]
    accepted = client.post(f"/api/v1/labs/{lab['repo_id']}/{lab['lab_id']}/run", headers=header_a)
    assert accepted.status_code == 202
    execution_id = accepted.json()["execution_id"]
    deadline = time.monotonic() + 3
    own = []
    while time.monotonic() < deadline:
        own = client.get("/api/v1/labs/runs", headers=header_a).json()
        attempt = next((item for item in own if item["execution_id"] == execution_id), None)
        if attempt and attempt["status"] in {"queued", "rejected"} and len(attempt["events"]) >= 3:
            break
        time.sleep(0.05)
    other = client.get("/api/v1/labs/runs", headers=header_b).json()
    assert len(own) == 1
    rejected_attempt = own[0]
    assert rejected_attempt["execution_id"] == execution_id
    assert rejected_attempt["status"] in {"queued", "rejected"}
    assert "worker was busy" in (rejected_attempt["reason"] or "").lower()
    assert [event["status"] for event in rejected_attempt["events"][:3]] == ["queued", "running", "queued"]
    assert not other
    rejected_id = accepted.json()["execution_id"]

    from app.db.models import LabExecutionEvent
    stale_id = "stale-running-attempt"
    with client.sessions() as db:
        db.add(LabExecutionEvent(
            id="stale-running-event", execution_id=stale_id, lab_id=lab["id"],
            tenant_id="team-a", created_by="team-a-operator", created_at="2000-01-01T00:00:00+00:00",
            status="running", reason=None,
        ))
        db.commit()
    own = client.get("/api/v1/labs/runs", headers=header_a).json()
    stale = next(item for item in own if item["execution_id"] == stale_id)
    assert stale["status"] == "interrupted"
    assert "stopped before recording" in stale["reason"]
    with client.sessions() as db:
        with pytest.raises(IntegrityError, match="append-only"):
            db.execute(
                text("UPDATE lab_execution_events SET status = 'completed' WHERE execution_id = :id"),
                {"id": rejected_id},
            )
            db.commit()


def test_lab_queue_reclaims_expired_lease_after_worker_restart(client, monkeypatch):
    from datetime import datetime, timezone
    from app.db.models import LabExecutionEvent, LabExecutionJobRecord
    from app.services import lab_jobs, reviewer_auth

    monkeypatch.setattr(lab_jobs, "execute", lambda _path: {"metrics": {"recovered": 1}, "takeaway": "fixture"})
    lab = client.get("/api/v1/labs").json()[0]
    now = time.time()
    created = datetime.fromtimestamp(now - 2, timezone.utc).isoformat()
    with client.sessions() as db:
        db.add(LabExecutionJobRecord(
            id="expired-lab-lease", lab_id=lab["id"], tenant_id=reviewer_auth.atlas_principal_tenant("ci-reviewer"),
            created_by="ci-reviewer", created_at=created, status="running", attempts=1,
            available_at=now - 5, lease_expires_at=now - 1, lease_token="dead-worker-token",
            updated_at=now - 1, last_error=None,
        ))
        db.add(LabExecutionEvent(
            id="expired-lab-lease-running", execution_id="expired-lab-lease", lab_id=lab["id"],
            tenant_id=reviewer_auth.atlas_principal_tenant("ci-reviewer"), created_by="ci-reviewer",
            created_at=created, status="running", reason=None,
        ))
        db.commit()
    deadline = time.monotonic() + 3
    history = []
    while time.monotonic() < deadline:
        history = client.get("/api/v1/labs/runs").json()
        attempt = next((item for item in history if item["execution_id"] == "expired-lab-lease"), None)
        if attempt and attempt["status"] == "completed":
            break
        time.sleep(0.05)
    attempt = next(item for item in history if item["execution_id"] == "expired-lab-lease")
    assert attempt["status"] == "completed"
    assert [event["status"] for event in attempt["events"]] == ["running", "running", "completed"]
    assert "previous execution outcome is unknown" in attempt["events"][1]["reason"]
    assert "replayed at least once" in attempt["events"][1]["reason"]
    with client.sessions() as db:
        job = db.get(LabExecutionJobRecord, "expired-lab-lease")
        assert job.status == "completed"
        assert job.attempts == 2
        assert job.last_failure_class == "backend_lost_during_execution"
        assert job.recovery_state == "resolved_after_retry"


def test_lab_queue_rejects_new_work_at_tenant_capacity(client):
    from app.db.models import LabExecutionJobRecord
    from app.services.lab_jobs import MAX_QUEUE_PER_TENANT
    from app.services.reviewer_auth import atlas_principal_tenant

    lab = client.get("/api/v1/labs").json()[0]
    tenant = atlas_principal_tenant("ci-reviewer")
    now = time.time()
    with client.sessions() as db:
        for index in range(MAX_QUEUE_PER_TENANT):
            db.add(LabExecutionJobRecord(
                id=f"queued-capacity-{index}", lab_id=lab["id"], tenant_id=tenant,
                created_by="ci-reviewer", created_at="2026-12-06T00:00:00+00:00",
                status="queued", attempts=0, available_at=now + 3600,
                lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
            ))
        db.commit()
    response = client.post(f"/api/v1/labs/{lab['repo_id']}/{lab['lab_id']}/run")
    assert response.status_code == 429
    assert response.headers["retry-after"] == "1"


def test_lab_queue_does_not_claim_while_a_valid_global_lease_is_active(client):
    from app.db.models import LabExecutionJobRecord
    from app.services import lab_jobs
    from app.services.reviewer_auth import atlas_principal_tenant

    lab = client.get("/api/v1/labs").json()[0]
    now = time.time()
    with client.sessions() as db:
        db.add(LabExecutionJobRecord(
            id="waiting-behind-global-lease", lab_id=lab["id"], tenant_id=atlas_principal_tenant("ci-reviewer"),
            created_by="ci-reviewer", created_at="2026-12-06T00:00:00+00:00",
            status="queued", attempts=0, available_at=now - 1,
            lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
        ))
        db.add(LabExecutionJobRecord(
            id="other-active-execution", lab_id=lab["id"],
            tenant_id="other-active-tenant", created_by="other-operator",
            created_at="2026-12-05T23:59:00+00:00", status="running", attempts=1,
            available_at=now - 100, lease_expires_at=now + 30, lease_token="active-token",
            updated_at=now - 1, last_error=None,
        ))
        db.commit()
    assert lab_jobs.process_one_lab_job(client.sessions) is False
    with client.sessions() as db:
        waiting = db.get(LabExecutionJobRecord, "waiting-behind-global-lease")
        assert waiting.status == "queued"


def test_lab_queue_rotates_tenants_and_keeps_fifo_within_each_tenant(client, monkeypatch):
    from app.db.models import LabExecutionJobRecord
    from app.services import lab_jobs

    # Keep the lifespan recovery coroutine idle so the test controls each claim.
    monkeypatch.setattr(lab_jobs, "process_one_lab_job", lambda *_args: False)
    lab = client.get("/api/v1/labs").json()[0]
    now = time.time()
    created = "2026-12-06T00:00:00+00:00"
    jobs = [
        ("fair-a-1", "tenant-a"), ("fair-a-2", "tenant-a"), ("fair-a-3", "tenant-a"),
        ("fair-b-1", "tenant-b"), ("fair-b-2", "tenant-b"),
    ]
    with client.sessions() as db:
        for index, (job_id, tenant) in enumerate(jobs):
            db.add(LabExecutionJobRecord(
                id=job_id, lab_id=lab["id"], tenant_id=tenant, created_by=f"{tenant}-operator",
                created_at=f"2026-12-06T00:00:{index:02d}+00:00", status="queued", attempts=0,
                available_at=now - 1, lease_expires_at=None, lease_token=None,
                updated_at=now, last_error=None,
            ))
        db.commit()

    order = []
    for _ in range(len(jobs)):
        claim = lab_jobs._claim_one(client.sessions)
        assert claim is not None
        order.append(claim["id"])
        assert lab_jobs._finish(client.sessions, claim, status="completed")
    assert order == ["fair-a-1", "fair-b-1", "fair-a-2", "fair-b-2", "fair-a-3"]


def test_lab_queue_claims_only_configured_parallel_capacity(client, monkeypatch):
    from app.config import settings
    from app.db.models import LabExecutionJobRecord
    from app.services import lab_jobs

    monkeypatch.setattr(settings, "lab_execution_concurrency_limit", 2)
    monkeypatch.setattr(lab_jobs, "process_one_lab_job", lambda *_args: False)
    lab = client.get("/api/v1/labs").json()[0]
    now = time.time()
    with client.sessions() as db:
        for index in range(3):
            db.add(LabExecutionJobRecord(
                id=f"parallel-capacity-{index}", lab_id=lab["id"], tenant_id=f"parallel-tenant-{index}",
                created_by=f"operator-{index}", created_at=f"2026-12-06T00:00:0{index}+00:00",
                status="queued", attempts=0, available_at=now - 1,
                lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
            ))
        db.commit()
    first = lab_jobs._claim_one(client.sessions)
    second = lab_jobs._claim_one(client.sessions)
    assert first is not None and second is not None
    assert first["id"] != second["id"]
    assert lab_jobs._claim_one(client.sessions) is None
    with client.sessions() as db:
        running_count = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
            LabExecutionJobRecord.status == "running",
            LabExecutionJobRecord.lease_expires_at > time.time(),
        ))
    assert running_count == 2


def test_lab_execution_renews_lease_until_slow_worker_finishes(tmp_path, seeded_db, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from app.config import settings
    from app.db.models import LabDefinition, LabExecutionEvent, LabExecutionJobRecord
    from app.services import lab_jobs

    path = tmp_path / "lease-heartbeat.db"
    shutil.copyfile(seeded_db, path)
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    maker = sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(settings, "lab_execution_concurrency_limit", 1)
    monkeypatch.setattr(lab_jobs, "LEASE_SECONDS", 1)
    monkeypatch.setattr(lab_jobs, "LEASE_HEARTBEAT_SECONDS", 0.1)
    entered = Event()
    release = Event()

    def slow_execute(_path):
        entered.set()
        assert release.wait(timeout=5)
        return {"metrics": {"heartbeat": 1}}

    monkeypatch.setattr(lab_jobs, "execute", slow_execute)
    try:
        with maker() as db:
            lab = db.scalar(select(LabDefinition).where(LabDefinition.repo_id == "frontier-signal-atlas"))
            now = time.time()
            created = "2026-12-06T00:00:00+00:00"
            db.add(LabExecutionJobRecord(
                id="heartbeat-lab-job", lab_id=lab.id, tenant_id="heartbeat-tenant",
                created_by="heartbeat-operator", created_at=created, status="queued", attempts=0,
                available_at=now - 1, lease_expires_at=None, lease_token=None,
                updated_at=now, last_error=None,
            ))
            db.add(LabExecutionEvent(
                id="heartbeat-lab-queued", execution_id="heartbeat-lab-job", lab_id=lab.id,
                tenant_id="heartbeat-tenant", created_by="heartbeat-operator",
                created_at=created, status="queued", reason=None,
            ))
            db.commit()

        with ThreadPoolExecutor(max_workers=1) as pool:
            execution = pool.submit(lab_jobs.process_one_lab_job, maker)
            assert entered.wait(timeout=5)
            time.sleep(1.25)
            with maker() as db:
                job = db.get(LabExecutionJobRecord, "heartbeat-lab-job")
                assert job.lease_expires_at > time.time() + 0.5
            assert lab_jobs._claim_one(maker) is None
            release.set()
            assert execution.result(timeout=5) is True
        with maker() as db:
            assert db.get(LabExecutionJobRecord, "heartbeat-lab-job").status == "completed"
    finally:
        release.set()
        engine.dispose()


def test_labs_history_keeps_a_renewed_stale_running_event_visible(client):
    from datetime import datetime, timedelta, timezone
    from app.db.models import LabExecutionEvent, LabExecutionJobRecord
    from app.services.reviewer_auth import atlas_principal_tenant

    lab = client.get("/api/v1/labs").json()[0]
    tenant_id = atlas_principal_tenant("ci-reviewer")
    started = datetime.now(timezone.utc) - timedelta(seconds=120)
    with client.sessions() as db:
        db.add(LabExecutionJobRecord(
            id="heartbeat-visible-job", lab_id=lab["id"], tenant_id=tenant_id,
            created_by="ci-reviewer", created_at=started.isoformat(), status="running",
            attempts=1, available_at=started.timestamp(), lease_expires_at=time.time() + 30,
            lease_token="live-heartbeat-token", updated_at=time.time(), last_error=None,
        ))
        db.add(LabExecutionEvent(
            id="heartbeat-visible-event", execution_id="heartbeat-visible-job", lab_id=lab["id"],
            tenant_id=tenant_id, created_by="ci-reviewer", created_at=started.isoformat(),
            status="running", reason=None,
        ))
        db.commit()
    history = client.get("/api/v1/labs/runs").json()
    attempt = next(item for item in history if item["execution_id"] == "heartbeat-visible-job")
    assert attempt["status"] == "running"


def test_lab_recovery_worker_runs_configured_consumers_concurrently(tmp_path, seeded_db, monkeypatch):
    from threading import Event, Lock
    from app.config import settings
    from app.db.models import LabDefinition, LabExecutionEvent, LabExecutionJobRecord
    from app.services import lab_jobs

    path = tmp_path / "multi-slot-worker.db"
    shutil.copyfile(seeded_db, path)
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    maker = sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(settings, "lab_execution_concurrency_limit", 2)
    both_started = Event()
    release = Event()
    counter_lock = Lock()
    current = 0
    maximum = 0

    def concurrent_execute(_path):
        nonlocal current, maximum
        with counter_lock:
            current += 1
            maximum = max(maximum, current)
            if current == 2:
                both_started.set()
        assert release.wait(timeout=5)
        with counter_lock:
            current -= 1
        return {"metrics": {"parallel": 1}}

    monkeypatch.setattr(lab_jobs, "execute", concurrent_execute)
    try:
        with maker() as db:
            lab = db.scalar(select(LabDefinition).where(LabDefinition.repo_id == "frontier-signal-atlas"))
            now = time.time()
            for index in range(3):
                job_id = f"multi-slot-job-{index}"
                tenant = f"multi-slot-tenant-{index}"
                created = f"2026-12-06T00:00:0{index}+00:00"
                db.add(LabExecutionJobRecord(
                    id=job_id, lab_id=lab.id, tenant_id=tenant, created_by="multi-slot-test",
                    created_at=created, status="queued", attempts=0, available_at=now - 1,
                    lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
                ))
                db.add(LabExecutionEvent(
                    id=f"{job_id}-queued", execution_id=job_id, lab_id=lab.id,
                    tenant_id=tenant, created_by="multi-slot-test", created_at=created,
                    status="queued", reason=None,
                ))
            db.commit()

        async def run_workers():
            stop_requested = asyncio.Event()
            worker = asyncio.create_task(lab_jobs.lab_recovery_worker(maker, stop_requested))
            try:
                assert await asyncio.to_thread(both_started.wait, 5)
                assert lab_jobs._claim_one(maker) is None
                release.set()
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    with maker() as db:
                        completed = db.scalar(select(func.count()).select_from(LabExecutionJobRecord).where(
                            LabExecutionJobRecord.id.in_([f"multi-slot-job-{index}" for index in range(3)]),
                            LabExecutionJobRecord.status == "completed",
                        ))
                    if completed == 3:
                        return
                    await asyncio.sleep(0.05)
                raise AssertionError("configured lab consumers did not drain the three-job fixture")
            finally:
                release.set()
                stop_requested.set()
                await worker

        asyncio.run(run_workers())
        assert maximum == 2
    finally:
        release.set()
        engine.dispose()


def test_lab_worker_shutdown_drain_finishes_active_job_without_claiming_next(tmp_path, seeded_db, monkeypatch):
    from datetime import datetime, timezone
    from threading import Event
    from app.db.models import LabExecutionEvent, LabExecutionJobRecord, LabExecutionQueueStateRecord
    from app.services import lab_jobs
    from app.config import settings
    from sqlalchemy import select
    from sqlalchemy.orm import sessionmaker
    from app.db.models import LabDefinition
    from app.db.migrations import upgrade_database
    from sqlalchemy import create_engine, func
    import asyncio
    import shutil

    engine_url = f"sqlite:///{tmp_path / 'shutdown-drain.db'}"
    source_path = str(seeded_db)
    shutil.copyfile(source_path, tmp_path / "shutdown-drain.db")
    engine = create_engine(engine_url, connect_args={"check_same_thread": False})
    upgrade_database(engine)
    maker = sessionmaker(engine, expire_on_commit=False)
    entered, release = Event(), Event()
    monkeypatch.setattr(settings, "lab_execution_concurrency_limit", 1)

    def slow_execute(_source):
        entered.set()
        assert release.wait(5)
        return {"metrics": {"drained": True}}

    monkeypatch.setattr(lab_jobs, "execute", slow_execute)
    try:
        with maker() as db:
            lab = db.scalar(select(LabDefinition).where(LabDefinition.repo_id == "frontier-signal-atlas"))
            now = time.time()
            for job_id, status in (("shutdown-running", "queued"), ("shutdown-next", "queued")):
                db.add(LabExecutionJobRecord(
                    id=job_id, lab_id=lab.id, tenant_id="shutdown-tenant", created_by="shutdown-test",
                    created_at=datetime.now(timezone.utc).isoformat(), status=status, attempts=0,
                    available_at=now - 1, lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
                ))
                db.add(LabExecutionEvent(
                    id=f"{job_id}-queued", execution_id=job_id, lab_id=lab.id,
                    tenant_id="shutdown-tenant", created_by="shutdown-test",
                    created_at=datetime.now(timezone.utc).isoformat(), status="queued", reason=None,
                ))
            db.commit()

        async def drain():
            stop_requested = asyncio.Event()
            worker = asyncio.create_task(lab_jobs.lab_recovery_worker(maker, stop_requested))
            assert await asyncio.to_thread(entered.wait, 5)
            lab_jobs.set_lab_queue_mode(maker, mode="draining", actor="__system_shutdown__")
            stop_requested.set()
            await asyncio.sleep(0.05)
            assert not worker.done(), "shutdown must wait for the in-flight sandbox thread"
            release.set()
            await asyncio.wait_for(worker, timeout=5)

        asyncio.run(drain())
        with maker() as db:
            first = db.get(LabExecutionJobRecord, "shutdown-running")
            second = db.get(LabExecutionJobRecord, "shutdown-next")
            assert first.status == "completed"
            assert second.status == "queued"
        lab_jobs.recover_shutdown_drain(maker)
        with maker() as db:
            state = db.get(LabExecutionQueueStateRecord, 1)
            assert state.drain_mode == "serving"
        lab_jobs.set_lab_queue_mode(maker, mode="draining", actor="manual-operator")
        lab_jobs.recover_shutdown_drain(maker)
        with maker() as db:
            state = db.get(LabExecutionQueueStateRecord, 1)
            assert state.drain_mode == "draining"
            assert state.drain_requested_by == "manual-operator"
    finally:
        release.set()
        engine.dispose()


def test_lab_queue_persists_rpc_outcome_uncertainty_and_attempt_limit(tmp_path, seeded_db, monkeypatch):
    from datetime import datetime, timezone
    from fastapi import HTTPException
    from app.config import settings
    from app.db.models import LabDefinition, LabExecutionEvent, LabExecutionJobRecord
    from app.db.migrations import upgrade_database
    from app.services import lab_jobs
    from sqlalchemy import create_engine, select
    from sqlalchemy.orm import sessionmaker

    database_path = tmp_path / "rpc-recovery.db"
    shutil.copyfile(seeded_db, database_path)
    engine = create_engine(f"sqlite:///{database_path}", connect_args={"check_same_thread": False})
    upgrade_database(engine)
    maker = sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(settings, "lab_execution_concurrency_limit", 1)
    monkeypatch.setattr(lab_jobs, "MAX_ATTEMPTS", 2)
    calls = 0

    def lose_then_complete(_source):
        nonlocal calls
        calls += 1
        if calls <= 3:
            raise HTTPException(
                503, "Lab worker response was lost; execution outcome is unknown",
                headers={"X-Lab-Recovery-Class": "worker_response_lost"},
            )
        return {"metrics": {"recovered": True}}

    monkeypatch.setattr(lab_jobs, "execute", lose_then_complete)
    try:
        with maker() as db:
            lab = db.scalar(select(LabDefinition).where(LabDefinition.repo_id == "frontier-signal-atlas"))
            now = time.time()
            for job_id, tenant in (("a-terminal-unknown", "a-terminal"), ("z-resolved-unknown", "z-resolved")):
                created = datetime.now(timezone.utc).isoformat()
                db.add(LabExecutionJobRecord(
                    id=job_id, lab_id=lab.id, tenant_id=tenant, created_by="rpc-recovery-test",
                    created_at=created, status="queued", attempts=0,
                    available_at=now - 1 if job_id == "a-terminal-unknown" else now + 3600,
                    lease_expires_at=None, lease_token=None, updated_at=now, last_error=None,
                ))
                db.add(LabExecutionEvent(
                    id=f"{job_id}-queued", execution_id=job_id, lab_id=lab.id, tenant_id=tenant,
                    created_by="rpc-recovery-test", created_at=created, status="queued", reason=None,
                ))
            db.commit()

        assert lab_jobs.process_one_lab_job(maker)
        with maker() as db:
            terminal = db.get(LabExecutionJobRecord, "a-terminal-unknown")
            assert terminal.status == "queued"
            assert terminal.last_failure_class == "worker_response_lost"
            assert terminal.recovery_state == "retry_scheduled_outcome_unknown"
            assert "previous sandbox may have completed" in terminal.last_error
            terminal.available_at = time.time() - 1
            db.commit()

        assert lab_jobs.process_one_lab_job(maker)
        with maker() as db:
            terminal = db.get(LabExecutionJobRecord, "a-terminal-unknown")
            assert terminal.status == "failed"
            assert terminal.attempts == 2
            assert terminal.recovery_state == "terminal_outcome_unknown"
            assert "stopped after 2 attempts" in terminal.last_error
            assert "inspect its history" in terminal.last_error
            db.get(LabExecutionJobRecord, "z-resolved-unknown").available_at = time.time() - 1
            db.commit()

        assert lab_jobs.process_one_lab_job(maker)
        with maker() as db:
            resolved = db.get(LabExecutionJobRecord, "z-resolved-unknown")
            assert resolved.status == "queued"
            assert resolved.recovery_state == "retry_scheduled_outcome_unknown"
            resolved.available_at = time.time() - 1
            db.commit()

        assert lab_jobs.process_one_lab_job(maker)
        with maker() as db:
            resolved = db.get(LabExecutionJobRecord, "z-resolved-unknown")
            assert resolved.status == "completed"
            assert resolved.recovery_state == "resolved_after_retry"
            assert resolved.last_failure_class == "worker_response_lost"
            events = list(db.scalars(
                select(LabExecutionEvent).where(LabExecutionEvent.execution_id == "z-resolved-unknown")
                .order_by(LabExecutionEvent.created_at, LabExecutionEvent.id)
            ))
            assert any("previous sandbox may have completed" in (event.reason or "") for event in events)
    finally:
        engine.dispose()


def test_lab_worker_has_resource_limits_and_no_provider_secret(tmp_path, monkeypatch):
    from fastapi import HTTPException
    from app.services import lab_runner

    source = tmp_path / "safe_fixture.py"
    source.write_text(
        "def simulate():\n"
        "    import ctypes\n"
        "    import errno\n"
        "    import os\n"
        "    import resource\n"
        "    import socket\n"
        "    from pathlib import Path\n"
        "    children = []\n"
        "    process_limit_enforced = False\n"
        "    for _ in range(40):\n"
        "        try:\n"
        "            child = os.fork()\n"
        "        except OSError as exc:\n"
        "            process_limit_enforced = exc.errno == errno.EAGAIN\n"
        "            break\n"
        "        if child == 0:\n"
        "            os._exit(0)\n"
        "        children.append(child)\n"
        "    for child in children:\n"
        "        os.waitpid(child, 0)\n"
        "    probe = socket.socket()\n"
        "    probe.settimeout(0.25)\n"
        "    try:\n"
        "        probe.connect(('1.1.1.1', 53))\n"
        "        network_isolated = False\n"
        "    except OSError:\n"
        "        network_isolated = True\n"
        "    finally:\n"
        "        probe.close()\n"
        "    class Header(ctypes.Structure):\n"
        "        _fields_ = [('version', ctypes.c_uint32), ('pid', ctypes.c_int)]\n"
        "    class Capability(ctypes.Structure):\n"
        "        _fields_ = [('effective', ctypes.c_uint32), ('permitted', ctypes.c_uint32), ('inheritable', ctypes.c_uint32)]\n"
        "    libc = ctypes.CDLL(None, use_errno=True)\n"
        "    header = Header(0x20080522, 0)\n"
        "    caps = (Capability * 2)()\n"
        "    assert libc.capget(ctypes.byref(header), ctypes.byref(caps)) == 0\n"
        "    capability_effective_set = f'{caps[0].effective | (caps[1].effective << 32):016x}'\n"
        "    capability_bounding = 0\n"
        "    for number in range(64):\n"
        "        present = libc.prctl(23, number, 0, 0, 0)\n"
        "        if present == 1:\n"
        "            capability_bounding |= 1 << number\n"
        "        elif present == -1 and ctypes.get_errno() == errno.EINVAL:\n"
        "            break\n"
        "        elif present == -1:\n"
        "            raise OSError(ctypes.get_errno(), 'PR_CAPBSET_READ')\n"
        "    capability_bounding_set = f'{capability_bounding:016x}'\n"
        "    no_new_privs = str(libc.prctl(39, 0, 0, 0, 0))\n"
        "    try:\n"
        "        Path('/usr/sandbox-write-probe').write_text('bad')\n"
        "        filesystem_read_only = False\n"
        "    except OSError:\n"
        "        filesystem_read_only = True\n"
        "    Path('scratch-write-probe').write_text('ok')\n"
        "    try:\n"
        "        Path('/tmp/outside-scratch-probe').write_text('bad')\n"
        "        only_scratch_writable = False\n"
        "    except OSError:\n"
        "        only_scratch_writable = True\n"
        "    return {'metrics': {'provider_secret': os.getenv('OPENAI_COMPAT_API_KEY'),\n"
        "        'worker_uid': os.getuid(),\n"
        "        'capability_bounding_set': capability_bounding_set,\n"
        "        'capability_effective_set': capability_effective_set,\n"
        "        'process_limit_enforced': process_limit_enforced,\n"
        "        'host_configuration_hidden': not Path('/etc/passwd').exists(),\n"
        "        'host_state_hidden': not Path('/var/lib').exists(),\n"
        "        'network_isolated': network_isolated,\n"
        "        'network_namespace_isolated': network_isolated,\n"
        "        'mount_namespace_isolated': not Path('/proc/self/status').exists(),\n"
        "        'no_new_privs': no_new_privs,\n"
        "        'worker_groups': os.getgroups(),\n"
        "        'filesystem_read_only': filesystem_read_only and bool(os.statvfs('/usr').f_flag & os.ST_RDONLY),\n"
        "        'only_scratch_writable': only_scratch_writable,\n"
        "        'process_limit': resource.getrlimit(resource.RLIMIT_NPROC),\n"
        "        'cpu_limit': resource.getrlimit(resource.RLIMIT_CPU),\n"
        "        'memory_limit': resource.getrlimit(resource.RLIMIT_AS),\n"
        "        'file_limit': resource.getrlimit(resource.RLIMIT_FSIZE),\n"
        "        'descriptor_limit': resource.getrlimit(resource.RLIMIT_NOFILE),\n"
        "        'core_limit': resource.getrlimit(resource.RLIMIT_CORE),\n"
        "        'workspace_source_hidden': not Path('/workspace/frontier-signal-atlas').exists(),\n"
        "        'home_hidden': not Path('/home/agent').exists()}}\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("OPENAI_COMPAT_API_KEY", "fixture-secret-must-not-cross")
    try:
        result = lab_runner.execute(source)
    except HTTPException as exc:
        if exc.status_code == 503 and exc.detail == "Isolated lab worker could not start":
            pytest.skip("host cannot launch bubblewrap namespaces; the Compose worker smoke checks the sandbox")
        raise
    assert result["metrics"]["provider_secret"] is None
    assert result["metrics"]["worker_uid"] == 65534
    assert all(group == 65534 for group in result["metrics"]["worker_groups"])
    assert result["metrics"]["capability_bounding_set"] == "0000000000000000"
    assert result["metrics"]["capability_effective_set"] == "0000000000000000"
    assert result["metrics"]["no_new_privs"] == "1"
    assert result["metrics"]["process_limit_enforced"] is True
    assert result["metrics"]["host_configuration_hidden"] is True
    assert result["metrics"]["host_state_hidden"] is True
    assert result["metrics"]["network_isolated"] is True
    assert result["metrics"]["network_namespace_isolated"] is True
    assert result["metrics"]["mount_namespace_isolated"] is True
    assert result["metrics"]["filesystem_read_only"] is True
    assert result["metrics"]["only_scratch_writable"] is True
    assert result["metrics"]["process_limit"] == [lab_runner.MAX_LAB_PROCESSES] * 2
    assert result["metrics"]["cpu_limit"] == [5, 6]
    assert result["metrics"]["memory_limit"] == [512 * 1024 * 1024] * 2
    assert result["metrics"]["file_limit"] == [16 * 1024 * 1024] * 2
    assert result["metrics"]["descriptor_limit"] == [64, 64]
    assert result["metrics"]["core_limit"] == [0, 0]
    assert result["metrics"]["workspace_source_hidden"] is True
    assert result["metrics"]["home_hidden"] is True


def test_lab_worker_fails_closed_without_bubblewrap(tmp_path, monkeypatch):
    from fastapi import HTTPException
    from app.services import lab_runner

    source = tmp_path / "fixture.py"
    source.write_text("def simulate(): return {'metrics': {}}\n", encoding="utf-8")
    monkeypatch.setattr(lab_runner.shutil, "which", lambda _: None)
    with pytest.raises(HTTPException) as error:
        lab_runner.execute(source)
    assert error.value.status_code == 503


def test_lab_worker_drops_uid_and_capabilities_before_lab_exec(tmp_path, monkeypatch):
    from app.services import lab_runner

    source = tmp_path / "fixture.py"
    source.write_text("def simulate(): return {'metrics': {}}\n", encoding="utf-8")
    monkeypatch.setattr(
        lab_runner.shutil,
        "which",
        lambda name: "/usr/bin/bwrap" if name == "bwrap" else None,
    )
    monkeypatch.setattr(lab_runner, "_python_runtime_mounts", lambda *_args: ())

    command = lab_runner._sandbox_command(source, str(tmp_path))

    assert "--unshare-user" in command
    assert command[command.index("--uid") + 1] == "65534"
    assert command[command.index("--gid") + 1] == "65534"
    assert "--proc" not in command
    assert command[command.index("--cap-drop") + 1] == "ALL"
    assert command[command.index("LD_LIBRARY_PATH") + 1].endswith("/lib:/opt/postgres-client/lib")
    assert "--disable-userns" not in command
    assert not any("setpriv" in item for item in command)
    launcher = command[command.index("-c") + 1]
    assert "os.setresuid" not in launcher
    assert "capset" not in launcher
    compile(launcher, "<sandbox-launcher>", "exec")


def test_lab_worker_reports_unavailable_sandbox_namespaces(tmp_path, monkeypatch, caplog):
    from fastapi import HTTPException
    from app.services import lab_runner

    source = tmp_path / "fixture.py"
    source.write_text("def simulate(): return {'metrics': {}}\n", encoding="utf-8")
    fake_bwrap = tmp_path / "bwrap"
    fake_bwrap.write_text("#!/bin/sh\necho 'namespace unavailable' >&2\nexit 1\n", encoding="utf-8")
    fake_bwrap.chmod(0o755)
    original_which = lab_runner.shutil.which
    monkeypatch.setattr(
        lab_runner.shutil,
        "which",
        lambda name: str(fake_bwrap) if name == "bwrap" else original_which(name),
    )
    with pytest.raises(HTTPException) as error:
        lab_runner.execute(source)
    assert error.value.status_code == 503
    assert "Bubblewrap lab worker failed before startup: namespace unavailable" in caplog.text
