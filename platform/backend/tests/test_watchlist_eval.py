import json
import hashlib
import importlib.util
from pathlib import Path
import subprocess
import sys
import pytest

from app.config import settings
from app.db.seed_from_repos import seed_all
from app.db.models import (
    DepartmentRun,
    HardwareEvidenceBundleRecord,
    HardwareEvidenceCandidateLinkRecord,
    HardwareEvidenceReviewRecord,
    WatchlistAgentRunLinkRecord,
    WatchlistObservationRecord,
    WatchlistSignal,
    WatchlistStatusReviewRecord,
)
from app.routers.atlas import _watchlist_evidence_class
from app.services.reviewer_auth import authenticated_reviewer


def test_reserved_test_domains_keep_synthetic_evidence_class():
    assert _watchlist_evidence_class("https://example.test/report") == "synthetic"
    assert _watchlist_evidence_class("https://example.test./report") == "synthetic"
    assert _watchlist_evidence_class("https://example.com/report") == "operator_supplied"


def test_shared_watchlist_row_hides_other_tenants_private_provenance_links(client, monkeypatch):
    tokens = {
        "alpha": "watchlist-alpha-token-long-enough-000000000000",
        "beta": "watchlist-beta-token-long-enough-0000000000000",
    }
    policy = {"version": 2, "principals": {
        tenant: {"token": token, "tenant_id": tenant, "capabilities": ["candidate.read", "candidate.publish"]}
        for tenant, token in tokens.items()
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    client.app.dependency_overrides.pop(authenticated_reviewer, None)

    signal_id = "SHARED-LEGACY-WATCHLIST-SIGNAL"
    observation_id = "shared-legacy-watchlist-observation"
    bundle_id = "alpha-private-bundle"
    review_id = "alpha-private-review"
    mismatch_observation_id = "shared-mismatched-watchlist-observation"
    beta_bundle_id = "beta-private-bundle"
    beta_review_id = "beta-private-review"
    with client.sessions() as db:
        db.add(WatchlistSignal(
            id=signal_id, theme_slug="shared-fixture", kpi="fixture", baseline_dec_2026="unknown",
            bull_confirmation_2027="unknown", bear_disproof_2027="unknown", cadence="fixture",
        ))
        db.add(DepartmentRun(
            id="alpha-private-agent-run", tenant_id="alpha", name="private fixture",
            blueprint_id="fixture", status="completed", events=[],
        ))
        db.add(WatchlistObservationRecord(
            id=observation_id, tenant_id=None, signal_id=signal_id, proposed_status="watching",
            observed_value=1, unit="fixture", evidence="shared legacy observation", evaluator="legacy",
            source_url="https://example.test/shared", notes=None, evidence_class="synthetic",
        ))
        db.add(WatchlistObservationRecord(
            id=mismatch_observation_id, tenant_id=None, signal_id=signal_id, proposed_status="watching",
            observed_value=2, unit="fixture", evidence="shared legacy observation", evaluator="legacy",
            source_url="https://example.test/shared-mismatch", notes=None, evidence_class="synthetic",
        ))
        db.add(WatchlistAgentRunLinkRecord(
            observation_id=observation_id, agent_run_id="alpha-private-agent-run",
            agent_replay_run_id=None, meaning_review_id=None, source_sha256=None,
            execution_plan_sha256="1" * 64, decision_receipt_sha256="2" * 64,
            replay_input_sha256=None, replay_comparison_sha256=None, reviewer="alpha-reviewer",
        ))
        db.add(HardwareEvidenceBundleRecord(
            id=bundle_id, tenant_id="alpha", bundle_sha256="a" * 64, archive_sha256="b" * 64,
            verification_report_sha256="c" * 64, verification_report_json={"verification_status": "integrity_valid"}, evidence_class="unknown",
            host_attestation="unknown", uploaded_by="alpha-uploader", archive_bytes=b"fixture",
        ))
        db.add(HardwareEvidenceReviewRecord(
            id=review_id, tenant_id="alpha", bundle_id=bundle_id, bundle_sha256="a" * 64,
            verification_report_sha256="c" * 64, decision="accept", reviewer="alpha-reviewer",
            rationale="private fixture review",
        ))
        db.add(HardwareEvidenceCandidateLinkRecord(
            observation_id=observation_id, tenant_id="alpha", bundle_id=bundle_id,
            review_id=review_id, bundle_sha256="a" * 64, verification_report_sha256="c" * 64,
            evidence_class="synthetic", linked_by="alpha-reviewer", request_key="alpha-key",
            request_sha256="d" * 64,
        ))
        db.add(HardwareEvidenceBundleRecord(
            id=beta_bundle_id, tenant_id="beta", bundle_sha256="e" * 64, archive_sha256="f" * 64,
            verification_report_sha256="1" * 64, verification_report_json={}, evidence_class="unknown",
            host_attestation="unknown", uploaded_by="beta-uploader", archive_bytes=b"fixture",
        ))
        db.add(HardwareEvidenceReviewRecord(
            id=beta_review_id, tenant_id="beta", bundle_id=beta_bundle_id, bundle_sha256="e" * 64,
            verification_report_sha256="1" * 64, decision="accept", reviewer="beta-reviewer",
            rationale="private fixture review",
        ))
        db.add(HardwareEvidenceCandidateLinkRecord(
            observation_id=mismatch_observation_id, tenant_id="alpha", bundle_id=beta_bundle_id,
            review_id=beta_review_id, bundle_sha256="e" * 64, verification_report_sha256="1" * 64,
            evidence_class="unknown", linked_by="alpha-reviewer", request_key="alpha-mismatch-key",
            request_sha256="2" * 64,
        ))
        db.commit()

    def headers(tenant):
        return {"Authorization": f"Bearer {tokens[tenant]}"}

    shared_path = f"/api/v1/atlas/watchlist/{signal_id}/observations"
    alpha_rows = client.get(shared_path, headers=headers("alpha")).json()
    beta_rows = client.get(shared_path, headers=headers("beta")).json()
    for shared_id in (observation_id, mismatch_observation_id):
        alpha = next(row for row in alpha_rows if row["id"] == shared_id)
        beta = next(row for row in beta_rows if row["id"] == shared_id)
        assert beta["agentos_run_link"] is None
        assert beta["hardware_evidence_link"] is None
        assert "alpha-private-agent-run" not in json.dumps(beta)
        assert bundle_id not in json.dumps(beta)
        if shared_id == observation_id:
            assert alpha["agentos_run_link"]["agent_run_id"] == "alpha-private-agent-run"
            assert alpha["hardware_evidence_link"]["bundle_id"] == bundle_id
        else:
            # A mismatched link row also fails closed for its nominal owner.
            assert alpha["hardware_evidence_link"] is None

    recent_path = f"/api/v1/atlas/watchlist/observations?observation_id={observation_id}"
    alpha_recent = client.get(recent_path, headers=headers("alpha")).json()[0]
    beta_recent = client.get(recent_path, headers=headers("beta")).json()[0]
    assert alpha_recent["hardware_evidence_link"]["bundle_id"] == bundle_id
    assert beta_recent["agentos_run_link"] is None and beta_recent["hardware_evidence_link"] is None

    proposal_path = "/api/v1/atlas/watchlist/observations/proposals"
    beta_proposal_response = client.post(
        proposal_path, headers=headers("beta"), json={"observation_ids": [observation_id], "created_by": "spoofed"},
    )
    assert beta_proposal_response.status_code == 200, beta_proposal_response.text
    beta_proposal = beta_proposal_response.json()
    assert beta_proposal["created_by"] == "beta"
    beta_payload = beta_proposal["payload"]
    assert "alpha-private-agent-run" not in json.dumps(beta_payload)
    assert bundle_id not in json.dumps(beta_payload)
    assert beta_payload["entries"][0]["agentos_run_link"] is None
    assert beta_payload["entries"][0].get("hardware_evidence_link") is None

    alpha_proposal_response = client.post(
        proposal_path, headers=headers("alpha"), json={"observation_ids": [observation_id], "created_by": "spoofed"},
    )
    assert alpha_proposal_response.status_code == 200, alpha_proposal_response.text
    alpha_proposal = alpha_proposal_response.json()
    assert alpha_proposal["created_by"] == "alpha"
    alpha_entry = alpha_proposal["payload"]["entries"][0]
    assert alpha_entry["agentos_run_link"]["agent_run_id"] == "alpha-private-agent-run"
    assert alpha_entry["hardware_evidence_link"]["bundle_id"] == bundle_id

    publisher_path = Path(__file__).resolve().parents[3] / "scripts/publish_review_ledger_proposal.py"
    spec = importlib.util.spec_from_file_location("tenant_watchlist_publisher", publisher_path)
    publisher = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(publisher)
    publisher.verify_proposal(alpha_proposal)


def _write_synthetic_watchlist_repos(root: Path) -> None:
    repo_a = root / "synthetic-alpha-repo"
    (repo_a / "analysis/survey").mkdir(parents=True)
    (repo_a / "analysis/deep-audit").mkdir(parents=True)
    (repo_a / "labs").mkdir(parents=True)
    (repo_a / "mml").mkdir(parents=True)
    (repo_a / "analysis/survey/taxonomy.json").write_text(
        json.dumps(
            {
                "course_title": "Synthetic Alpha Repo",
                "source_type": "research",
                "themes": [{"slug": "synthetic-theme-1", "title": "Synthetic Theme 1"}],
            }
        ),
        encoding="utf-8",
    )
    (repo_a / "analysis/deep-audit/2027-falsifiable-watchlist.json").write_text(
        json.dumps(
            {
                "watchlist_version": "2027-signal-tracker.v1",
                "signals": [
                    {
                        "id": "TEST-SIG-01",
                        "theme": "synthetic-theme-1",
                        "kpi": "Synthetic throughput metric",
                        "baseline_dec_2026": "100 units/s",
                        "bull_confirmation_2027": ">= 200 units/s",
                        "bear_disproof_2027": "< 80 units/s",
                        "cadence": "Quarterly",
                    },
                    {
                        "id": "TEST-SIG-02",
                        "theme": "synthetic-theme-1",
                        "kpi": "Synthetic error rate",
                        "baseline_dec_2026": "5.0%",
                        "bull_confirmation_2027": "< 2.0%",
                        "bear_disproof_2027": "> 10.0%",
                        "cadence": "Monthly",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )

    repo_b = root / "synthetic-beta-repo"
    (repo_b / "analysis/survey").mkdir(parents=True)
    (repo_b / "labs").mkdir(parents=True)
    (repo_b / "mml").mkdir(parents=True)
    (repo_b / "analysis/survey/taxonomy.json").write_text(
        json.dumps(
            {
                "course_title": "Synthetic Beta Repo",
                "source_type": "course",
                "themes": [{"slug": "synthetic-theme-2", "title": "Synthetic Theme 2"}],
            }
        ),
        encoding="utf-8",
    )
    (repo_b / "watchlist.json").write_text(
        json.dumps(
            [
                {
                    "id": "TEST-SIG-03",
                    "theme_slug": "synthetic-theme-2",
                    "kpi": "Synthetic latency p99",
                    "baseline": "50ms",
                    "bull_confirmation": "< 25ms",
                    "bear_disproof": "> 100ms",
                    "cadence": "Weekly",
                }
            ]
        ),
        encoding="utf-8",
    )


def test_watchlist_seeding_and_evaluate(client, tmp_path):
    repos_root = tmp_path / "repos"
    _write_synthetic_watchlist_repos(repos_root)

    with client.sessions() as db:
        seed_all(db, repos_root)

    watchlist = {row["id"]: row for row in client.get("/api/v1/atlas/watchlist").json()}
    assert "TEST-SIG-01" in watchlist
    assert "TEST-SIG-02" in watchlist
    assert "TEST-SIG-03" in watchlist
    assert watchlist["TEST-SIG-01"]["status"] == "watch"
    assert watchlist["TEST-SIG-03"]["theme_slug"] == "synthetic-theme-2"

    # Evaluation records an operator-supplied candidate without promoting the signal.
    res_confirmed = client.post(
        "/api/v1/atlas/watchlist/evaluate",
        json={
            "signal_id": "TEST-SIG-01",
            "status": "confirmed",
            "observed_value": 240,
            "unit": "units/s",
            "evidence": "Q1 benchmark report exceeded >= 200 units/s threshold",
            "evaluator": "atlas-ci",
            "source_url": "https://example.test/benchmark/q1",
        },
    )
    assert res_confirmed.status_code == 200
    body_confirmed = res_confirmed.json()
    assert body_confirmed["status"] == "watch"
    assert body_confirmed["evaluation"]["previous_status"] == "watch"
    assert body_confirmed["evaluation"]["proposed_status"] == "confirmed"
    assert body_confirmed["evaluation"]["review_status"] == "candidate_unverified"
    assert body_confirmed["evaluation"]["evidence_class"] == "synthetic"
    assert body_confirmed["evaluation"]["observed_metric"] == "240 units/s"
    assert "created_at" in body_confirmed["evaluation"]
    assert client.get("/api/v1/atlas/watchlist/TEST-SIG-01/observations").json()[0]["source_url"] == "https://example.test/benchmark/q1"
    assert client.get("/api/v1/atlas/watchlist/observations?signal_id=TEST-SIG-01").json()[0]["review_status"] == "candidate_unverified"

    changed = client.patch("/api/v1/atlas/watchlist/TEST-SIG-01", json={"status": "on_track"})
    assert changed.status_code == 200
    with client.sessions() as db:
        audit = db.query(WatchlistStatusReviewRecord).one()
        assert (audit.previous_status, audit.new_status, audit.reviewer) == ("watch", "on_track", "ci-reviewer")

    # Evaluate TEST-SIG-02 -> falsified
    res_falsified = client.post(
        "/api/v1/atlas/watchlist/evaluate",
        json={
            "signal_id": "TEST-SIG-02",
            "status": "falsified",
            "observed_value": 12.4,
            "unit": "%",
            "evidence": "Error rate rose above 10.0% bear threshold",
            "evaluator": "operator-2",
            "source_url": "https://example.test/error-report",
        },
    )
    assert res_falsified.status_code == 200
    body_falsified = res_falsified.json()
    assert body_falsified["status"] == "watch"
    assert body_falsified["evaluation"]["proposed_status"] == "falsified"
    assert body_falsified["evaluation"]["review_status"] == "candidate_unverified"

    # Evaluate TEST-SIG-03 -> watching / inconclusive, and invalid -> 422
    assert (
        client.post(
            "/api/v1/atlas/watchlist/evaluate",
            json={
                "signal_id": "TEST-SIG-03",
                "status": "inconclusive",
                "observed_value": 48,
                "unit": "ms",
                "evidence": "Within noise band",
                "evaluator": "operator-3",
                "source_url": "https://example.test/latency-report",
            },
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/atlas/watchlist/evaluate",
            json={
                "signal_id": "TEST-SIG-03",
                "status": "invalid_state",
            },
        ).status_code
        == 422
    )

    # Reseeding preserves signal state; observations remain separately available.
    with client.sessions() as db:
        seed_all(db, repos_root)
    after_reseed = {row["id"]: row for row in client.get("/api/v1/atlas/watchlist").json()}
    assert after_reseed["TEST-SIG-01"]["status"] == "on_track"
    assert after_reseed["TEST-SIG-02"]["status"] == "watch"
    assert after_reseed["TEST-SIG-03"]["status"] == "watch"
    assert client.patch("/api/v1/atlas/watchlist/TEST-SIG-01", json={"status": "bull_confirmed"}).status_code == 422


def test_watchlist_evaluate_unknown_signal_returns_404(client):
    res = client.post(
        "/api/v1/atlas/watchlist/evaluate",
        json={
            "signal_id": "UNKNOWN-SIG-999",
            "status": "confirmed",
            "observed_value": 1.0,
            "unit": "unit",
            "evidence": "Should not exist",
            "evaluator": "operator",
            "source_url": "https://example.test/missing",
        },
    )
    assert res.status_code == 404
    assert res.json()["detail"] == "Unknown signal"


def test_watchlist_observations_are_append_only(client, tmp_path):
    repos_root = tmp_path / "repos"
    _write_synthetic_watchlist_repos(repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)
    signal_id = client.get("/api/v1/atlas/watchlist").json()[0]["id"]
    response = client.post("/api/v1/atlas/watchlist/evaluate", json={
        "signal_id": signal_id,
        "status": "confirmed",
        "observed_value": 1.4,
        "unit": "units/s",
        "evidence": "Synthetic fixture observation",
        "evaluator": "test operator",
        "source_url": "https://example.test/fixture",
    })
    observation_id = response.json()["evaluation"]["id"]
    from app.db.models import WatchlistObservationRecord
    with client.sessions() as db:
        observation = db.get(WatchlistObservationRecord, observation_id)
        observation.review_status = "accepted"
        try:
            db.commit()
        except ValueError as exc:
            assert "append-only" in str(exc)
            db.rollback()
        else:
            raise AssertionError("ORM update unexpectedly changed an append-only observation")
    history = client.get(f"/api/v1/atlas/watchlist/{signal_id}/observations").json()
    assert history[0]["review_status"] == "candidate_unverified"


def test_watchlist_publication_proposal_is_idempotent_and_digest_only(client, tmp_path):
    repos_root = tmp_path / "repos"
    _write_synthetic_watchlist_repos(repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)

    signal_id = "TEST-SIG-01"
    private_evidence = "Synthetic report: measured 240 units/s."
    private_notes = "Private reviewer context must not enter the public proposal."
    evaluated = client.post("/api/v1/atlas/watchlist/evaluate", json={
        "signal_id": signal_id,
        "status": "confirmed",
        "observed_value": 240,
        "unit": "units/s",
        "evidence": private_evidence,
        "evaluator": "synthetic-operator",
        "source_url": "https://example.test/report",
        "notes": private_notes,
    })
    assert evaluated.status_code == 200
    observation_id = evaluated.json()["evaluation"]["id"]

    path = "/api/v1/atlas/watchlist/observations/proposals"
    created = client.post(path, json={
        "observation_ids": [observation_id],
        "idempotency_key": "watchlist-proposal-1",
        "created_by": "untrusted-body-label",
    })
    assert created.status_code == 200, created.text
    proposal = created.json()
    assert proposal["created_by"] == "ci-reviewer"
    assert proposal["artifact_type"] == "watchlist_observation_candidates"
    assert proposal["status"] == "queued_for_local_pr"
    assert proposal["source_observation_ids"] == [observation_id]
    entry = proposal["payload"]["entries"][0]
    assert entry["review_status"] == "candidate_for_human_review"
    assert entry["proposed_status"] == "confirmed"
    assert entry["evidence_sha256"] == hashlib.sha256(private_evidence.encode()).hexdigest()
    serialized = json.dumps(proposal["payload"])
    assert private_evidence not in serialized
    assert private_notes not in serialized
    assert "truth_status_changed" not in serialized
    assert client.get("/api/v1/atlas/watchlist").json()[0]["status"] == "watch"

    repeated = client.post(path, json={
        "observation_ids": [observation_id],
        "idempotency_key": "watchlist-proposal-1",
    })
    assert repeated.json() == proposal
    assert client.get(path).json() == [proposal]
    assert client.get(f"{path}/{proposal['id']}").json() == proposal
    assert client.post(path, json={"observation_ids": ["missing-observation"]}).status_code == 404
    assert client.post(path, json={"observation_ids": [observation_id, observation_id]}).status_code == 422
    other_eval = client.post("/api/v1/atlas/watchlist/evaluate", json={
        "signal_id": "TEST-SIG-02",
        "status": "falsified",
        "observed_value": 12.4,
        "unit": "%",
        "evidence": "Synthetic different evidence.",
        "evaluator": "synthetic-operator",
        "source_url": "https://example.test/other-report",
    })
    other_id = other_eval.json()["evaluation"]["id"]
    assert client.post(path, json={
        "observation_ids": [other_id],
        "idempotency_key": "watchlist-proposal-1",
    }).status_code == 409

    repo_root = Path(__file__).resolve().parents[3]
    publisher_path = repo_root / "scripts/publish_review_ledger_proposal.py"
    spec = importlib.util.spec_from_file_location("watchlist_pr_publisher", publisher_path)
    publisher = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(publisher)
    publisher.verify_proposal(proposal)
    forged = json.loads(json.dumps(proposal))
    forged_entry = forged["payload"]["entries"][0]
    forged_entry["source_url"] = "https://example.test./report"
    forged_entry["evidence_class"] = "operator_supplied"
    forged["payload_sha256"] = publisher.sha256(forged["payload"])
    forged["snapshot_sha256"] = publisher.sha256({
        "base_revision": forged["base_revision"],
        "observation_ids": forged["source_observation_ids"],
        "payload": forged["payload"],
    })
    forged_record = {
        "id": forged["id"],
        "request_key": forged["request_key"],
        "snapshot_sha256": forged["snapshot_sha256"],
        "payload_sha256": forged["payload_sha256"],
        "base_revision": forged["base_revision"],
        "observation_ids": forged["source_observation_ids"],
        "payload": forged["payload"],
        "status": forged["status"],
        "created_at": forged["created_at"],
    }
    if forged.get("tenant_id") is not None:
        forged_record["tenant_id"] = forged["tenant_id"]
    if forged.get("created_by") is not None:
        forged_record["created_by"] = forged["created_by"]
    forged["record_sha256"] = publisher.sha256(forged_record)
    with pytest.raises(ValueError, match="reserved .test sources must retain synthetic"):
        publisher.verify_proposal(forged)
    proposal_path = tmp_path / "watchlist-proposal.json"
    proposal_path.write_text(json.dumps(proposal), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(publisher_path), str(proposal_path), "--repo-root", str(repo_root)],
        cwd=repo_root,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    summary_start = result.stdout.rfind("{\n  \"proposal_id\"")
    summary = json.loads(result.stdout[summary_start:])
    assert summary["published"] is False
    assert "data/watchlist-observation-candidates.json" in summary["changed_paths"]
    assert "site/watchlist.html" in summary["changed_paths"]

    from sqlalchemy import update
    from app.db.models import WatchlistPublicationOutboxRecord
    with client.sessions() as db:
        stored = db.get(WatchlistPublicationOutboxRecord, proposal["id"])
        stored.status = "published"
        try:
            db.commit()
        except ValueError as exc:
            assert "append-only" in str(exc)
            db.rollback()
        else:
            raise AssertionError("ORM update unexpectedly changed the append-only proposal")
        db.execute(update(WatchlistPublicationOutboxRecord).where(
            WatchlistPublicationOutboxRecord.id == proposal["id"]
        ).values(status="published", created_by="tampered-actor"))
        db.commit()
    assert client.get(f"{path}/{proposal['id']}").status_code == 500


def test_watchlist_observation_without_agent_link_is_private_to_authenticated_tenant(client, monkeypatch):
    import json

    from app import main
    from app.config import settings
    from app.services.reviewer_auth import authenticated_reviewer
    from app.db.models import WatchlistObservationRecord, WatchlistSignal

    alpha_token = "watchlist-tenant-alpha-token-000000000000000000"
    beta_token = "watchlist-tenant-beta-token-0000000000000000000"
    viewer_token = "watchlist-tenant-viewer-token-0000000000000000000"
    capabilities = ["candidate.read", "candidate.publish", "candidate.author", "api.mutate"]
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({
        "version": 2,
        "principals": {
            "watchlist.alpha": {"token": alpha_token, "tenant_id": "tenant-alpha", "capabilities": capabilities},
            "watchlist.beta": {"token": beta_token, "tenant_id": "tenant-beta", "capabilities": capabilities},
            "watchlist.viewer": {"token": viewer_token, "tenant_id": "tenant-alpha", "capabilities": ["candidate.read"]},
        },
    }))
    main.app.dependency_overrides.pop(authenticated_reviewer, None)

    with client.sessions() as db:
        signal = db.query(WatchlistSignal).order_by(WatchlistSignal.id).first()
        if signal is None:
            signal = WatchlistSignal(
                id="TENANT-WATCHLIST-CI-SIGNAL", theme_slug="tenant-watchlist-ci",
                kpi="synthetic candidate metric", baseline_dec_2026="unknown",
                bull_confirmation_2027="reviewed value", bear_disproof_2027="failed check",
                cadence="per test", status="watch",
            )
            db.add(signal)
            db.commit()
        signal_id = signal.id
    alpha = {"Authorization": f"Bearer {alpha_token}"}
    beta = {"Authorization": f"Bearer {beta_token}"}
    view_only = {"Authorization": f"Bearer {viewer_token}"}
    assert client.post("/api/v1/atlas/watchlist/evaluate", headers=view_only, json={
        "signal_id": signal_id, "status": "confirmed", "observed_value": 2,
        "unit": "synthetic-units", "evidence": "Viewer cannot create observations.",
        "source_url": "https://example.test/view-only", "evaluator": "ignored-label",
    }).status_code == 403
    created = client.post("/api/v1/atlas/watchlist/evaluate", headers=alpha, json={
        "signal_id": signal_id,
        "status": "confirmed",
        "observed_value": 123.0,
        "unit": "synthetic-units",
        "evidence": "Synthetic tenant isolation fixture.",
        "source_url": "https://example.test/tenant-alpha",
        "evaluator": "caller-label-does-not-set-identity",
    })
    assert created.status_code == 200, created.text
    observation_id = created.json()["evaluation"]["id"]
    with client.sessions() as db:
        stored = db.get(WatchlistObservationRecord, observation_id)
        assert stored.tenant_id == "tenant-alpha"

    assert client.get("/api/v1/atlas/watchlist/observations", headers=alpha, params={
        "observation_id": observation_id,
    }).json()[0]["id"] == observation_id
    assert client.get("/api/v1/atlas/watchlist/observations", headers=beta, params={
        "observation_id": observation_id,
    }).json() == []
    assert client.get(f"/api/v1/atlas/watchlist/{signal_id}/observations", headers=beta).json() == []
    assert client.post("/api/v1/atlas/watchlist/observations/proposals", headers=beta, json={
        "observation_ids": [observation_id],
    }).status_code == 404
    own_proposal = client.post("/api/v1/atlas/watchlist/observations/proposals", headers=alpha, json={
        "observation_ids": [observation_id],
    })
    assert own_proposal.status_code == 200, own_proposal.text
    assert client.get(
        f"/api/v1/atlas/watchlist/observations/proposals/{own_proposal.json()['id']}", headers=beta,
    ).status_code == 404


def test_manual_watchlist_status_is_a_tenant_private_override(client, monkeypatch):
    from app import main
    from app.config import settings
    from app.db.models import WatchlistSignal
    from app.services.reviewer_auth import authenticated_reviewer

    tokens = {"reader_a": "watchlist-status-reader-a-token-long-enough",
              "status_a": "watchlist-status-writer-a-token-long-enough",
              "reader_b": "watchlist-status-reader-b-token-long-enough"}
    policy = {"version": 2, "principals": {
        "status.reader-a": {"token": tokens["reader_a"], "tenant_id": "tenant-a", "capabilities": ["candidate.read"]},
        "status.writer-a": {"token": tokens["status_a"], "tenant_id": "tenant-a", "capabilities": ["candidate.status.review"]},
        "status.reader-b": {"token": tokens["reader_b"], "tenant_id": "tenant-b", "capabilities": ["candidate.read"]},
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    client.app.dependency_overrides.pop(authenticated_reviewer, None)

    signal_id = "TENANT-STATUS-ISOLATION"
    with client.sessions() as db:
        if db.get(WatchlistSignal, signal_id) is None:
            db.add(WatchlistSignal(
                id=signal_id, theme_slug="tenant-status", kpi="synthetic status",
                baseline_dec_2026="unknown", bull_confirmation_2027="confirm",
                bear_disproof_2027="disprove", cadence="test", status="watch",
            ))
            db.commit()

    def headers(who):
        return {"Authorization": "Bearer " + tokens[who]}

    path = f"/api/v1/atlas/watchlist/{signal_id}"
    list_path = "/api/v1/atlas/watchlist"
    initial_a = next(row for row in client.get(list_path, headers=headers("reader_a")).json() if row["id"] == signal_id)
    initial_b = next(row for row in client.get(list_path, headers=headers("reader_b")).json() if row["id"] == signal_id)
    assert initial_a["status"] == initial_b["status"] == "watch"
    assert client.patch(path, headers=headers("reader_a"), json={"status": "on_track"}).status_code == 403

    changed = client.patch(path, headers=headers("status_a"), json={"status": "on_track"})
    assert changed.status_code == 200, changed.text
    assert changed.json()["status"] == "on_track"
    tenant_a = next(row for row in client.get(list_path, headers=headers("reader_a")).json() if row["id"] == signal_id)
    tenant_b = next(row for row in client.get(list_path, headers=headers("reader_b")).json() if row["id"] == signal_id)
    assert tenant_a["status"] == "on_track"
    assert tenant_b["status"] == "watch"

    with client.sessions() as db:
        signal = db.get(WatchlistSignal, signal_id)
        review = db.query(WatchlistStatusReviewRecord).filter_by(signal_id=signal_id).one()
        assert signal.status == "watch"
        assert (review.tenant_id, review.previous_status, review.new_status, review.reviewer) == (
            "tenant-a", "watch", "on_track", "status.writer-a",
        )
