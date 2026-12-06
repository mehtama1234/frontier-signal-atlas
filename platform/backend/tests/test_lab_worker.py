from fastapi.testclient import TestClient

from app.config import settings
from app.lab_worker import app


def test_worker_rejects_an_invalid_shared_credential(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "repos_root", tmp_path)
    monkeypatch.setattr(settings, "lab_worker_token", "worker-secret-for-test")
    response = TestClient(app).post(
        "/internal/run",
        json={"source_path": str(tmp_path / "repo" / "labs" / "test.py")},
        headers={"Authorization": "Bearer wrong"},
    )
    assert response.status_code == 401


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
