import hashlib
import json

from app.config import settings
from app.db.models import LabAuditReviewDecisionRecord, LabAuditReviewPacketRecord
from app.services.lab_audit_verifier import canonical_json
from app.services.reviewer_auth import authenticated_reviewer


def make_archive():
    event_body = {"event_id": "event-1", "status": "completed"}
    event = {**event_body, "event_sha256": hashlib.sha256(canonical_json(event_body)).hexdigest()}
    metrics = {"tokens_per_second": 12.4}
    entry_body = {"execution_id": "job-1", "tenant_id": "alpha", "events": [event],
                  "result": {"metrics": metrics, "metrics_sha256": hashlib.sha256(canonical_json(metrics)).hexdigest(),
                             "evidence_class": "deterministic_local_lab_simulation"},
                  "disposition": None}
    entry = {**entry_body, "entry_sha256": hashlib.sha256(canonical_json(entry_body)).hexdigest()}
    payload = {"format": "signal-desk-lab-audit-payload-v1", "schema_version": 1,
               "tenant_id": "alpha", "evidence_class": "deterministic_local_lab_simulation", "entries": [entry]}
    digest = lambda value: hashlib.sha256(canonical_json(value)).hexdigest()
    core = {"format": "signal-desk-lab-audit-manifest-v1", "digest_algorithm": "sha256",
            "canonicalization": "utf8-json-sort-keys-compact-v1", "payload_sha256": digest(payload),
            "entries_sha256": digest([entry]), "included_execution_count": 1, "total_tenant_execution_count": 1,
            "included_event_count": 1, "total_tenant_event_count": 1, "included_disposition_count": 0,
            "total_tenant_disposition_count": 0, "truncated": False, "execution_limit": 500}
    manifest = {**core, "manifest_sha256": digest(core)}
    return {"payload": payload, "manifest": manifest, "generated_at": "2026-12-06T00:00:00Z"}


def test_audit_packet_is_verified_tenant_scoped_and_requires_independent_append_only_review(client, monkeypatch):
    author_token = "audit-packet-author-token-long-0000000000000"
    reviewer_token = "audit-packet-reviewer-token-long-000000000000"
    beta_token = "audit-packet-beta-token-long-000000000000000"
    reader_token = "audit-packet-reader-token-long-0000000000000"
    policy = {"version": 2, "principals": {
        "author": {"token": author_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
        "independent": {"token": reviewer_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
        "beta": {"token": beta_token, "tenant_id": "beta", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
        "reader": {"token": reader_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.read"]},
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    client.app.dependency_overrides.pop(authenticated_reviewer, None)
    author = {"Authorization": f"Bearer {author_token}"}
    independent = {"Authorization": f"Bearer {reviewer_token}"}
    beta = {"Authorization": f"Bearer {beta_token}"}
    reader = {"Authorization": f"Bearer {reader_token}"}
    path = "/api/v1/operations/labs/audit-packets"
    archive = make_archive()

    invalid = json.loads(json.dumps(archive))
    invalid["payload"]["entries"][0]["result"]["metrics"]["tokens_per_second"] = 99
    assert client.post(path, headers=author, json={"archive": invalid}).status_code == 422

    created = client.post(path, headers=author, json={"archive": archive})
    assert created.status_code == 201, created.text
    packet = created.json()
    assert packet["report"]["valid"] is True
    assert packet["evidence_class"] == "deterministic_local_lab_simulation"
    packet_id = packet["id"]
    assert client.post(path, headers=author, json={"archive": archive}).json()["id"] == packet_id
    assert client.get(path, headers=beta).json() == []
    assert client.get(path, headers=reader).json()[0]["id"] == packet_id
    assert client.post(path, headers=reader, json={"archive": archive}).status_code == 403
    assert client.get(f"{path}/{packet_id}/archive", headers=beta).status_code == 404
    assert client.post(f"{path}/{packet_id}/review", headers=author,
                       json={"decision": "accept_for_internal_review", "rationale": "The packet looks suitable for internal review."}).status_code == 409

    archive_response = client.get(f"{path}/{packet_id}/archive", headers=independent)
    assert archive_response.status_code == 200
    assert json.loads(archive_response.text) == archive
    reviewed = client.post(f"{path}/{packet_id}/review", headers=independent,
                           json={"decision": "accept_for_internal_review", "rationale": "Digest chain and scope are acceptable for internal review."})
    assert reviewed.status_code == 200, reviewed.text
    assert reviewed.json()["latest_review"]["reviewer"] == "independent"
    assert reviewed.json()["latest_review"]["decision"] == "accept_for_internal_review"
    assert reviewed.json()["evidence_class"] == "deterministic_local_lab_simulation"
    assert any("does not promote" in text for text in reviewed.json()["limits"])

    with client.sessions() as db:
        stored = db.get(LabAuditReviewPacketRecord, packet_id)
        decision = db.query(LabAuditReviewDecisionRecord).filter_by(packet_id=packet_id).one()
        assert stored.uploaded_by == "author" and stored.tenant_id == "alpha"
        assert decision.reviewer == "independent" and decision.packet_sha256 == stored.archive_sha256
        stored.evidence_class = "measured_hardware"
        try:
            db.commit()
        except Exception:
            db.rollback()
        else:
            raise AssertionError("audit packet storage must be append-only")

