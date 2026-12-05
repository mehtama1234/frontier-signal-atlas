import json
from pathlib import Path

import pytest

from app.db.seed_from_repos import seed_all
from app.db.models import MeaningReviewRecord, ThemeRecord
import app.routers.atlas as atlas_router


def _write_synthetic_theme_repo(root: Path) -> str:
    repo = root / "synthetic-review-repo"
    (repo / "analysis/survey").mkdir(parents=True)
    (repo / "labs").mkdir(parents=True)
    (repo / "mml").mkdir(parents=True)
    (repo / "analysis/survey/taxonomy.json").write_text(
        json.dumps(
            {
                "course_title": "Synthetic Review Repo",
                "source_type": "research",
                "themes": [
                    {
                        "slug": "synthetic-review-theme",
                        "title": "Synthetic Review Theme",
                        "fundamental_limit": "information",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (repo / "mml/synthetic-review-theme.json").write_text(
        json.dumps(
            {
                "id": "course_concept:synthetic-review-theme",
                "title": "Synthetic Review Theme",
                "review_status": "draft_awaiting_meaning_review",
                "claims_allowed": False,
                "layer_1_plain_answer": "Checking the exact label stops guessing early.",
                "familiar_situation": {
                    "what_analogy_does_not_preserve": "Physical cards do not share hidden weights."
                },
                "why_ladder": {
                    "what_changed": "Added explicit check before committing.",
                    "why_it_helps": "Removes unverified guesses before downstream steps.",
                    "why_that_matters": "Tightens the information boundary.",
                    "fundamental_limit": "information",
                    "simple_picture": "A pilot reading a checklist before takeoff.",
                    "disproof_test": "If unverified guesses pass at the same error rate, the check adds no value.",
                },
            }
        ),
        encoding="utf-8",
    )
    return "synthetic-review-repo:synthetic-review-theme"


def test_meaning_review_accept_revise_reject_and_list(client, tmp_path, monkeypatch):
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
    monkeypatch.setattr(atlas_router, "ROOT", repos_root)

    with client.sessions() as db:
        seed_all(db, repos_root)

    # Initial theme state has claims_allowed=False
    initial_theme = client.get(f"/api/v1/atlas/themes/{theme_id}").json()
    assert initial_theme["mml_json"]["claims_allowed"] is False
    assert initial_theme["mml_json"]["review_status"] == "draft_awaiting_meaning_review"

    # 1. Accept -> claims_allowed=True
    res_accept = client.post(
        "/api/v1/atlas/reviews",
        json={
            "theme_id": theme_id,
            "decision": "accept",
            "reviewer": "alice",
            "rationale": "Layer 1 plain answer and disproof test verified against source.",
            "disproof_verified": True,
        },
    )
    assert res_accept.status_code == 200
    body_accept = res_accept.json()
    assert body_accept["theme_id"] == theme_id
    assert body_accept["decision"] == "accept"
    assert body_accept["review_status"] == "accepted_after_meaning_review"
    assert body_accept["claims_allowed"] is True
    assert body_accept["disproof_verified"] is True

    ledger = body_accept["review_ledger_entry"]
    assert ledger["packet_id"] == "trend:synthetic-review-theme"
    assert ledger["decision"] == "accept"
    assert ledger["self_grade"] == "strong"
    assert "Layer 1 plain answer" in ledger["reviewer_note"]
    assert ledger["timestamp_utc"].endswith("Z")
    assert ledger["next_revisit_utc"].endswith("Z")

    # Simulate an old seeded snapshot overwriting review flags: the append-only
    # event remains authoritative for both reads and evidence authorization.
    with client.sessions() as db:
        theme_row = db.get(ThemeRecord, theme_id)
        theme_row.mml_json = {
            **theme_row.mml_json,
            "claims_allowed": False,
            "review_status": "draft_awaiting_meaning_review",
        }
        db.commit()
    theme_after_accept = client.get(f"/api/v1/atlas/themes/{theme_id}").json()
    assert theme_after_accept["mml_json"]["claims_allowed"] is True
    assert (
        theme_after_accept["mml_json"]["review_status"]
        == "accepted_after_meaning_review"
    )
    bundle_after_accept = client.get(f"/api/v1/atlas/contracts/evidence-bundles/{theme_id}").json()
    assert bundle_after_accept["claims"][0]["claims_allowed"] is True
    assert bundle_after_accept["claims"][0]["review_ref"] == body_accept["id"]

    # 2. Revise -> claims_allowed=False
    res_revise = client.post(
        "/api/v1/atlas/reviews",
        json={
            "theme_id": theme_id,
            "decision": "revise",
            "reviewer": "bob",
            "rationale": "Analogy break point needs sharper boundary condition.",
            "disproof_verified": False,
        },
    )
    assert res_revise.status_code == 200
    body_revise = res_revise.json()
    assert body_revise["decision"] == "revise"
    assert body_revise["review_status"] == "needs_revision"
    assert body_revise["claims_allowed"] is False
    assert body_revise["review_ledger_entry"]["self_grade"] == "partial"

    # A stale accepted cache also cannot override the newer revise event.
    with client.sessions() as db:
        theme_row = db.get(ThemeRecord, theme_id)
        theme_row.mml_json = {
            **theme_row.mml_json,
            "claims_allowed": True,
            "review_status": "accepted_after_meaning_review",
        }
        db.commit()
    theme_after_revise = client.get(f"/api/v1/atlas/themes/{theme_id}").json()
    assert theme_after_revise["mml_json"]["claims_allowed"] is False
    assert theme_after_revise["mml_json"]["review_status"] == "needs_revision"
    bundle_after_revise = client.get(f"/api/v1/atlas/contracts/evidence-bundles/{theme_id}").json()
    assert bundle_after_revise["claims"][0]["claims_allowed"] is False
    assert bundle_after_revise["claims"][0]["review_ref"] is None

    # 3. GET /api/v1/atlas/reviews returns persisted reviews
    res_list = client.get("/api/v1/atlas/reviews")
    assert res_list.status_code == 200
    reviews = res_list.json()
    assert len(reviews) == 2
    assert {r["decision"] for r in reviews} == {"accept", "revise"}
    assert all("review_ledger_entry" in r for r in reviews)

    # Historical decisions stay addressable and cannot be rewritten or removed.
    with client.sessions() as db:
        accepted = db.get(MeaningReviewRecord, body_accept["id"])
        accepted.rationale = "rewritten"
        with pytest.raises(ValueError, match="append-only"):
            db.commit()
        db.rollback()
        accepted = db.get(MeaningReviewRecord, body_accept["id"])
        db.delete(accepted)
        with pytest.raises(ValueError, match="append-only"):
            db.commit()
        db.rollback()


def test_meaning_review_unknown_theme_returns_404(client):
    res = client.post(
        "/api/v1/atlas/reviews",
        json={
            "theme_id": "nonexistent-repo:unknown-theme",
            "decision": "accept",
            "reviewer": "alice",
            "rationale": "Should not exist",
            "disproof_verified": True,
        },
    )
    assert res.status_code == 404
    assert res.json()["detail"] == "Unknown theme"


def test_meaning_reviews_and_proposals_are_tenant_scoped(client, tmp_path, monkeypatch):
    import json

    from app import main
    from app.config import settings
    from app.services.reviewer_auth import authenticated_reviewer

    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)
    monkeypatch.setattr(atlas_router, "ROOT", repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)

    principals = {}
    tokens = {}
    grants = ["api.mutate", "candidate.read", "candidate.author", "candidate.publish", "evidence.read"]
    for tenant in ("alpha", "beta"):
        actor = f"meaning.{tenant}"
        token = f"meaning-review-{tenant}-bearer-token-long-enough-000000"
        principals[actor] = {"token": token, "tenant_id": tenant, "capabilities": grants}
        tokens[tenant] = {"Authorization": f"Bearer {token}"}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", None)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({"version": 2, "principals": principals}))
    main.app.dependency_overrides.pop(authenticated_reviewer, None)

    reviews = {}
    for tenant, decision in (("alpha", "accept"), ("beta", "reject")):
        response = client.post("/api/v1/atlas/reviews", headers=tokens[tenant], json={
            "theme_id": theme_id, "decision": decision, "reviewer": "spoofed label",
            "rationale": f"{tenant} reviewed independently", "disproof_verified": decision == "accept",
        })
        assert response.status_code == 200, response.text
        reviews[tenant] = response.json()
        assert reviews[tenant]["created_by"] == f"meaning.{tenant}"
        assert reviews[tenant]["tenant_id"] == tenant

    for tenant in ("alpha", "beta"):
        visible = client.get("/api/v1/atlas/reviews", headers=tokens[tenant]).json()
        assert [row["id"] for row in visible] == [reviews[tenant]["id"]]
        export = client.post("/api/v1/atlas/reviews/export-ledger", headers=tokens[tenant]).json()
        assert len(export["entries"]) == 1
        projected = client.get(f"/api/v1/atlas/themes/{theme_id}", headers=tokens[tenant]).json()
        assert projected["mml_json"]["claims_allowed"] is (tenant == "alpha")

    proposals = {}
    for tenant in ("alpha", "beta"):
        response = client.post("/api/v1/atlas/reviews/proposals", headers=tokens[tenant], json={"idempotency_key": "same-local-key"})
        assert response.status_code == 200, response.text
        proposals[tenant] = response.json()
        assert proposals[tenant]["created_by"] == f"meaning.{tenant}"
        assert proposals[tenant]["tenant_id"] == tenant
        assert proposals[tenant]["source_review_ids"] == [reviews[tenant]["id"]]
    assert proposals["alpha"]["id"] != proposals["beta"]["id"]
    assert client.get(f"/api/v1/atlas/reviews/proposals/{proposals['alpha']['id']}", headers=tokens["beta"]).status_code == 404
    assert client.get(
        f"/api/v1/atlas/publication/review_ledger/{proposals['alpha']['id']}/events",
        headers=tokens["beta"],
    ).status_code == 404
    assert [row["id"] for row in client.get("/api/v1/atlas/reviews/proposals", headers=tokens["alpha"]).json()] == [proposals["alpha"]["id"]]
