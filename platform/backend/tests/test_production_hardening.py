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


def test_observability_path_normalization():
    from app.core.observability import normalize_path

    assert normalize_path("/api/v1/items/12345") == "/api/v1/items/:id"
    assert normalize_path("/api/v1/users/42/posts/999?limit=10") == "/api/v1/users/:id/posts/:id"
    assert (
        normalize_path("/api/v1/departments/runs/550e8400-e29b-41d4-a716-446655440000/replay")
        == "/api/v1/departments/runs/:id/replay"
    )
    assert (
        normalize_path("/api/v1/departments/runs/550E8400-E29B-41D4-A716-446655440000")
        == "/api/v1/departments/runs/:id"
    )
    assert normalize_path("/api/v1/blobs/0123456789abcdef/raw") == "/api/v1/blobs/:id/raw"
    assert (
        normalize_path("/api/v1/blobs/deadbeefcafebabe0123456789abcdef")
        == "/api/v1/blobs/:id"
    )
    # Short hex (<16 chars), version segments, slugs, templates, and root remain intact
    assert normalize_path("/api/v1/blobs/0123456789abcde") == "/api/v1/blobs/0123456789abcde"
    assert normalize_path("/api/v1/operations/local-kpis") == "/api/v1/operations/local-kpis"
    assert normalize_path("/atlas/trends/{slug}") == "/atlas/trends/{slug}"
    assert normalize_path("/health") == "/health"
    assert normalize_path("/") == "/"
    assert normalize_path("") == "/"


def test_observability_bounded_cardinality_overflow():
    from app.core.observability import (
        MAX_TRACKED_PATHS,
        OVERFLOW_PATH,
        record_request,
        render_prometheus,
        reset_metrics,
        tracked_path_count,
    )

    reset_metrics()
    try:
        for i in range(MAX_TRACKED_PATHS):
            tracked = record_request("GET", f"/api/v1/group-a{i}", 200, 1.5)
            assert tracked == f"/api/v1/group-a{i}"

        assert tracked_path_count() == MAX_TRACKED_PATHS

        # Additional distinct paths must overflow to /:other without growing tracked path groups
        for i in range(10):
            overflowed = record_request("GET", f"/api/v1/overflow-b{i}", 404, 2.0)
            assert overflowed == OVERFLOW_PATH

        assert tracked_path_count() == MAX_TRACKED_PATHS

        # Previously tracked paths continue to record under their own label
        assert record_request("GET", "/api/v1/group-a0", 200, 3.0) == "/api/v1/group-a0"

        text = render_prometheus(db_up=True)
        assert 'atlas_http_requests_total{method="GET",path="/:other",status="404"} 10' in text
        assert 'atlas_http_request_duration_ms_sum{method="GET",path="/:other"} 20.000' in text
        assert 'atlas_http_request_duration_ms_count{method="GET",path="/:other"} 10' in text
        assert 'atlas_http_requests_total{method="GET",path="/api/v1/group-a0",status="200"} 2' in text
        assert "/api/v1/overflow-b0" not in text
    finally:
        reset_metrics()


def test_prometheus_atlas_red_metrics_exposition_on_metrics_endpoint(client):
    from app.core.observability import reset_metrics

    reset_metrics()
    try:
        numeric_id = "987654321"
        uuid_token = "550e8400-e29b-41d4-a716-446655440000"
        hex_token = "abcdef0123456789abcdef0123456789"

        assert client.get("/api/v1/health").status_code == 200
        assert client.get("/api/v1/ready").status_code == 200
        assert client.get(f"/api/v1/missing-items/{numeric_id}").status_code == 404
        assert client.get(f"/api/v1/missing-items/{uuid_token}").status_code == 404
        assert client.get(f"/api/v1/missing-items/{hex_token}").status_code == 404

        resp = client.get("/api/v1/metrics")
        assert resp.status_code == 200
        assert "text/plain" in resp.headers.get("content-type", "")
        text = resp.text

        # Existing Signal-Desk metrics remain intact
        assert "signal_desk_db_up 1" in text
        assert 'signal_desk_http_requests_total{method="GET",route="/health",status="200"} 1' in text

        # Atlas HTTP RED metrics are exposed with normalized :id paths
        assert "# TYPE atlas_http_requests_total counter" in text
        assert "# TYPE atlas_http_request_duration_ms_sum counter" in text
        assert "# TYPE atlas_http_request_duration_ms_count counter" in text
        assert 'atlas_http_requests_total{method="GET",path="/health",status="200"} 1' in text
        assert 'atlas_http_requests_total{method="GET",path="/api/v1/ready",status="200"} 1' in text
        assert 'atlas_http_requests_total{method="GET",path="/api/v1/missing-items/:id",status="404"} 3' in text
        assert 'atlas_http_request_duration_ms_count{method="GET",path="/api/v1/missing-items/:id"} 3' in text
        assert 'atlas_http_request_duration_ms_sum{method="GET",path="/api/v1/missing-items/:id"} ' in text

        # Raw dynamic identifiers must never leak into Prometheus label values
        assert numeric_id not in text
        assert uuid_token not in text
        assert hex_token not in text
    finally:
        reset_metrics()

