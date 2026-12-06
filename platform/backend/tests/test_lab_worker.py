import httpx
import pytest
from threading import BoundedSemaphore, Event, Lock
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.config import settings
from app.lab_worker import _execution_slots, app


def test_worker_rejects_an_invalid_shared_credential(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "repos_root", tmp_path)
    monkeypatch.setattr(settings, "lab_worker_token", "worker-secret-for-test")
    response = TestClient(app).post(
        "/internal/run",
        json={"source_path": str(tmp_path / "repo" / "labs" / "test.py")},
        headers={"Authorization": "Bearer wrong"},
    )
    assert response.status_code == 401


def test_worker_health_reports_single_process_admission_state():
    response = TestClient(app).get("/internal/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok", "admission": "available", "active_executions": 0,
        "concurrency_limit": 1, "capacity_scope": "single_worker_process",
    }


def test_worker_rejects_sources_outside_read_only_lab_tree(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "repos_root", tmp_path)
    monkeypatch.setattr(settings, "lab_worker_token", "worker-secret-for-test")
    outside = tmp_path / "repo" / "secrets.py"
    outside.parent.mkdir()
    outside.write_text("def simulate(): return {}\n")
    response = TestClient(app).post(
        "/internal/run",
        json={"source_path": str(outside)},
        headers={"Authorization": "Bearer worker-secret-for-test"},
    )
    assert response.status_code == 404


def test_worker_runs_only_allowlisted_repository_labs(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    labs = repo / "labs"
    labs.mkdir(parents=True)
    source = labs / "fixture.py"
    source.write_text("def simulate(): return {'metrics': {'sample': 1}}\n")
    monkeypatch.setattr(settings, "repos_root", tmp_path)
    monkeypatch.setattr(settings, "lab_worker_token", "worker-secret-for-test")
    monkeypatch.setattr("app.lab_worker.execute", lambda path, max_wall_time_s: {
        "metrics": {"sample": 1}, "takeaway": None,
    })
    response = TestClient(app).post(
        "/internal/run",
        json={"source_path": str(source), "max_wall_time_s": 3},
        headers={"Authorization": "Bearer worker-secret-for-test"},
    )
    assert response.status_code == 200
    assert response.json()["metrics"] == {"sample": 1}


def test_worker_rejects_excess_concurrent_labs_with_retry_hint(tmp_path, monkeypatch):
    source = tmp_path / "repo" / "labs" / "fixture.py"
    source.parent.mkdir(parents=True)
    source.write_text("def simulate(): return {'metrics': {}}\n")
    monkeypatch.setattr(settings, "repos_root", tmp_path)
    monkeypatch.setattr(settings, "lab_worker_token", "worker-secret-for-test")
    monkeypatch.setattr("app.lab_worker.execute", lambda *args, **kwargs: pytest.fail("busy worker spawned a lab"))
    assert _execution_slots.acquire(blocking=False)
    try:
        response = TestClient(app).post(
            "/internal/run",
            json={"source_path": str(source)},
            headers={"Authorization": "Bearer worker-secret-for-test"},
        )
    finally:
        _execution_slots.release()
    assert response.status_code == 429
    assert response.headers["retry-after"] == "1"


def test_worker_releases_capacity_when_execution_raises(tmp_path, monkeypatch):
    source = tmp_path / "repo" / "labs" / "fixture.py"
    source.parent.mkdir(parents=True)
    source.write_text("def simulate(): return {'metrics': {}}\n")
    monkeypatch.setattr(settings, "repos_root", tmp_path)
    monkeypatch.setattr(settings, "lab_worker_token", "worker-secret-for-test")
    def raise_execution_error(*args, **kwargs):
        raise RuntimeError("fixture")

    monkeypatch.setattr("app.lab_worker.execute", raise_execution_error)
    response = TestClient(app, raise_server_exceptions=False).post(
        "/internal/run",
        json={"source_path": str(source)},
        headers={"Authorization": "Bearer worker-secret-for-test"},
    )
    assert response.status_code == 500
    assert _execution_slots.acquire(blocking=False)
    _execution_slots.release()


def test_worker_admits_configured_bounded_parallelism_and_reports_active_count(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from app import lab_worker

    source = tmp_path / "repo" / "labs" / "fixture.py"
    source.parent.mkdir(parents=True)
    source.write_text("def simulate(): return {'metrics': {}}\n")
    monkeypatch.setattr(settings, "repos_root", tmp_path)
    monkeypatch.setattr(settings, "lab_worker_token", "worker-secret-for-test")
    monkeypatch.setattr(lab_worker, "_execution_limit", 2)
    monkeypatch.setattr(lab_worker, "_execution_slots", BoundedSemaphore(2))
    monkeypatch.setattr(lab_worker, "_active_executions", 0)
    both_entered = Event()
    release = Event()
    entered_lock = Lock()
    entered_count = 0

    def slow_execute(*_args, **_kwargs):
        nonlocal entered_count
        with entered_lock:
            entered_count += 1
            if entered_count == 2:
                both_entered.set()
        assert release.wait(timeout=5)
        return {"metrics": {"fixture": 1}}

    monkeypatch.setattr(lab_worker, "execute", slow_execute)

    def run_once():
        return TestClient(app).post(
            "/internal/run", json={"source_path": str(source)},
            headers={"Authorization": "Bearer worker-secret-for-test"},
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(run_once)
        second = pool.submit(run_once)
        assert both_entered.wait(timeout=5)
        status = TestClient(app).get("/internal/health").json()
        assert status["active_executions"] == 2
        assert status["concurrency_limit"] == 2
        assert status["admission"] == "busy"
        third = run_once()
        assert third.status_code == 429
        release.set()
        assert first.result(timeout=5).status_code == 200
        assert second.result(timeout=5).status_code == 200


def test_backend_preserves_worker_capacity_retry_hint(tmp_path, monkeypatch):
    from app.services import lab_runner

    monkeypatch.setattr(settings, "lab_worker_url", "http://lab-worker:8001")
    monkeypatch.setattr(settings, "lab_worker_token", "worker-secret-for-test")
    request = httpx.Request("POST", "http://lab-worker:8001/internal/run")
    monkeypatch.setattr(
        lab_runner.httpx,
        "post",
        lambda *args, **kwargs: httpx.Response(429, headers={"Retry-After": "1"}, request=request),
    )
    with pytest.raises(HTTPException) as error:
        lab_runner.execute(tmp_path / "repo" / "labs" / "fixture.py")
    assert error.value.status_code == 429
    assert error.value.headers == {"Retry-After": "1"}
