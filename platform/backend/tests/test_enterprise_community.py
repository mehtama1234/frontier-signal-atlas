"""End-to-end API tests for Enterprise Control Plane & Community Review Portal."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app as main_app
from app.routers import community, enterprise


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "enterprise_community_test.db"
    monkeypatch.setenv("ENTERPRISE_COMMUNITY_DB_PATH", str(db_file))
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", True)

    # Lightweight FastAPI app mounting the exact routers under /api/v1
    # (also verify main_app registers both route prefixes cleanly).
    test_app = FastAPI()
    test_app.include_router(enterprise.router, prefix="/api/v1")
    test_app.include_router(community.router, prefix="/api/v1")
    return TestClient(test_app)


def test_main_app_registers_enterprise_and_community_routes():
    paths = set(main_app.openapi()["paths"].keys())
    assert "/api/v1/enterprise/orgs" in paths
    assert "/api/v1/enterprise/orgs/{org_id}/api-keys" in paths
    assert "/api/v1/enterprise/orgs/{org_id}/api-keys/{key_id}" in paths
    assert "/api/v1/enterprise/orgs/{org_id}/usage" in paths
    assert "/api/v1/enterprise/orgs/{org_id}/audit-bundle" in paths
    assert "/api/v1/community/disproofs" in paths
    assert "/api/v1/community/review-queue" in paths
    assert "/api/v1/community/review-queue/{item_id}/vote" in paths


def test_enterprise_org_lifecycle_keys_usage_and_signed_audit_bundle(
    client: TestClient, tmp_path: Path
):
    # 1. Create organization
    create_resp = client.post(
        "/api/v1/enterprise/orgs",
        json={
            "name": "Helios Systems Lab",
            "plan": "enterprise",
            "contact_email": "ops@helios.example.com",
        },
    )
    assert create_resp.status_code == 201
    org = create_resp.json()
    org_id = org["org_id"]
    assert org["slug"] == "helios-systems-lab"
    assert org["plan"] == "enterprise"
    assert org["monthly_quota"] == 5_000_000
    assert org["created_at"].endswith("Z")

    # List orgs includes created org
    list_resp = client.get("/api/v1/enterprise/orgs")
    assert list_resp.status_code == 200
    assert list_resp.json()["count"] == 1
    assert list_resp.json()["orgs"][0]["org_id"] == org_id

    # 2. Issue scoped API key — plaintext returned ONCE
    key_resp = client.post(
        f"/api/v1/enterprise/orgs/{org_id}/api-keys",
        json={"label": "CI Audit Exporter", "scopes": ["atlas:read", "audit:export"]},
    )
    assert key_resp.status_code == 201
    key_data = key_resp.json()
    key_id = key_data["key_id"]
    plaintext = key_data["api_key"]
    assert plaintext.startswith("fsa_live_")
    assert key_data["key_prefix"] == plaintext[:12]
    assert key_data["status"] == "active"

    # Verify DB stores ONLY SHA-256 hash + 12-char prefix, NEVER plaintext
    db_file = tmp_path / "enterprise_community_test.db"
    conn = sqlite3.connect(str(db_file))
    row = conn.execute(
        "SELECT key_prefix, key_hash FROM enterprise_api_keys WHERE key_id = ?", (key_id,)
    ).fetchone()
    conn.close()
    assert row is not None
    assert row[0] == plaintext[:12]
    assert row[1] == hashlib.sha256(plaintext.encode("utf-8")).hexdigest()
    assert plaintext not in row

    # List API keys NEVER exposes plaintext
    keys_list = client.get(f"/api/v1/enterprise/orgs/{org_id}/api-keys")
    assert keys_list.status_code == 200
    listed = keys_list.json()["api_keys"]
    assert len(listed) == 1
    assert "api_key" not in listed[0]
    assert plaintext not in json.dumps(listed)
    assert listed[0]["key_prefix"] == plaintext[:12]

    # 3. Usage metering & honest external gates
    usage_resp = client.get(f"/api/v1/enterprise/orgs/{org_id}/usage")
    assert usage_resp.status_code == 200
    usage = usage_resp.json()
    assert usage["monthly_quota"] == 5_000_000
    assert usage["requests_used"] == 1
    assert usage["remaining_quota"] == 4_999_999
    assert usage["active_key_count"] == 1
    assert len(usage["external_gates"]) == 3
    for gate in usage["external_gates"]:
        assert gate["status"] == "pending_external"
        assert gate["verified"] is False

    # 4. Revoke API key
    revoke_resp = client.delete(f"/api/v1/enterprise/orgs/{org_id}/api-keys/{key_id}")
    assert revoke_resp.status_code == 200
    revoked = revoke_resp.json()
    assert revoked["status"] == "revoked"
    assert revoked["revoked_at"] is not None

    usage_after = client.get(f"/api/v1/enterprise/orgs/{org_id}/usage").json()
    assert usage_after["active_key_count"] == 0

    # 5. Signed audit bundle SHA-256 verification
    bundle_resp = client.get(f"/api/v1/enterprise/orgs/{org_id}/audit-bundle")
    assert bundle_resp.status_code == 200
    bundle = bundle_resp.json()
    canonical = json.dumps(
        bundle["payload"], sort_keys=True, separators=(",", ":"), default=str
    ).encode("utf-8")
    expected_sha = hashlib.sha256(canonical).hexdigest()
    assert bundle["bundle_sha256"] == expected_sha
    assert plaintext not in json.dumps(bundle)
    assert bundle["payload"]["api_keys"][0]["key_hash_sha256"] == hashlib.sha256(
        plaintext.encode("utf-8")
    ).hexdigest()


def test_community_disproofs_review_queue_and_quorum_gating(client: TestClient):
    # 1. Submit two disproofs on different topics
    d1 = client.post(
        "/api/v1/community/disproofs",
        json={
            "topic_slug": "attention-memory-movement-wall",
            "title": "Decode latency flat under 2x context on SRAM-resident micro-model",
            "claim_challenged": "All decoder workloads are HBM-bandwidth bound at 8k context.",
            "disproof_observation": "When model weights and KV fit inside on-chip SRAM, doubling context from 4k to 8k keeps decode latency flat within 2%.",
            "source_url": "https://example.org/evidence/sram-micro-model-bench",
            "source_sha256": "a" * 64,
            "submitted_by": "researcher_ada",
        },
    )
    assert d1.status_code == 201
    d1_body = d1.json()
    assert d1_body["status"] == "queued_for_review"
    d1_id = d1_body["disproof_id"]

    d2 = client.post(
        "/api/v1/community/disproofs",
        json={
            "topic_slug": "agent-harness-skills-vs-mcp",
            "title": "Tool schema overhead measurement on 40-tool MCP server",
            "claim_challenged": "MCP tool manifests add negligible prompt tokens.",
            "disproof_observation": "Measured 11,400 prompt tokens before first user turn across 40 tools.",
            "source_url": "https://example.org/evidence/mcp-token-overhead",
            "source_sha256": "b" * 64,
            "submitted_by": "researcher_lin",
        },
    )
    assert d2.status_code == 201
    d2_id = d2.json()["disproof_id"]

    # 2. List & filter disproofs
    all_disproofs = client.get("/api/v1/community/disproofs").json()
    assert all_disproofs["count"] == 2
    filtered = client.get(
        "/api/v1/community/disproofs?topic_slug=attention-memory-movement-wall"
    ).json()
    assert filtered["count"] == 1
    assert filtered["disproofs"][0]["disproof_id"] == d1_id

    # 3. Review queue includes both submitted disproofs and seeded trends
    queue = client.get("/api/v1/community/review-queue").json()
    assert queue["quorum_required"] == 2
    assert queue["count"] >= 3
    q_d1 = next(i for i in queue["items"] if i["item_id"] == d1_id)
    assert q_d1["claims_allowed"] is False
    assert q_d1["votes"] == {"accept": 0, "revise": 0, "reject": 0}

    # 4. First accept vote — claims_allowed MUST remain False (quorum=2)
    v1 = client.post(
        f"/api/v1/community/review-queue/{d1_id}/vote",
        json={
            "reviewer_id": "reviewer_alpha",
            "decision": "accept",
            "rationale": "Boundary condition matches Layer 1 answer-changing condition.",
        },
    )
    assert v1.status_code == 200
    assert v1.json()["votes"]["accept"] == 1
    assert v1.json()["claims_allowed"] is False

    # 5. Duplicate vote by same reviewer MUST be rejected (409 Conflict)
    dup = client.post(
        f"/api/v1/community/review-queue/{d1_id}/vote",
        json={
            "reviewer_id": "reviewer_alpha",
            "decision": "accept",
            "rationale": "Attempting to double-count my own vote.",
        },
    )
    assert dup.status_code == 409

    # 6. Second distinct accept vote — claims_allowed flips to True (2 accepts, 0 rejects)
    v2 = client.post(
        f"/api/v1/community/review-queue/{d1_id}/vote",
        json={
            "reviewer_id": "reviewer_beta",
            "decision": "accept",
            "rationale": "Independently checked SRAM capacity math and source SHA-256.",
        },
    )
    assert v2.status_code == 200
    assert v2.json()["votes"]["accept"] == 2
    assert v2.json()["votes"]["reject"] == 0
    assert v2.json()["claims_allowed"] is True
    assert v2.json()["review_status"] == "accepted"

    # 7. Reject veto check on d2: even with 2 accepts, 1 reject keeps claims_allowed=False
    client.post(
        f"/api/v1/community/review-queue/{d2_id}/vote",
        json={"reviewer_id": "rev_1", "decision": "accept", "rationale": "Clear count."},
    )
    client.post(
        f"/api/v1/community/review-queue/{d2_id}/vote",
        json={"reviewer_id": "rev_2", "decision": "reject", "rationale": "Missing harness version."},
    )
    v3 = client.post(
        f"/api/v1/community/review-queue/{d2_id}/vote",
        json={"reviewer_id": "rev_3", "decision": "accept", "rationale": "Looks plausible."},
    )
    assert v3.status_code == 200
    assert v3.json()["votes"]["accept"] == 2
    assert v3.json()["votes"]["reject"] == 1
    assert v3.json()["claims_allowed"] is False
    assert v3.json()["review_status"] == "rejected"
