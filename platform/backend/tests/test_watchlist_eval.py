import json
from pathlib import Path

from app.db.seed_from_repos import seed_all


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
    assert body_confirmed["evaluation"]["evidence_class"] == "operator_supplied"
    assert body_confirmed["evaluation"]["observed_metric"] == "240 units/s"
    assert "created_at" in body_confirmed["evaluation"]
    assert client.get("/api/v1/atlas/watchlist/TEST-SIG-01/observations").json()[0]["source_url"] == "https://example.test/benchmark/q1"
    assert client.get("/api/v1/atlas/watchlist/observations?signal_id=TEST-SIG-01").json()[0]["review_status"] == "candidate_unverified"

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
    assert after_reseed["TEST-SIG-01"]["status"] == "watch"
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
