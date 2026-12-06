import argparse
import hashlib
import hmac
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

from app.db.seed_from_repos import seed_all

REPO_ROOT = Path(__file__).resolve().parents[3]


def _load_review_ledger_module():
    spec = importlib.util.spec_from_file_location(
        "review_ledger_cli", REPO_ROOT / "scripts" / "review_ledger.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _write_synthetic_theme_repo(root: Path) -> str:
    repo = root / "synthetic-ledger-repo"
    (repo / "analysis/survey").mkdir(parents=True)
    (repo / "labs").mkdir(parents=True)
    (repo / "mml").mkdir(parents=True)
    (repo / "analysis/survey/taxonomy.json").write_text(
        json.dumps(
            {
                "course_title": "Synthetic Ledger Repo",
                "source_type": "research",
                "themes": [
                    {
                        "slug": "synthetic-ledger-theme",
                        "title": "Synthetic Ledger Theme",
                        "fundamental_limit": "information",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (repo / "mml/synthetic-ledger-theme.json").write_text(
        json.dumps(
            {
                "id": "course_concept:synthetic-ledger-theme",
                "title": "Synthetic Ledger Theme",
                "review_status": "draft_awaiting_meaning_review",
                "claims_allowed": False,
            }
        ),
        encoding="utf-8",
    )
    return "synthetic-ledger-repo:synthetic-ledger-theme"


def _point_atlas_to_fixture(monkeypatch, repos_root: Path) -> None:
    from app.routers import atlas as atlas_router

    monkeypatch.setattr(atlas_router, "ROOT", repos_root)


def test_export_ledger_returns_deterministic_proposal_without_api_filesystem_writes(
    client, tmp_path, monkeypatch
):
    tracked_ledger = REPO_ROOT / "data" / "review-ledger.json"
    tracked_before = tracked_ledger.read_text(encoding="utf-8")

    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
    _point_atlas_to_fixture(monkeypatch, repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)

    for decision, reviewer, rationale, disproof in [
        ("accept", "alice", "Verified layer 1 and disproof test.", True),
        ("revise", "bob", "Sharpen analogy break point.", False),
        ("reject", "carol", "Source span does not support claim.", False),
    ]:
        res = client.post(
            "/api/v1/atlas/reviews",
            json={
                "theme_id": theme_id,
                "decision": decision,
                "reviewer": reviewer,
                "rationale": rationale,
                "disproof_verified": disproof,
            },
        )
        assert res.status_code == 200

    # Default call returns payload without mutating disk
    res_default = client.post("/api/v1/atlas/reviews/export-ledger")
    assert res_default.status_code == 200
    payload = res_default.json()
    assert client.post("/api/v1/atlas/reviews/export-ledger").json() == payload
    assert payload["version"] == "1.0"
    assert payload["policy"]["revisit_days"] == {
        "strong": 45,
        "partial": 14,
        "misconception": 3,
    }
    assert len(payload["entries"]) == 3
    assert [e["decision"] for e in payload["entries"]] == ["accept", "revise", "reject"]
    assert tracked_ledger.read_text(encoding="utf-8") == tracked_before

    # The API process never writes arbitrary paths, even when explicitly asked.
    res_missing_path = client.post(
        "/api/v1/atlas/reviews/export-ledger",
        json={"write_disk": True},
    )
    assert res_missing_path.status_code == 409

    # Supplying a path is also rejected to keep file writes in the local Git workflow.
    out_file = tmp_path / "exports" / "review-ledger.json"
    res_no_write = client.post(
        "/api/v1/atlas/reviews/export-ledger",
        json={"output_path": str(out_file), "write_disk": False},
    )
    assert res_no_write.status_code == 409
    assert not out_file.exists()

    # A local operator can materialize the returned proposal, then run the repository validator.
    assert res_default.status_code == 200
    res_write = client.post(
        "/api/v1/atlas/reviews/export-ledger",
        json={"output_path": str(out_file), "write_disk": True},
    )
    assert res_write.status_code == 409
    out_file.parent.mkdir(parents=True)
    out_file.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    assert json.loads(out_file.read_text(encoding="utf-8")) == payload
    assert tracked_ledger.read_text(encoding="utf-8") == tracked_before

    review_ledger_mod = _load_review_ledger_module()
    monkeypatch.setattr(review_ledger_mod, "LEDGER_PATH", out_file)
    assert review_ledger_mod.cmd_validate(argparse.Namespace()) == 0


def test_review_ledger_proposal_outbox_is_durable_and_idempotent(client, tmp_path, monkeypatch):
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
    _point_atlas_to_fixture(monkeypatch, repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)

    path = "/api/v1/atlas/reviews/proposals"
    assert client.post(path).status_code == 409
    tracked_ledger = REPO_ROOT / "data" / "review-ledger.json"
    tracked_before = tracked_ledger.read_text(encoding="utf-8")
    first_review = client.post("/api/v1/atlas/reviews", json={
        "theme_id": theme_id,
        "decision": "accept",
        "reviewer": "operator A",
        "rationale": "Evidence and disproof were inspected.",
        "disproof_verified": True,
    })
    assert first_review.status_code == 200

    created = client.post(path, json={"idempotency_key": "ledger-export-1"})
    assert client.post(path, json={"idempotency_key": " "}).status_code == 422
    assert created.status_code == 200
    proposal = created.json()
    assert proposal["status"] == "queued_for_local_pr"
    assert proposal["created_by"] == "ci-reviewer"
    assert len(proposal["record_sha256"]) == 64
    publisher_spec = importlib.util.spec_from_file_location(
        "review_ledger_publisher", REPO_ROOT / "scripts" / "publish_review_ledger_proposal.py"
    )
    publisher = importlib.util.module_from_spec(publisher_spec)
    assert publisher_spec.loader is not None
    publisher_spec.loader.exec_module(publisher)
    publisher.verify_proposal(proposal)
    expected_base = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, check=True,
        capture_output=True, text=True,
    ).stdout.strip()
    assert proposal["base_revision"] == expected_base
    assert proposal["source_review_ids"] == [first_review.json()["id"]]
    assert proposal["payload"] == client.post("/api/v1/atlas/reviews/export-ledger").json()
    assert proposal["payload_sha256"] == hashlib.sha256(
        json.dumps(proposal["payload"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()

    repeated = client.post(path, json={"idempotency_key": "ledger-export-1"}).json()
    assert repeated["id"] == proposal["id"]
    assert len(client.get(path).json()) == 1
    assert client.get(path + "/" + proposal["id"]).json() == proposal

    second_review = client.post("/api/v1/atlas/reviews", json={
        "theme_id": theme_id,
        "decision": "revise",
        "reviewer": "operator B",
        "rationale": "Added a counterexample to the review notes.",
    })
    assert second_review.status_code == 200
    assert client.post(path, json={"idempotency_key": "ledger-export-1"}).status_code == 409
    next_proposal = client.post(path).json()
    assert next_proposal["id"] != proposal["id"]
    assert len(client.get(path).json()) == 2
    assert tracked_ledger.read_text(encoding="utf-8") == tracked_before


def test_review_ledger_proposal_rejects_mutation_and_detects_tampering(client, tmp_path, monkeypatch):
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
    _point_atlas_to_fixture(monkeypatch, repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)
    client.post("/api/v1/atlas/reviews", json={
        "theme_id": theme_id,
        "decision": "accept",
        "reviewer": "operator",
        "rationale": "Test proposal integrity.",
        "disproof_verified": True,
    })
    proposal = client.post("/api/v1/atlas/reviews/proposals").json()

    from sqlalchemy import update
    from app.db.models import PublicationOutboxRecord
    with client.sessions() as db:
        record = db.get(PublicationOutboxRecord, proposal["id"])
        record.status = "published"
        try:
            db.commit()
        except ValueError as exc:
            assert "append-only" in str(exc)
            db.rollback()
        else:
            raise AssertionError("ORM update unexpectedly changed an append-only proposal")
        db.execute(update(PublicationOutboxRecord).where(PublicationOutboxRecord.id == proposal["id"]).values(status="published"))
        db.commit()
    assert client.get("/api/v1/atlas/reviews/proposals/" + proposal["id"]).status_code == 500


def test_publication_delivery_events_are_append_only_and_snapshot_pinned(client, tmp_path, monkeypatch):
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
    _point_atlas_to_fixture(monkeypatch, repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)
    client.post("/api/v1/atlas/reviews", json={
        "theme_id": theme_id,
        "decision": "accept",
        "reviewer": "operator",
        "rationale": "Publication event fixture.",
        "disproof_verified": True,
    })
    proposal = client.post("/api/v1/atlas/reviews/proposals").json()
    endpoint = f"/api/v1/atlas/publication/review_ledger/{proposal['id']}/events"
    report = {
        "report_key": "publisher-run-1",
        "snapshot_sha256": proposal["snapshot_sha256"],
        "base_revision": proposal["base_revision"],
        "status": "published",
        "branch": "proposals/review-ledger-test",
        "commit": "a" * 40,
        "changed_paths": ["data/review-ledger.json", "site/index.html"],
        "artifact_sha256": {
            "data/review-ledger.json": "b" * 64,
            "site/index.html": "c" * 64,
        },
        "pull_request_url": "https://github.com/mehtama1234/frontier-signal-atlas/pull/123",
        "ci_status": "pending",
        "ci_observed_at": "2026-12-04T03:00:00Z",
        "recorded_by": "untrusted-body-label",
    }
    created = client.post(endpoint, json=report)
    assert created.status_code == 200, created.text
    event = created.json()
    assert len(event["event_sha256"]) == 64
    assert event["event"]["observation"] == "operator_reported_publisher_result"
    assert event["recorded_by"] == "ci-reviewer"
    assert client.post(endpoint, json=report).json() == event
    assert client.get(f"/api/v1/atlas/publication/review_ledger/{proposal['id']}/events").json() == [event]

    changed_report = {**report, "ci_status": "success", "report_key": "publisher-run-1"}
    assert client.post(endpoint, json=changed_report).status_code == 409
    bad_base = {**report, "report_key": "publisher-run-2", "base_revision": "d" * 40}
    assert client.post(endpoint, json=bad_base).status_code == 409
    bad_paths = {**report, "report_key": "publisher-run-3", "changed_paths": ["../../secrets"]}
    assert client.post(endpoint, json=bad_paths).status_code == 422

    from app.db.models import PublicationDeliveryEventRecord
    from sqlalchemy import update
    with client.sessions() as db:
        row = db.get(PublicationDeliveryEventRecord, event["id"])
        row.recorded_by = "forged-orm-actor"
        try:
            db.commit()
        except ValueError as exc:
            assert "append-only" in str(exc)
            db.rollback()
        else:
            raise AssertionError("ORM update unexpectedly changed the append-only publication event")
        db.execute(
            update(PublicationDeliveryEventRecord)
            .where(PublicationDeliveryEventRecord.id == row.id)
            .values(event_json={"tampered": True}, recorded_by="forged-actor")
        )
        db.commit()
    assert client.get(f"/api/v1/atlas/publication/review_ledger/{proposal['id']}/events").status_code == 500


def test_signed_github_workflow_run_is_persisted_idempotently(client, tmp_path, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "github_webhook_secret", "webhook-test-secret")
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
    _point_atlas_to_fixture(monkeypatch, repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)
    client.post("/api/v1/atlas/reviews", json={
        "theme_id": theme_id,
        "decision": "accept",
        "reviewer": "operator",
        "rationale": "Signed CI webhook fixture.",
        "disproof_verified": True,
    })
    proposal = client.post("/api/v1/atlas/reviews/proposals").json()
    publication = {
        "report_key": "publisher-for-webhook-fixture",
        "snapshot_sha256": proposal["snapshot_sha256"],
        "base_revision": proposal["base_revision"],
        "status": "published",
        "branch": "proposals/review-ledger-fixture",
        "commit": "a" * 40,
        "changed_paths": ["data/review-ledger.json"],
        "artifact_sha256": {"data/review-ledger.json": "b" * 64},
        "pull_request_url": "https://github.com/mehtama1234/frontier-signal-atlas/pull/123",
        "ci_status": "not_observed",
    }
    endpoint = f"/api/v1/atlas/publication/review_ledger/{proposal['id']}/events"
    assert client.post(endpoint, json=publication).status_code == 200

    payload = {
        "repository": {"full_name": "mehtama1234/frontier-signal-atlas"},
        "workflow_run": {
            "id": 456789,
            "name": "Validate proposal",
            "event": "pull_request",
            "status": "completed",
            "conclusion": "success",
            "head_sha": "a" * 40,
            "updated_at": "2026-12-04T04:00:00Z",
            "html_url": "https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/456789",
            "head_repository": {"full_name": "mehtama1234/frontier-signal-atlas"},
            "pull_requests": [{
                "number": 123,
                "head": {"sha": "a" * 40},
                "base": {"repo": {"full_name": "mehtama1234/frontier-signal-atlas"}},
            }],
        },
    }
    raw_body = json.dumps(payload, separators=(",", ":")).encode()
    signature = "sha256=" + hmac.new(b"webhook-test-secret", raw_body, hashlib.sha256).hexdigest()
    delivery_id = "72d3162e-cc78-11e3-81ab-4c9367dc0958"
    headers = {
        "x-github-event": "workflow_run",
        "x-github-delivery": delivery_id,
        "x-hub-signature-256": signature,
    }
    webhook = "/api/v1/atlas/webhooks/github/workflow-run"
    response = client.post(webhook, content=raw_body, headers=headers)
    assert response.status_code == 202, response.text
    assert response.json()["recorded"] == 1
    events = client.get(endpoint).json()
    ci_event = events[-1]["event"]
    assert ci_event["observation"] == "github_hmac_authenticated_workflow_run"
    assert ci_event["ci_status"] == "success"
    assert ci_event["head_sha"] == "a" * 40

    duplicate = client.post(webhook, content=raw_body, headers=headers)
    assert duplicate.status_code == 202
    assert duplicate.json() == response.json()
    assert len(client.get(endpoint).json()) == 2

    from app.db.models import GitHubWorkflowDeliveryRecord
    with client.sessions() as db:
        receipt = db.get(GitHubWorkflowDeliveryRecord, delivery_id)
        assert receipt.status == "completed" and receipt.attempts == 1
        assert receipt.response_json == response.json()
        assert receipt.payload_sha256 == hashlib.sha256(raw_body).hexdigest()

    changed_payload = json.loads(raw_body)
    changed_payload["workflow_run"]["conclusion"] = "failure"
    changed_body = json.dumps(changed_payload, separators=(",", ":")).encode()
    changed_signature = "sha256=" + hmac.new(b"webhook-test-secret", changed_body, hashlib.sha256).hexdigest()
    reused_delivery = client.post(webhook, content=changed_body, headers={
        **headers, "x-hub-signature-256": changed_signature,
    })
    assert reused_delivery.status_code == 409

    # Leave a durable claim as if the process died after claiming but before
    # appending the CI event. A duplicate waits during the lease, then recovers.
    recovery_delivery_id = "72d3162e-cc78-11e3-81ab-4c9367dc0959"
    from app.routers.atlas import _claim_github_workflow_delivery, _finish_github_workflow_delivery
    with client.sessions() as db:
        claim, _, stale_claim_version = _claim_github_workflow_delivery(
            db, recovery_delivery_id, hashlib.sha256(raw_body).hexdigest(),
        )
        assert claim == "claimed"
    recovery_headers = {**headers, "x-github-delivery": recovery_delivery_id}
    waiting = client.post(webhook, content=raw_body, headers=recovery_headers)
    assert waiting.status_code == 503 and waiting.json()["processing"] is True
    assert waiting.headers["retry-after"] == "5"
    with client.sessions() as db:
        receipt = db.get(GitHubWorkflowDeliveryRecord, recovery_delivery_id)
        receipt.lease_expires_at = 0
        db.commit()
    recovered = client.post(webhook, content=raw_body, headers=recovery_headers)
    assert recovered.status_code == 202
    assert recovered.json()["recorded"] == 0
    with client.sessions() as db:
        receipt = db.get(GitHubWorkflowDeliveryRecord, recovery_delivery_id)
        assert receipt.status == "completed" and receipt.attempts == 2
        with pytest.raises(RuntimeError, match="lease was reclaimed"):
            _finish_github_workflow_delivery(
                db, recovery_delivery_id, stale_claim_version,
                status="completed", response_status=202, response_json={"stale": True},
            )
        assert db.get(GitHubWorkflowDeliveryRecord, recovery_delivery_id).response_json == recovered.json()
    assert len(client.get(endpoint).json()) == 2

    invalid_signature = client.post(webhook, content=raw_body, headers={
        **headers,
        "x-github-delivery": "72d3162e-cc78-11e3-81ab-4c9367dc0962",
        "x-hub-signature-256": "sha256=" + "0" * 64,
    })
    assert invalid_signature.status_code == 401
    with client.sessions() as db:
        assert db.get(GitHubWorkflowDeliveryRecord, "72d3162e-cc78-11e3-81ab-4c9367dc0962") is None

    mismatched_payload = json.loads(raw_body)
    mismatched_payload["workflow_run"]["head_sha"] = "c" * 40
    mismatched_body = json.dumps(mismatched_payload, separators=(",", ":")).encode()
    mismatched_signature = "sha256=" + hmac.new(b"webhook-test-secret", mismatched_body, hashlib.sha256).hexdigest()
    mismatched = client.post(webhook, content=mismatched_body, headers={
        **headers,
        "x-github-delivery": "72d3162e-cc78-11e3-81ab-4c9367dc0961",
        "x-hub-signature-256": mismatched_signature,
    })
    assert mismatched.status_code == 202
    assert mismatched.json()["recorded"] == 0


def test_github_delivery_claim_is_single_winner_under_concurrent_requests(client):
    from concurrent.futures import ThreadPoolExecutor
    import hashlib
    from app.routers.atlas import _claim_github_workflow_delivery

    delivery_id = "72d3162e-cc78-11e3-81ab-4c9367dc0960"
    digest = hashlib.sha256(b"synthetic authenticated delivery").hexdigest()

    def claim():
        with client.sessions() as db:
            return _claim_github_workflow_delivery(db, delivery_id, digest)[0]

    with ThreadPoolExecutor(max_workers=2) as pool:
        claims = list(pool.map(lambda _index: claim(), range(2)))
    assert sorted(claims) == ["claimed", "processing"]


def test_github_webhook_requires_configuration(client, monkeypatch):
    from app.config import settings

    webhook = "/api/v1/atlas/webhooks/github/workflow-run"
    monkeypatch.setattr(settings, "github_webhook_secret", None)
    assert client.post(webhook, content=b"{}", headers={"x-github-event": "workflow_run"}).status_code == 503


def test_published_v4_to_blind_session_and_cost_preview(client):
    base = "/api/v1/decisions/extraction"

    # 1. Direct helper endpoint starts a blinded Cascade v4 session in one call
    assert client.post(f"{base}/blind/cascade-v4").status_code == 422
    assert client.post(f"{base}/blind/cascade-v4", json={"reviewer": " "}).status_code == 422
    helper_res = client.post(
        f"{base}/blind/cascade-v4",
        json={"reviewer": "Cascade v4 helper reviewer"},
    )
    assert helper_res.status_code == 201
    helper_view = helper_res.json()
    assert helper_view["total"] == 60
    assert helper_view["completed"] == 0
    assert helper_view["run_id"]
    assert set(helper_view) == {
        "session_id",
        "completed",
        "total",
        "item",
        "question",
        "lines",
        "selection",
        "run_id",
    }

    # 2. Frontend two-step flow: POST /published-v4 -> POST /runs/{run_id}/blind
    pub_res = client.post(f"{base}/published-v4")
    assert pub_res.status_code == 200
    run_id = pub_res.json()["id"]
    assert run_id == helper_view["run_id"]

    view = client.post(
        f"{base}/runs/{run_id}/blind",
        json={"reviewer": "Cascade v4 timed reviewer"},
    ).json()
    sid = view["session_id"]
    assert view["total"] == 60

    while view.get("item"):
        view = client.post(
            f"{base}/blind/{sid}",
            json={
                "item": view["item"],
                "final_selection": view["selection"],
                "resolution": "accept",
                "verify_seconds": 1.5,
                "correct_seconds": 0,
                "escalate_seconds": 0,
            },
        ).json()

    assert view["completed"] == 60
    receipt = client.get(f"{base}/blind/{sid}/receipt").json()
    assert len(receipt["judgments"]) == 60

    cost_res = client.post(
        f"{base}/runs/{run_id}/cost-preview",
        json={
            "session_id": sid,
            "rate_source": "Fixture rates",
            "hourly_wage_usd": 30,
            "cpu_hour_usd": 2,
        },
    )
    assert cost_res.status_code == 200
    cost_data = cost_res.json()
    for policy_name in ("baseline", "candidate"):
        policy = cost_data["policies"][policy_name]
        assert policy["human_accepted_answerable"] > 0
        assert policy["cost_per_accepted_answerable"] is not None
        assert policy["cost_per_accepted_answerable"] > 0
