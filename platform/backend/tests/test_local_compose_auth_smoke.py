"""The Compose auth smoke verifies principals and the tenant-scoped lab catalog."""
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


def test_compose_auth_smoke_checks_principals_and_catalog(monkeypatch):
    smoke = _load_smoke_script()
    credentials = {"local.admin": "admin-token", "local.reviewer": "reviewer-token"}
    principals = {
        name: {
            "token": token,
            "tenant_id": "local-dev",
            "capabilities": ["evidence.read", "operations.read"],
        }
        for name, token in credentials.items()
    }
    monkeypatch.setattr(smoke, "load_credentials", lambda _path: credentials)
    monkeypatch.setattr(smoke, "load_policy", lambda _path: principals)
    calls = []

    def request(url, token, *, method="GET", payload=None):
        calls.append((url, token, method, payload))
        if url.endswith("/reviewer/identity"):
            if token == "invalid-local-compose-token":
                return 401, None
            principal = next(key for key, value in credentials.items() if value == token)
            return 200, {
                "reviewer_id": principal,
                "tenant_id": principals[principal]["tenant_id"],
                "atlas_capabilities": sorted(principals[principal]["capabilities"]),
            }
        if url.endswith("/operations/summary"):
            return 200, {"evidence_class": "tenant_scoped_operational_snapshot"}
        if url.endswith("/labs") and method == "GET":
            return 200, [{"repo_id": "repo", "lab_id": "lab"}]
        raise AssertionError(f"unexpected smoke request: {method} {url}")

    monkeypatch.setattr(smoke, "request_json", request)
    smoke.verify("http://studio/api/v1", Path("unused.env"), Path("unused.credentials"))
    assert any(url.endswith("/labs") and method == "GET" for url, _, method, _ in calls)
    assert not any(method == "POST" for _, _, method, _ in calls)
