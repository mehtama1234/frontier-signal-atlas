from copy import deepcopy
from uuid import uuid4

import pytest
from sqlalchemy import update

from app.routers.decisions import DecisionRun, DecisionRunReviewRecord

URL = "/api/v1/decisions/extraction"
SIGN = {
    "inspected_cases": ["cascade", "latency", "transfer", "abstain"],
    "reviewer": "Test reviewer",
    "action": "pilot",
    "rationale": "Keep contested briefs on deep reasoning.",
    "reopen_when": "A qualifier escapes review.",
}


def test_paired_replay_and_signoff(client):
    assert client.get(URL).json()["latest"] is None
    run = client.post(URL + "/runs", json={}).json()
    evidence = run["evidence"]
    assert evidence["summary"]["eligible"]
    assert evidence["summary"]["policies"]["candidate"]["accepted"] == 4
    assert evidence["summary"]["policies"]["baseline"]["per_accepted"] == pytest.approx(
        0.34
    )
    path = URL + "/runs/" + run["id"]
    assert (
        client.post(
            path + "/review", json={**SIGN, "vetoes": ["cascade:candidate"]}
        ).status_code
        == 422
    )
    assert (
        client.post(path + "/review", json={**SIGN, "inspected_cases": []}).status_code
        == 422
    )
    assert client.post(path + "/review", json=SIGN).status_code == 200
    assert client.post(path + "/review", json=SIGN).status_code == 409
    assert client.get(URL).json()["latest"]["review"]["reviewer"] == "ci-reviewer"
    unsafe = client.post(URL + "/runs", json={"scope": "all"}).json()
    assert not unsafe["evidence"]["summary"]["eligible"]
    assert client.get(path).json()["review"]["action"] == "pilot"
    path = URL + "/runs/" + unsafe["id"] + "/review"
    assert client.post(path, json=SIGN).status_code == 422
    assert client.post(path, json={**SIGN, "action": "reject"}).status_code == 200


def test_extraction_signoff_is_ledger_authoritative_and_append_only(client):
    run = client.post(URL + "/runs", json={}).json()
    path = URL + "/runs/" + run["id"]
    signed = client.post(path + "/review", json={**SIGN, "action": "hold"})
    assert signed.status_code == 200
    assert signed.json()["review"]["reviewer"] == "ci-reviewer"

    with client.sessions() as db:
        run_row = db.get(DecisionRun, run["id"])
        receipt = run_row.review_record
        assert receipt.tenant_id == "legacy"
        assert receipt.reviewed_by == "ci-reviewer"
        assert receipt.payload == run_row.review
        assert len(receipt.review_sha256) == 64
        receipt.payload = {**receipt.payload, "action": "reject"}
        with pytest.raises(ValueError, match="append-only"):
            db.flush()
        db.rollback()

        receipt = db.get(DecisionRunReviewRecord, receipt.id)
        db.delete(receipt)
        with pytest.raises(ValueError, match="append-only"):
            db.flush()
        db.rollback()

        run_row = db.get(DecisionRun, run["id"])
        run_row.review = {**run_row.review, "action": "reject"}
        with pytest.raises(ValueError, match="sign-off is immutable"):
            db.flush()
        db.rollback()

        db.execute(update(DecisionRun).where(DecisionRun.id == run["id"]).values(review={"action": "reject"}))
        db.commit()

    # The persisted JSON snapshot may be stale or corrupt; API consumers use the hashed ledger.
    assert client.get(path).json()["review"]["action"] == "hold"


def test_team_traces_charge_for_failed_outputs(client):
    rows = deepcopy(client.get(URL).json()["template"])
    rows[0]["cheap"]["citation"] = "other source"
    rows[0]["cheap"]["attempts"] = 2
    body = {
        "dataset": "reviewed cases v1",
        "baseline_model": "deep v1",
        "cheaper_model": "fast v2",
        "origin": "team",
        "cases": rows,
        "reviewer_hourly_usd": 0,
    }
    run = client.post(URL + "/runs", json=body).json()
    summary = run["evidence"]["summary"]
    assert not summary["eligible"]
    assert summary["policies"]["candidate"]["accepted"] == 3
    assert abs(summary["policies"]["candidate"]["spend"] - 0.21) < 1e-9
    assert (
        client.post(URL + "/runs", json={**body, "cases": rows[:2]}).status_code == 422
    )
    assert client.post(URL + "/runs", json={"origin": "team"}).status_code == 422


def test_decision_runs_and_outcomes_are_tenant_scoped(client, monkeypatch):
    from app.config import settings
    from app.services import reviewer_auth

    tenants = {
        "tenant-a-reviewer": {
            "tenant_id": "tenant-a", "token": "a" * 40,
            "capabilities": ["api.mutate", "agent.run"],
        },
        "tenant-a-independent-reviewer": {
            "tenant_id": "tenant-a", "token": "c" * 40,
            "capabilities": ["api.mutate", "agent.run"],
        },
        "tenant-b-reviewer": {
            "tenant_id": "tenant-b", "token": "b" * 40,
            "capabilities": ["api.mutate", "agent.run"],
        },
    }
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(reviewer_auth, "_access_policy", lambda: (2, tenants))
    client.app.dependency_overrides.pop(reviewer_auth.authenticated_reviewer, None)
    header_a = {"Authorization": "Bearer " + "a" * 40}
    header_peer = {"Authorization": "Bearer " + "c" * 40}
    header_b = {"Authorization": "Bearer " + "b" * 40}
    created = client.post(URL + "/runs", json={}, headers=header_a)
    assert created.status_code == 201, created.text
    run = created.json()
    assert run["id"]
    assert run["created_by"] == "tenant-a-reviewer"
    assert client.get(URL + "/runs/" + run["id"], headers=header_a).status_code == 200

    path = URL + "/runs/" + run["id"]
    assert client.get(path, headers=header_b).status_code == 404
    assert client.get(path + "/outcomes", headers=header_b).status_code == 404
    assert client.post(path + "/review", json={**SIGN, "action": "hold"}, headers=header_b).status_code == 404
    assert client.get(path + "/review-receipt", headers=header_b).status_code == 404
    assert client.post(path + "/cost-preview", json={
        "session_id": "other-tenant-session", "rate_source": "fixture",
    }, headers=header_b).status_code == 404
    assert client.post(path + "/blind", json={"reviewer": "tenant-b"}, headers=header_b).status_code == 404
    assert client.post(
        "/api/v1/departments/runs",
        json={"blueprint_id": "research-paper-to-mml", "decision_run_id": run["id"]},
        headers=header_b,
    ).status_code == 404
    assert client.post(
        f"/api/v1/departments/decisions/{run['id']}/outcomes/fake-opening/replan",
        headers=header_b,
    ).status_code == 404
    self_review = client.post(path + "/review", json={**SIGN, "action": "hold"}, headers=header_a)
    assert self_review.status_code == 403
    signed = client.post(path + "/review", json={**SIGN, "action": "hold"}, headers=header_peer)
    assert signed.status_code == 200
    with client.sessions() as db:
        review_record = db.query(DecisionRunReviewRecord).filter_by(run_id=run["id"]).one()
        assert review_record.tenant_id == "tenant-a"
        assert review_record.reviewed_by == "tenant-a-independent-reviewer"
    case_id = client.get(path, headers=header_a).json()["evidence"]["rows"][0]["id"]
    opening = {
        "sample_id": str(uuid4()), "environment": "shadow", "source": "opening",
        "observer": "tenant-a-reviewer", "audited": 1, "unsupported": 1,
        "condition_observed": True,
        "origin_observation": {"kind": "decision_case", "id": case_id},
        "additional_evidence_required": "Pin an independent source.", "note": "Tenant fixture.",
    }
    assert client.post(path + "/outcomes", json=opening, headers=header_a).json()["reopen"]
    pin_path = path + f"/outcomes/{opening['sample_id']}/evidence-pins"
    pin = {
        "evidence_id": str(uuid4()), "source_reference": "https://example.test/tenant-a",
        "source_revision": "rev-a", "locator": "line 3", "excerpt": "Tenant A source excerpt.",
        "independent_source_attested": True,
        "independence_attestation": "Tenant A reviewer attests this source is independent.",
    }
    saved_pin = client.post(pin_path, json=pin, headers=header_a)
    assert saved_pin.status_code == 201, saved_pin.text
    assert client.get(path + "/outcomes", headers=header_b).status_code == 404
    assert client.post(pin_path, json={**pin, "evidence_id": str(uuid4())}, headers=header_b).status_code == 404
    assert client.get(URL, headers=header_b).json()["history"] == []
