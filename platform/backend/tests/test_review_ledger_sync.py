import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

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


def test_export_ledger_returns_deterministic_proposal_without_api_filesystem_writes(
    client, tmp_path, monkeypatch
):
    tracked_ledger = REPO_ROOT / "data" / "review-ledger.json"
    tracked_before = tracked_ledger.read_text(encoding="utf-8")

    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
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


def test_review_ledger_proposal_outbox_is_durable_and_idempotent(client, tmp_path):
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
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


def test_review_ledger_proposal_rejects_mutation_and_detects_tampering(client, tmp_path):
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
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


def test_publication_outbox_events_are_typed_signed_append_only_and_idempotent(client, agent_auth, monkeypatch, tmp_path):
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)
    review = client.post("/api/v1/atlas/reviews", json={
        "theme_id": theme_id,
        "decision": "accept",
        "reviewer": "operator",
        "rationale": "Test the proposal event history.",
        "disproof_verified": True,
    })
    assert review.status_code == 200
    path = "/api/v1/atlas/reviews/proposals"
    proposal = client.post(path).json()
    events_path = path + "/" + proposal["id"] + "/events"
    pr_url = "https://github.com/mehtama1234/frontier-signal-atlas/pull/123"
    publisher_spec = importlib.util.spec_from_file_location(
        "event_api_publisher", REPO_ROOT / "scripts" / "publish_review_ledger_proposal.py"
    )
    publisher = importlib.util.module_from_spec(publisher_spec)
    assert publisher_spec.loader is not None
    publisher_spec.loader.exec_module(publisher)
    result = {
        "published": True,
        "base_revision": proposal["base_revision"],
        "branch": "proposals/review-ledger-" + proposal["snapshot_sha256"][:12],
        "commit": "a" * 40,
        "changed_paths": ["data/review-ledger.json", "site/index.html"],
        "validation_checks": [
            {"name": "scripts/review_ledger.py validate", "conclusion": "success"},
            {"name": "scripts/trend_gate.py validate-all", "conclusion": "success"},
            {"name": "scripts/signal_cli.py validate", "conclusion": "success"},
            {"name": "scripts/bet_gate.py validate-all", "conclusion": "success"},
            {"name": "scripts/build_site.py", "conclusion": "success"},
            {"name": "scripts/validate_site.py", "conclusion": "success"},
        ],
        "pull_request_url": pr_url,
    }
    token = agent_auth()
    request_payload = {}

    class ApiResponse:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self):
            return json.dumps(self.body).encode()

    def post_to_test_api(request, timeout):
        assert timeout == 10
        request_payload.update(json.loads(request.data))
        response = client.post(events_path, json=request_payload,
                               headers={"Authorization": request.get_header("Authorization")})
        assert response.status_code == 200, response.text
        return ApiResponse(response.json())

    monkeypatch.setattr(publisher, "_open_atlas_api_request", post_to_test_api)
    published = publisher.record_publication_outcome(
        proposal, result, atlas_api="https://atlas.example.test", authorization=f"Bearer {token}",
    )
    assert publisher.record_publication_outcome(
        proposal, result, atlas_api="https://atlas.example.test", authorization=f"Bearer {token}",
    )["id"] == published["id"]
    assert published["event_type"] == "publication_reported"
    assert published["evidence_class"] == "operator_reported"
    assert published["actor_subject"] == "user:test-operator"
    assert published["actor_tenant_id"] == "tenant:test"
    assert len(published["event_sha256"]) == 64
    conflicting = {**request_payload, "commit": "b" * 40}
    assert client.post(events_path, json=conflicting).status_code == 409
    wrong_base = {**request_payload, "idempotency_key": "wrong-base", "base_revision": "c" * 40}
    assert client.post(events_path, json=wrong_base).status_code == 409
    unsafe_path = {**request_payload, "idempotency_key": "unsafe-path", "changed_paths": ["../private.txt"]}
    assert client.post(events_path, json=unsafe_path).status_code == 422
    non_pr_url = {**request_payload, "idempotency_key": "not-a-pr", "pull_request_url": "https://github.com/a/b/issues/123"}
    assert client.post(events_path, json=non_pr_url).status_code == 422
    incomplete_checks = {**request_payload, "idempotency_key": "incomplete-checks",
                         "validation_checks": request_payload["validation_checks"][:1]}
    assert client.post(events_path, json=incomplete_checks).status_code == 422
    unchanged_commit = {**request_payload, "idempotency_key": "unchanged-commit", "commit": proposal["base_revision"]}
    assert client.post(events_path, json=unchanged_commit).status_code == 422

    checks = {
        "event_type": "checks_observed",
        "idempotency_key": "checks-commit-a",
        "pull_request_url": pr_url,
        "head_sha": "a" * 40,
        "conclusion": "success",
        "checks": [{"name": "Atlas CI", "conclusion": "success", "url": "https://github.com/example/checks/1"}],
    }
    checked = client.post(events_path, json=checks)
    assert checked.status_code == 200, checked.text
    assert checked.json()["evidence_class"] == "operator_reported"
    assert client.post(events_path, json=checks).json()["id"] == checked.json()["id"]
    wrong_head = {**checks, "idempotency_key": "wrong-head", "head_sha": "d" * 40}
    assert client.post(events_path, json=wrong_head).status_code == 409
    mismatched_summary = {**checks, "idempotency_key": "mismatched-checks", "checks": [{"name": "Atlas CI", "conclusion": "failure"}]}
    assert client.post(events_path, json=mismatched_summary).status_code == 422
    hidden_failure = {**checks, "idempotency_key": "hidden-failure", "conclusion": "pending",
                      "checks": [{"name": "Atlas CI", "conclusion": "failure"},
                                 {"name": "Studio", "conclusion": "pending"}]}
    assert client.post(events_path, json=hidden_failure).status_code == 422

    from app.routers import atlas
    verified_inputs = {}

    def verified_github_snapshot(**kwargs):
        verified_inputs.update(kwargs)
        return {
            "source": "https://api.github.com",
            "pull_request_url": pr_url,
            "repository": "mehtama1234/frontier-signal-atlas",
            "pull_request_number": 123,
            "pull_request_state": "open",
            "base_ref": "main",
            "base_sha": proposal["base_revision"],
            "head_ref": "proposals/review-ledger-" + proposal["snapshot_sha256"][:12],
            "head_sha": "a" * 40,
            "conclusion": "success",
            "check_count": 1,
            "checks": [{"kind": "check_run", "name": "Atlas CI", "conclusion": "success"}],
            "checked_at": "2026-12-04T00:00:00+00:00",
        }

    monkeypatch.setattr(atlas, "fetch_verified_pull_request_checks", verified_github_snapshot)
    verification_request = {"event_type": "github_checks_verified", "idempotency_key": "verified-a"}
    verified = client.post(events_path, json=verification_request)
    assert verified.status_code == 200, verified.text
    github_event = verified.json()
    assert github_event["evidence_class"] == "github_api_verified"
    assert github_event["actor_subject"] == "user:test-operator"
    assert github_event["details"]["source"] == "https://api.github.com"
    assert github_event["details"]["head_sha"] == "a" * 40
    assert verified_inputs["expected_repository"] == "mehtama1234/frontier-signal-atlas"
    assert verified_inputs["expected_base_sha"] == proposal["base_revision"]
    assert verified_inputs["expected_head_sha"] == "a" * 40

    def unexpected_github_query(**_kwargs):
        raise AssertionError("idempotent replay queried GitHub")

    monkeypatch.setattr(atlas, "fetch_verified_pull_request_checks", unexpected_github_query)
    assert client.post(events_path, json=verification_request).json()["id"] == github_event["id"]

    history = client.get(events_path)
    assert history.status_code == 200
    assert {event["id"] for event in history.json()} == {published["id"], checked.json()["id"], github_event["id"]}
    no_scope = agent_auth(roles=["operator"], scopes=["atlas:meaning-review:read"])
    assert client.post(events_path, json=request_payload, headers={"Authorization": f"Bearer {no_scope}"}).status_code == 403
    assert client.get(events_path, headers={"Authorization": ""}).status_code == 401

    from sqlalchemy import update
    from app.db.models import PublicationOutboxEvent
    with client.sessions() as db:
        db.execute(update(PublicationOutboxEvent).where(
            PublicationOutboxEvent.id == published["id"],
        ).values(actor_subject="user:forged"))
        db.commit()
    assert client.get(events_path).status_code == 500


def test_published_v4_to_blind_session_and_cost_preview(client):
    base = "/api/v1/decisions/extraction"

    # 1. Direct helper endpoint starts a blinded Cascade v4 session in one call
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
