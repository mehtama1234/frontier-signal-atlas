from fastapi.testclient import TestClient

from app.main import app


def test_liveness_readiness_and_security_headers():
    with TestClient(app) as client:
        live = client.get("/api/v1/health/live")
        assert live.status_code == 200
        assert live.json() == {"status": "live"}
        assert live.headers.get("x-content-type-options") == "nosniff"
        assert live.headers.get("x-frame-options") == "DENY"
        assert live.headers.get("referrer-policy") == "strict-origin-when-cross-origin"
        assert live.headers.get("cache-control") == "no-store"

        ready = client.get("/api/v1/health/ready")
        assert ready.status_code == 200
        body = ready.json()
        assert body["status"] == "ready"
        assert body["database"] == "ok"


def test_prometheus_metrics_exposition():
    with TestClient(app) as client:
        client.get("/api/v1/health")
        resp = client.get("/api/v1/metrics")
        assert resp.status_code == 200
        text = resp.text
        assert "signal_desk_db_up 1" in text
        assert "signal_desk_lab_jobs_queued" in text
        assert "signal_desk_agent_runs_running" in text
        assert "signal_desk_http_requests_total{" in text
        assert 'route="/health"' in text
