import json
import logging
from io import StringIO

from fastapi.testclient import TestClient

from app import main
from app.config import settings

EXPECTED_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def test_ready_endpoint_reports_database_ok_without_auth(client):
    with TestClient(main.app) as unauthenticated_client:
        response = unauthenticated_client.get("/api/v1/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ok"}
    for header, value in EXPECTED_SECURITY_HEADERS.items():
        assert response.headers.get(header) == value
    assert len(response.headers["X-Request-ID"]) == 36


def test_ready_endpoint_returns_503_on_database_error(client, monkeypatch):
    def broken_session():
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(main, "Session", broken_session)

    stream = StringIO()
    handler = logging.StreamHandler(stream)
    main.api_logger.addHandler(handler)
    try:
        response = client.get("/api/v1/ready", headers={"X-Request-Id": "probe-fail-001"})
    finally:
        main.api_logger.removeHandler(handler)

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready", "database": "error"}
    assert response.headers["X-Request-ID"] == "probe-fail-001"
    for header, value in EXPECTED_SECURITY_HEADERS.items():
        assert response.headers.get(header) == value

    log_entry = json.loads(stream.getvalue().strip())
    assert log_entry["event"] == "api_request"
    assert log_entry["request_id"] == "probe-fail-001"
    assert log_entry["status"] == 503
    assert log_entry["route"] == "/api/v1/ready"


def test_security_headers_present_on_health_and_rejected_mutations(client, monkeypatch):
    health_response = client.get("/api/v1/health")
    assert health_response.status_code == 200
    for header, value in EXPECTED_SECURITY_HEADERS.items():
        assert health_response.headers.get(header) == value

    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", json.dumps({"reviewer-1": "a" * 32}))
    with TestClient(main.app) as unauthenticated_client:
        denied_response = unauthenticated_client.post("/api/v1/labs/missing-repo/missing-lab/run")
    assert denied_response.status_code == 401
    for header, value in EXPECTED_SECURITY_HEADERS.items():
        assert denied_response.headers.get(header) == value
    assert len(denied_response.headers["X-Request-ID"]) == 36


def test_x_request_id_propagation_and_sanitization(client):
    incoming_id = "trace-2026:prod-01.abc"
    propagated = client.get("/api/v1/ready", headers={"X-Request-Id": incoming_id})
    assert propagated.status_code == 200
    assert propagated.headers["X-Request-ID"] == incoming_id

    generated = client.get("/api/v1/ready")
    assert generated.status_code == 200
    assert len(generated.headers["X-Request-ID"]) == 36

    invalid = client.get("/api/v1/ready", headers={"X-Request-Id": "bad id with spaces"})
    assert invalid.status_code == 200
    assert invalid.headers["X-Request-ID"] != "bad id with spaces"
    assert len(invalid.headers["X-Request-ID"]) == 36
