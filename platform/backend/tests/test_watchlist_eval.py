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

    # Evaluate TEST-SIG-01 -> confirmed
    res_confirmed = client.post(
        "/api/v1/atlas/watchlist/evaluate",
        json={
            "signal_id": "TEST-SIG-01",
            "status": "confirmed",
            "observed_metric": "240 units/s",
            "evidence": "Q1 benchmark report exceeded >= 200 units/s threshold",
            "evaluator": "atlas-ci",
        },
    )
    assert res_confirmed.status_code == 200
    body_confirmed = res_confirmed.json()
    assert body_confirmed["status"] == "confirmed"
    assert body_confirmed["evaluation"]["previous_status"] == "watch"
    assert body_confirmed["evaluation"]["status"] == "confirmed"
    assert body_confirmed["evaluation"]["observed_metric"] == "240 units/s"
    assert "evaluated_at" in body_confirmed["evaluation"]

    # Evaluate TEST-SIG-02 -> falsified
    res_falsified = client.post(
        "/api/v1/atlas/watchlist/evaluate",
        json={
            "signal_id": "TEST-SIG-02",
            "status": "falsified",
            "observed_metric": "12.4%",
            "evidence": "Error rate rose above 10.0% bear threshold",
        },
    )
    assert res_falsified.status_code == 200
    body_falsified = res_falsified.json()
    assert body_falsified["status"] == "falsified"
    assert body_falsified["evaluation"]["status"] == "falsified"

    # Evaluate TEST-SIG-03 -> watching / inconclusive, and invalid -> 422
    assert (
        client.post(
            "/api/v1/atlas/watchlist/evaluate",
            json={
                "signal_id": "TEST-SIG-03",
                "status": "inconclusive",
                "observed_metric": "48ms",
                "evidence": "Within noise band",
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

    # Reseeding preserves evaluated statuses
    with client.sessions() as db:
        seed_all(db, repos_root)
    after_reseed = {row["id"]: row for row in client.get("/api/v1/atlas/watchlist").json()}
    assert after_reseed["TEST-SIG-01"]["status"] == "confirmed"
    assert after_reseed["TEST-SIG-02"]["status"] == "falsified"
    assert after_reseed["TEST-SIG-03"]["status"] == "inconclusive"


def test_watchlist_evaluate_unknown_signal_returns_404(client):
    res = client.post(
        "/api/v1/atlas/watchlist/evaluate",
        json={
            "signal_id": "UNKNOWN-SIG-999",
            "status": "confirmed",
            "observed_metric": "N/A",
            "evidence": "Should not exist",
        },
    )
    assert res.status_code == 404
    assert res.json()["detail"] == "Unknown signal"
