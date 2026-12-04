import json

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
    assert response.json() == {"reviewer_id": "ci-reviewer"}


def test_studio_reviewer_identity_validates_real_bearer_token(client, monkeypatch):
    from app.services.reviewer_auth import authenticated_reviewer as dependency

    token = "a-real-test-reviewer-token-that-is-long-enough"
    client.app.dependency_overrides.pop(dependency, None)
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", json.dumps({"reviewer.alice": token}))
    response = client.get("/api/v1/reviewer/identity", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json() == {"reviewer_id": "reviewer.alice"}
