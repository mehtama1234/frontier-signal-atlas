import json
from pathlib import Path

from app.db.seed_from_repos import seed_all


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


def test_meaning_review_accept_revise_reject_and_list(client, tmp_path):
    repos_root = tmp_path / "repos"
    theme_id = _write_synthetic_theme_repo(repos_root)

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
    assert body_accept["reviewer"] == "user:test-operator"
    assert body_accept["created_by_subject"] == "user:test-operator"
    assert body_accept["owner_tenant_id"] == "tenant:test"

    ledger = body_accept["review_ledger_entry"]
    assert ledger["packet_id"] == "trend:synthetic-review-theme"
    assert ledger["decision"] == "accept"
    assert ledger["self_grade"] == "strong"
    assert "Layer 1 plain answer" in ledger["reviewer_note"]
    assert ledger["timestamp_utc"].endswith("Z")
    assert ledger["next_revisit_utc"].endswith("Z")

    theme_after_accept = client.get(f"/api/v1/atlas/themes/{theme_id}").json()
    assert theme_after_accept["mml_json"]["claims_allowed"] is True
    assert (
        theme_after_accept["mml_json"]["review_status"]
        == "accepted_after_meaning_review"
    )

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

    theme_after_revise = client.get(f"/api/v1/atlas/themes/{theme_id}").json()
    assert theme_after_revise["mml_json"]["claims_allowed"] is False
    assert theme_after_revise["mml_json"]["review_status"] == "needs_revision"

    # 3. GET /api/v1/atlas/reviews returns persisted reviews
    res_list = client.get("/api/v1/atlas/reviews")
    assert res_list.status_code == 200
    reviews = res_list.json()
    assert len(reviews) == 2
    assert {r["decision"] for r in reviews} == {"accept", "revise"}
    assert all("review_ledger_entry" in r for r in reviews)


def test_meaning_review_requires_signed_curator_identity(client, agent_auth):
    unauthenticated = client.post("/api/v1/atlas/reviews", headers={"Authorization": "Bearer invalid"}, json={"theme_id": "missing", "decision": "accept", "rationale": "source checked"})
    assert unauthenticated.status_code == 401
    token = agent_auth(roles=["reviewer"], scopes=["atlas:meaning-review:record"])
    forbidden = client.post("/api/v1/atlas/reviews", headers={"Authorization": f"Bearer {token}"}, json={"theme_id": "missing", "decision": "accept", "rationale": "source checked"})
    assert forbidden.status_code == 403


def test_meaning_review_ignores_forged_reviewer_label(client, tmp_path):
    theme_id = _write_synthetic_theme_repo(tmp_path / "repos")
    with client.sessions() as db:
        seed_all(db, tmp_path / "repos")
    response = client.post("/api/v1/atlas/reviews", json={
        "theme_id": theme_id, "decision": "accept", "reviewer": "CEO",
        "rationale": "Verified claim and falsification test against source.", "disproof_verified": True,
    })
    assert response.status_code == 200
    assert response.json()["reviewer"] == "user:test-operator"
    assert response.json()["reviewer"] != "CEO"
    from app.db.models import MeaningReviewRecord
    from sqlalchemy import select
    with client.sessions() as db:
        row = db.scalar(select(MeaningReviewRecord).where(MeaningReviewRecord.id == response.json()["id"]))
        row.rationale = "tampered"
        try:
            db.commit()
            assert False, "Meaning Review rows must be append-only"
        except ValueError as exc:
            assert "append-only" in str(exc)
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
