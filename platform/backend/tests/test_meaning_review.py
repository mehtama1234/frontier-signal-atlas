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
    assert body_accept["created_by"] == "ci-reviewer"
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
