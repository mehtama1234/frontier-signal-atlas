import json
import logging
from io import StringIO

import pytest
from fastapi import HTTPException

from app.config import settings
from app.services.reviewer_auth import authenticated_reviewer


def test_reviewer_auth_fails_closed_without_credentials(monkeypatch):
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", None)
    with pytest.raises(HTTPException) as exc:
        authenticated_reviewer("Bearer " + "x" * 40)
    assert exc.value.status_code == 503


def test_reviewer_auth_maps_token_to_operator_identity(monkeypatch):
    token = "reviewer-secret-token-that-is-long-enough"
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", json.dumps({"operator.alice": token}))
    assert authenticated_reviewer("Bearer " + token) == "operator.alice"
    with pytest.raises(HTTPException) as exc:
        authenticated_reviewer("Bearer " + "z" * len(token))
    assert exc.value.status_code == 401


def test_versioned_atlas_policy_maps_principal_and_rejects_unknown_capability(monkeypatch):
    token = "atlas-reader-test-token-long-enough-for-policy"
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", None)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({
        "version": 1,
        "principals": {"workspace.reader": {"token": token, "capabilities": ["evidence.read"]}},
    }))
    assert authenticated_reviewer("Bearer " + token) == "workspace.reader"

    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({
        "version": 1,
        "principals": {"workspace.reader": {"token": token, "capabilities": ["admin.all"]}},
    }))
    with pytest.raises(HTTPException) as exc:
        authenticated_reviewer("Bearer " + token)
    assert exc.value.status_code == 503


def test_versioned_atlas_policy_rejects_duplicate_principal_tokens(monkeypatch):
    token = "duplicate-atlas-token-long-enough-for-policy"
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({
        "version": 1,
        "principals": {
            "workspace.reader": {"token": token, "capabilities": ["evidence.read"]},
            "workspace.reviewer": {"token": token, "capabilities": ["evidence.review"]},
        },
    }))
    with pytest.raises(HTTPException) as exc:
        authenticated_reviewer("Bearer " + token)
    assert exc.value.status_code == 503


def test_versioned_atlas_policy_rejects_boolean_schema_version(monkeypatch):
    token = "atlas-schema-version-token-long-enough-for-tests"
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({
        "version": True,
        "principals": {"workspace.reader": {"token": token, "capabilities": ["evidence.read"]}},
    }))
    with pytest.raises(HTTPException) as exc:
        authenticated_reviewer("Bearer " + token)
    assert exc.value.status_code == 503


def test_versioned_atlas_policy_rejects_non_ascii_bearer_tokens(monkeypatch):
    token = "é" * 40
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({
        "version": 1,
        "principals": {"workspace.reader": {"token": token, "capabilities": ["evidence.read"]}},
    }))
    with pytest.raises(HTTPException) as exc:
        authenticated_reviewer("Bearer " + token)
    assert exc.value.status_code == 503


def test_reviewer_auth_rejects_weak_or_duplicate_token_maps(monkeypatch):
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", '{"alice":"short"}')
    with pytest.raises(HTTPException) as exc:
        authenticated_reviewer(None)
    assert exc.value.status_code == 503


def test_consequential_review_route_fails_closed_without_auth_config(client, monkeypatch):
    from app.services.reviewer_auth import authenticated_reviewer as dependency

    client.app.dependency_overrides.pop(dependency, None)
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", None)
    response = client.post("/api/v1/atlas/reviews", json={})
    assert response.status_code == 503


def test_studio_reviewer_identity_endpoint_returns_mapped_id(client):
    response = client.get("/api/v1/reviewer/identity")
    assert response.status_code == 200
    assert response.json() == {
        "reviewer_id": "ci-reviewer",
        "tenant_id": "legacy",
        "atlas_capabilities": None,
    }


def test_studio_reviewer_identity_validates_real_bearer_token(client, monkeypatch):
    from app.services.reviewer_auth import authenticated_reviewer as dependency

    token = "a-real-test-reviewer-token-that-is-long-enough"
    client.app.dependency_overrides.pop(dependency, None)
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", json.dumps({"reviewer.alice": token}))
    response = client.get("/api/v1/reviewer/identity", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json() == {
        "reviewer_id": "reviewer.alice",
        "tenant_id": "legacy",
        "atlas_capabilities": None,
    }


def test_studio_reviewer_identity_exposes_tenant_and_atlas_capabilities(client, monkeypatch):
    from app.services.reviewer_auth import authenticated_reviewer as dependency

    token = "atlas-profile-token-long-enough-for-policy"
    client.app.dependency_overrides.pop(dependency, None)
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", None)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({
        "version": 2,
        "principals": {
            "workspace.curator": {
                "token": token,
                "tenant_id": "northstar_team",
                "capabilities": ["evidence.read", "evidence.review", "operations.read"],
            },
        },
    }))

    response = client.get("/api/v1/reviewer/identity", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json() == {
        "reviewer_id": "workspace.curator",
        "tenant_id": "northstar_team",
        "atlas_capabilities": ["evidence.read", "evidence.review", "operations.read"],
    }


def test_all_api_mutations_require_a_reviewer_credential(client, monkeypatch):
    token = "operator-token-for-protected-api-write-check"
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", json.dumps({"operator.alice": token}))
    path = "/api/v1/labs/missing-repo/missing-lab/run"

    missing = client.post(path)
    assert missing.status_code == 401
    accepted = client.post(path, headers={"Authorization": f"Bearer {token}"})
    assert accepted.status_code == 404


def test_legacy_reviewer_token_cannot_access_role_scoped_evidence_route(client, monkeypatch):
    token = "legacy-reviewer-token-long-enough-for-policy"
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", None)
    monkeypatch.setattr(settings, "reviewer_tokens_json", json.dumps({"legacy.reviewer": token}))
    response = client.get("/api/v1/atlas/hardware-evidence", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 503
    assert response.json()["detail"] == "Atlas capability authorization is not configured"


def test_signed_webhook_and_operator_cancel_keep_their_own_authentication(client, monkeypatch):
    from app.routers.agents import settings as agent_settings
    from app.routers.atlas import settings as atlas_settings

    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    token = "atlas-general-mutate-token-long-enough-for-policy"
    monkeypatch.setattr(settings, "reviewer_tokens_json", None)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({
        "version": 1,
        "principals": {"test.general-writer": {"token": token, "capabilities": ["api.mutate"]}},
    }))
    monkeypatch.setattr(agent_settings, "agentos_operator_token", None)
    monkeypatch.setattr(atlas_settings, "github_webhook_secret", None)

    headers = {"Authorization": f"Bearer {token}"}
    webhook = client.post("/api/v1/atlas/webhooks/github/workflow-run", json={}, headers=headers)
    assert webhook.status_code == 503
    assert webhook.json()["detail"] == "GitHub webhook ingestion is not configured"
    cancel = client.post("/api/v1/departments/runs/missing/cancel", headers=headers)
    assert cancel.status_code == 503
    assert cancel.json()["detail"] == "AgentOS operator cancellation is not configured"


def test_api_mutation_logs_request_id_actor_and_status_without_token(client):
    from app import main

    secret = "this-token-value-must-never-appear-in-logs"
    stream = StringIO()
    handler = logging.StreamHandler(stream)
    main.api_logger.addHandler(handler)
    try:
        response = client.post(
            "/api/v1/labs/missing-repo/missing-lab/run",
            headers={"Authorization": f"Bearer {secret}"},
        )
    finally:
        main.api_logger.removeHandler(handler)
    assert response.status_code == 404
    request_id = response.headers["X-Request-ID"]
    assert len(request_id) == 36
    log_message = stream.getvalue().strip()
    assert log_message
    entry = json.loads(log_message)
    assert entry["request_id"] == request_id
    assert entry["actor"] == "local-development-reviewer"
    assert entry["route"] == "/labs/{repo_id}/{lab_id}/run"
    assert entry["status"] == 404
    assert secret not in log_message
