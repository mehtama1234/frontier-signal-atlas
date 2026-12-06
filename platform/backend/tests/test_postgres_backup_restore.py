import json
import secrets
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import time
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app import main
from app.config import settings
from app.db.backups import create_backup, rehearse_postgres_restore, restore_backup, verify_backup
from app.db.migrations import upgrade_database
from app.db.models import (
    AgentRunEventRecord,
    AgentRunJobRecord,
    DepartmentRun,
    RepoSource,
    WatchlistSignal,
    verified_agent_run_events,
)
from app.routers import agents
from app.services import agent_dag, agent_jobs


def _require_postgres():
    if not main.engine.url.get_backend_name() == "postgresql":
        pytest.skip("PostgreSQL backup integration requires TEST_POSTGRES_URL.")


def _postgres_url(database: str):
    _require_postgres()
    return main.engine.url.set(database=database)


def _drop_database(database: str):
    admin_url = main.engine.url.set(database="postgres")
    with psycopg.connect(admin_url.set(drivername="postgresql").render_as_string(hide_password=False), autocommit=True) as db:
        db.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(database)))


def test_postgres_custom_dump_round_trip_preserves_revision_and_rows(tmp_path):
    _require_postgres()
    upgrade_database(main.engine)
    source_url = main.engine.url.set(drivername="postgresql")
    marker = "backup-restore-" + uuid4().hex
    run_id = "backup-run-" + uuid4().hex
    with main.Session() as db:
        db.add(RepoSource(
            id=marker,
            title="Synthetic PostgreSQL backup fixture",
            source_type="test",
            repo_url="https://example.test/synthetic-backup",
            theme_count=0,
            lab_count=0,
            mml_count=0,
        ))
        run = DepartmentRun(
            id=run_id, tenant_id="backup-tenant", created_by="backup-operator",
            name="Synthetic AgentOS backup fixture", blueprint_id="demo", status="queued",
            events=[{"event_type": "created", "source": "backup-test"}],
        )
        db.add(run)
        db.commit()
        run.events = [*run.events, {"event_type": "resumed", "source": "backup-test"}]
        db.commit()

    backup = tmp_path / "postgres-backup"
    key = secrets.token_hex(32)
    manifest = create_backup(source_url.render_as_string(hide_password=False), backup, encryption_key=key)
    assert manifest["format"] == "signal-desk-encrypted-database-backup-v1"
    assert {path.name for path in backup.iterdir()} == {"database.enc", "manifest.json"}
    assert verify_backup(backup, encryption_key=key) == manifest

    restored_name = "restore_" + uuid4().hex
    restored_url = _postgres_url(restored_name)
    try:
        result = restore_backup(backup, restored_url.render_as_string(hide_password=False), encryption_key=key)
        assert result["alembic_revision"] == manifest["alembic_revision"]
        restored = create_engine(restored_url)
        try:
            from sqlalchemy.orm import sessionmaker
            RestoredSession = sessionmaker(bind=restored)
            with RestoredSession() as session:
                run = session.get(DepartmentRun, run_id)
                assert run is not None
                assert verified_agent_run_events(session, run) == [
                    {"event_type": "created", "source": "backup-test"},
                    {"event_type": "resumed", "source": "backup-test"},
                ]
            with restored.connect() as db:
                assert db.execute(text("SELECT title FROM repo_sources WHERE id = :id"), {"id": marker}).scalar_one() == "Synthetic PostgreSQL backup fixture"
                assert db.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == manifest["alembic_revision"]
        finally:
            restored.dispose()
    finally:
        _drop_database(restored_name)


def test_postgres_restore_rehearsal_is_non_destructive_and_cleans_destination(monkeypatch):
    _require_postgres()
    upgrade_database(main.engine)
    monkeypatch.setattr(settings, "signal_desk_backup_keyring_json", '{"rehearsal-v1":"' + secrets.token_hex(32) + '"}')
    monkeypatch.setattr(settings, "signal_desk_backup_active_key_id", "rehearsal-v1")
    admin_url = main.engine.url.set(database="postgres", drivername="postgresql")
    admin_dsn = admin_url.render_as_string(hide_password=False)
    with psycopg.connect(admin_dsn) as db:
        before_databases = {
            row[0] for row in db.execute(
                "SELECT datname FROM pg_database WHERE datname LIKE 'signal_desk_rehearsal_%'"
            )
        }
    with main.engine.connect() as db:
        before_sources = db.execute(text("SELECT COUNT(*) FROM repo_sources")).scalar_one()
        before_revision = db.execute(text("SELECT version_num FROM alembic_version")).scalar_one()

    result = rehearse_postgres_restore(main.engine.url.render_as_string(hide_password=False))

    with main.engine.connect() as db:
        assert db.execute(text("SELECT COUNT(*) FROM repo_sources")).scalar_one() == before_sources
        assert db.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == before_revision
    with psycopg.connect(admin_dsn) as db:
        after_databases = {
            row[0] for row in db.execute(
                "SELECT datname FROM pg_database WHERE datname LIKE 'signal_desk_rehearsal_%'"
            )
        }
    assert result["status"] == "passed"
    assert result["database_type"] == "postgresql"
    assert result["backup_encrypted"] is True
    assert after_databases == before_databases


def test_concurrent_postgres_agent_event_appends_preserve_both_timelines():
    _require_postgres()
    upgrade_database(main.engine)
    run_id = "concurrent-ledger-" + uuid4().hex
    with main.Session.begin() as db:
        db.add(DepartmentRun(
            id=run_id, tenant_id="concurrent-ledger-tenant", created_by="test-operator",
            name="Concurrent ledger fixture", blueprint_id="demo", status="queued",
            events=[{"event_type": "created"}],
        ))

    barrier = Barrier(2)

    def append(event_name):
        with main.Session.begin() as db:
            run = db.get(DepartmentRun, run_id)
            run.events = [*run.events, {"event_type": event_name}]
            barrier.wait(timeout=10)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(append, ["append-a", "append-b"]))

    with main.Session() as db:
        run = db.get(DepartmentRun, run_id)
        events = verified_agent_run_events(db, run)
        assert events[0] == {"event_type": "created"}
        assert {event["event_type"] for event in events[1:]} == {"append-a", "append-b"}
        rows = db.query(AgentRunEventRecord).filter_by(run_id=run_id).order_by(AgentRunEventRecord.sequence).all()
        assert [row.sequence for row in rows] == [0, 1, 2]


def test_postgres_restore_resumes_expired_agent_job_with_verified_history(monkeypatch, tmp_path):
    """A verified PostgreSQL restore can resume work and preserve the event chain."""
    _require_postgres()
    upgrade_database(main.engine)
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", True)
    monkeypatch.setattr(agents, "execute_next_fair_agent_job", lambda *_args, **_kwargs: False)

    with main.Session.begin() as db:
        if db.get(WatchlistSignal, "POSTGRES-RECOVERY-CI-SIGNAL") is None:
            db.add(WatchlistSignal(
                id="POSTGRES-RECOVERY-CI-SIGNAL",
                theme_slug="postgres-recovery-ci",
                kpi="fixture_kpi",
                baseline_dec_2026="10%",
                bull_confirmation_2027=">= 20%",
                bear_disproof_2027="< 10%",
                cadence="monthly",
            ))

    with TestClient(main.app) as client:
        response = client.post("/api/v1/departments/runs", json={
            "blueprint_id": "2027-watchlist-audit",
        })
        assert response.status_code == 201, response.text
        run_id = response.json()["id"]

    # Persist the normal first lease claim, then simulate the process dying
    # before any DAG step can checkpoint progress.
    assert agent_jobs._claim_fair_queue_job(main.Session) == run_id
    with main.Session.begin() as db:
        job = db.get(AgentRunJobRecord, run_id)
        run = db.get(DepartmentRun, run_id)
        assert job.attempts == 1
        run.status = "running"
        job.lease_expires_at = time.time() - 1
        job.updated_at = time.time() - 2
    with main.Session() as db:
        run = db.get(DepartmentRun, run_id)
        before_restore = verified_agent_run_events(db, run)
        assert [item["job_attempt"] for item in before_restore
                if item.get("event_type") == "agent_job_claimed"] == [1]

    backup = tmp_path / "agent-recovery-backup"
    create_backup(main.engine.url.render_as_string(hide_password=False), backup)
    restored_name = "recovery_" + uuid4().hex
    restored_url = _postgres_url(restored_name)
    restored_engine = None
    try:
        restore_backup(backup, restored_url.render_as_string(hide_password=False))
        restored_engine = create_engine(restored_url)
        RestoredSession = sessionmaker(bind=restored_engine, expire_on_commit=False)
        with RestoredSession() as db:
            restored_run = db.get(DepartmentRun, run_id)
            assert [item["job_attempt"] for item in verified_agent_run_events(db, restored_run)
                    if item.get("event_type") == "agent_job_claimed"] == [1]

        monkeypatch.setattr(agent_dag, "Session", RestoredSession)
        assert agent_jobs.execute_next_fair_agent_job(RestoredSession) is True
        with RestoredSession() as db:
            recovered_run = db.get(DepartmentRun, run_id)
            recovered_job = db.get(AgentRunJobRecord, run_id)
            history = verified_agent_run_events(db, recovered_run)
            assert recovered_job.status == "completed"
            assert recovered_job.attempts == 2
            assert [item["job_attempt"] for item in history
                    if item.get("event_type") == "agent_job_claimed"] == [1, 2]
            recovered_claim = next(item for item in history
                                   if item.get("event_type") == "agent_job_claimed" and item.get("job_attempt") == 2)
            assert recovered_claim["recovered_from_attempt"] == 1
            assert [item["job_attempt"] for item in history
                    if item.get("event_type") == "agent_job_completed"] == [2]
    finally:
        if restored_engine is not None:
            restored_engine.dispose()
        _drop_database(restored_name)


def test_postgres_restore_refuses_existing_database(tmp_path):
    _require_postgres()
    upgrade_database(main.engine)
    backup = tmp_path / "postgres-backup"
    create_backup(main.engine.url.render_as_string(hide_password=False), backup)
    existing_name = "keep_" + uuid4().hex
    admin_url = main.engine.url.set(database="postgres", drivername="postgresql")
    admin_dsn = admin_url.render_as_string(hide_password=False)
    with psycopg.connect(admin_dsn, autocommit=True) as db:
        db.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(existing_name)))
    try:
        existing_url = _postgres_url(existing_name)
        with create_engine(existing_url).begin() as db:
            db.execute(text("CREATE TABLE keep_me (value text NOT NULL)"))
            db.execute(text("INSERT INTO keep_me VALUES ('untouched')"))
        with pytest.raises(FileExistsError, match="already exists"):
            restore_backup(backup, existing_url.render_as_string(hide_password=False))
        with create_engine(existing_url).connect() as db:
            assert db.execute(text("SELECT value FROM keep_me")).scalar_one() == "untouched"
    finally:
        _drop_database(existing_name)


def test_corrupt_postgres_archive_is_rejected_before_database_creation(tmp_path):
    _require_postgres()
    upgrade_database(main.engine)
    backup = tmp_path / "postgres-backup"
    create_backup(main.engine.url.render_as_string(hide_password=False), backup)
    with (backup / "database.dump").open("ab") as dump:
        dump.write(b"corruption")
    destination = "rejected_" + uuid4().hex
    with pytest.raises(ValueError, match="digest or size"):
        restore_backup(backup, _postgres_url(destination).render_as_string(hide_password=False))
    admin_url = main.engine.url.set(database="postgres", drivername="postgresql")
    with psycopg.connect(admin_url.render_as_string(hide_password=False)) as db:
        assert db.execute("SELECT 1 FROM pg_database WHERE datname = %s", (destination,)).fetchone() is None


def test_failed_postgres_restore_removes_only_its_new_database(tmp_path):
    _require_postgres()
    upgrade_database(main.engine)
    backup = tmp_path / "postgres-backup"
    manifest = create_backup(main.engine.url.render_as_string(hide_password=False), backup)
    manifest["row_counts"]["public.repo_sources"] += 1
    (backup / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    destination = "failed_" + uuid4().hex
    with pytest.raises(ValueError, match="row_counts"):
        restore_backup(backup, _postgres_url(destination).render_as_string(hide_password=False))
    admin_url = main.engine.url.set(database="postgres", drivername="postgresql")
    with psycopg.connect(admin_url.render_as_string(hide_password=False)) as db:
        assert db.execute("SELECT 1 FROM pg_database WHERE datname = %s", (destination,)).fetchone() is None
