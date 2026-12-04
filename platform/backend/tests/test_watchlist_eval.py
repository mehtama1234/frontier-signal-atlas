import json
from pathlib import Path

from sqlalchemy import create_engine, inspect, text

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


def test_shared_watchlist_status_needs_signed_reviewer_and_records_history(client, agent_auth, tmp_path):
    repos_root = tmp_path / "repos"
    _write_synthetic_watchlist_repos(repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)
    path = "/api/v1/atlas/watchlist/TEST-SIG-01"
    assert client.patch(path, json={"status": "on_track", "rationale": "Reviewed"}, headers={"Authorization": ""}).status_code == 401

    operator = agent_auth(roles=["operator"], scopes=["watchlist:review"])
    assert client.patch(
        path, json={"status": "on_track", "rationale": "Reviewed the latest signal"},
        headers={"Authorization": f"Bearer {operator}"},
    ).status_code == 403

    reviewer = agent_auth(subject="reviewer:atlas", tenant="tenant:curators", roles=["reviewer"], scopes=["watchlist:review"])
    response = client.patch(
        path, json={"status": "on_track", "rationale": "Reviewed the latest signal"},
        headers={"Authorization": f"Bearer {reviewer}"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "on_track"
    history = client.get(
        path + "/status-history", headers={"Authorization": f"Bearer {reviewer}"},
    ).json()
    assert len(history) == 1
    assert history[0]["previous_status"] == "watch"
    assert history[0]["status"] == "on_track"
    assert history[0]["reviewer_subject"] == "reviewer:atlas"
    assert history[0]["rationale"] == "Reviewed the latest signal"
    assert client.patch(
        path, json={"status": "on_track", "rationale": "Duplicate"},
        headers={"Authorization": f"Bearer {reviewer}"},
    ).json()["status"] == "on_track"
    assert len(client.get(
        path + "/status-history", headers={"Authorization": f"Bearer {reviewer}"},
    ).json()) == 1

    from app.db.models import WatchlistStatusReviewRecord
    with client.sessions() as db:
        event = db.query(WatchlistStatusReviewRecord).one()
        event.rationale = "rewritten"
        try:
            db.commit()
        except ValueError as exc:
            assert "append-only" in str(exc)
            db.rollback()
        else:
            raise AssertionError("ORM update unexpectedly changed an append-only status review")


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


def test_watchlist_observations_are_tenant_scoped_and_use_signed_actor(client, tmp_path, agent_auth):
    repos_root = tmp_path / "repos"
    _write_synthetic_watchlist_repos(repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)
    signal_id = "TEST-SIG-01"
    payload = {
        "signal_id": signal_id,
        "status": "confirmed",
        "observed_value": 240,
        "unit": "units/s",
        "evidence": "Synthetic fixture observation",
        "evaluator": "forged-caller-name",
        "source_url": "https://example.test/fixture",
    }
    token_a = agent_auth(subject="user:alpha", tenant="tenant:alpha")
    response = client.post(
        "/api/v1/atlas/watchlist/evaluate", json=payload,
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert response.status_code == 200
    observation = response.json()["evaluation"]
    assert observation["evaluator"] == "user:alpha"
    assert observation["created_by_subject"] == "user:alpha"
    assert observation["review_status"] == "candidate_unverified"
    assert response.json()["status"] == "watch"

    token_b = agent_auth(subject="user:beta", tenant="tenant:beta")
    headers_b = {"Authorization": f"Bearer {token_b}"}
    assert client.get(
        f"/api/v1/atlas/watchlist/{signal_id}/observations", headers=headers_b,
    ).json() == []
    assert client.get(
        f"/api/v1/atlas/watchlist/observations?signal_id={signal_id}", headers=headers_b,
    ).json() == []
    own = client.get(
        f"/api/v1/atlas/watchlist/{signal_id}/observations",
        headers={"Authorization": f"Bearer {token_a}"},
    ).json()
    assert [row["id"] for row in own] == [observation["id"]]


def test_watchlist_observation_routes_require_scope_and_identity(client, agent_auth):
    payload = {
        "signal_id": "TEST-SIG-01",
        "status": "confirmed",
        "observed_value": 240,
        "unit": "units/s",
        "evidence": "Synthetic fixture observation",
        "evaluator": "operator",
        "source_url": "https://example.test/fixture",
    }
    no_scope = agent_auth(scopes=["agent:read"])
    assert client.post(
        "/api/v1/atlas/watchlist/evaluate", json=payload,
        headers={"Authorization": f"Bearer {no_scope}"},
    ).status_code == 403
    assert client.get(
        "/api/v1/atlas/watchlist/observations",
        headers={"Authorization": ""},
    ).status_code == 401


def test_watchlist_observation_identity_migration_hides_legacy_rows(tmp_path):
    from app.db.schema_migrations import migrate_watchlist_observation_identity

    engine = create_engine("sqlite:///" + str(tmp_path / "legacy.db"))
    with engine.begin() as connection:
        connection.execute(text("""
            CREATE TABLE watchlist_observations (
                id VARCHAR(100) PRIMARY KEY,
                signal_id VARCHAR(100) NOT NULL,
                proposed_status VARCHAR(100) NOT NULL,
                observed_value FLOAT NOT NULL,
                unit VARCHAR(80) NOT NULL,
                evidence TEXT NOT NULL,
                evaluator VARCHAR(200),
                source_url TEXT,
                notes TEXT,
                review_status VARCHAR(80) NOT NULL,
                evidence_class VARCHAR(80) NOT NULL,
                created_at DATETIME
            )
        """))
        connection.execute(text("""
            INSERT INTO watchlist_observations
                (id, signal_id, proposed_status, observed_value, unit, evidence,
                 evaluator, review_status, evidence_class)
            VALUES ('legacy', 'TEST-SIG-01', 'confirmed', 200, 'units/s',
                    'Old operator supplied value', 'old-user',
                    'candidate_unverified', 'operator_supplied')
        """))
    migrate_watchlist_observation_identity(engine)
    columns = {column["name"] for column in inspect(engine).get_columns("watchlist_observations")}
    assert {"owner_tenant_id", "created_by_subject"} <= columns
    with engine.connect() as connection:
        row = connection.execute(text(
            "SELECT owner_tenant_id, created_by_subject FROM watchlist_observations WHERE id='legacy'"
        )).one()
    assert row == (None, None)
    engine.dispose()
