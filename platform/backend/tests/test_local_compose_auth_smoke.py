"""The Compose authentication smoke follows durable lab admission to completion."""
import importlib.util
from pathlib import Path
import sys


def _load_smoke_script():
    path = Path(__file__).resolve().parents[2] / "scripts" / "check_local_compose_auth.py"
    spec = importlib.util.spec_from_file_location("check_local_compose_auth", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_compose_auth_smoke_polls_durable_lab_result(monkeypatch):
    smoke = _load_smoke_script()
    credentials = {"local.admin": "admin-token", "local.reviewer": "reviewer-token"}
    principals = {
        name: {"token": token, "tenant_id": "local-dev"}
        for name, token in credentials.items()
    }
    monkeypatch.setattr(smoke, "load_credentials", lambda _path: credentials)
    monkeypatch.setattr(smoke, "load_policy", lambda _path: principals)
    monkeypatch.setattr(smoke.time, "sleep", lambda _seconds: None)
    calls = []
    polls = 0

    def request(url, token, *, method="GET", payload=None):
        nonlocal polls
        calls.append((url, token, method, payload))
        if url.endswith("/reviewer/identity"):
            if token == "invalid-local-compose-token":
                return 401, None
            return 200, {"reviewer_id": next(key for key, value in credentials.items() if value == token)}
        if url.endswith("/operations/summary"):
            return 200, {"evidence_class": "tenant_scoped_operational_snapshot"}
        if url.endswith("/labs") and method == "GET":
            return 200, [{"repo_id": "repo", "lab_id": "lab"}]
        if url.endswith("/labs/repo/lab/run"):
            return 202, {"execution_id": "execution-1", "status": "queued"}
        if url.endswith("/labs/runs"):
            polls += 1
            status = "running" if polls == 1 else "completed"
            run = {"execution_id": "execution-1", "status": status}
            if status == "completed":
                run["result"] = {"evidence_class": "deterministic_local_lab_simulation"}
            return 200, [run]
        raise AssertionError(f"unexpected smoke request: {method} {url}")

    monkeypatch.setattr(smoke, "request_json", request)
    smoke.verify("http://studio/api/v1", Path("unused.env"), Path("unused.credentials"))
    assert polls == 2
    assert any(url.endswith("/labs/repo/lab/run") and method == "POST" for url, _, method, _ in calls)
