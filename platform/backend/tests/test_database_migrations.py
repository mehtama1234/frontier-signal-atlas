import pytest
from alembic import command
from sqlalchemy import create_engine, inspect, text

from app.db.migrations import MIGRATED_TABLES, NEW_TABLES, _config, stamp_existing_baseline, upgrade_database
from app.db.models import AgentJobCoordinatorRecord, Base
from app.services.agent_jobs import ensure_agent_job_coordinator_slots


def _engine(path):
    return create_engine("sqlite:///" + str(path), connect_args={"check_same_thread": False})


def test_fresh_database_upgrade_is_complete_and_idempotent(tmp_path):
    engine = _engine(tmp_path / "fresh.db")
    try:
        upgrade_database(engine)
        upgrade_database(engine)
        tables = set(inspect(engine).get_table_names())
        assert "alembic_version" in tables
        assert NEW_TABLES <= tables
        assert set(Base.metadata.tables) <= tables
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT lock_id FROM agent_job_coordinator")) == 1
        with pytest.raises(RuntimeError, match="append-only|audit records|operational history"):
            command.downgrade(_config(engine), "base")
        assert NEW_TABLES <= set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def test_existing_baseline_is_verified_stamped_and_upgraded_without_losing_rows(tmp_path):
    engine = _engine(tmp_path / "existing.db")
    baseline_tables = [table for name, table in Base.metadata.tables.items() if name not in MIGRATED_TABLES]
    try:
        Base.metadata.create_all(engine, tables=baseline_tables)
        with engine.begin() as connection:
            connection.execute(text("INSERT INTO repo_sources (id, title, repo_url, theme_count, lab_count, mml_count) VALUES ('kept', 'Kept row', 'https://example.invalid', 0, 0, 0)"))
        stamp_existing_baseline(engine)
        assert inspect(engine).has_table("provider_call_attempts")
        assert inspect(engine).has_table("agent_run_jobs")
        assert inspect(engine).has_table("agent_job_coordinator")
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT title FROM repo_sources WHERE id = 'kept'")) == "Kept row"
    finally:
        engine.dispose()


def test_configured_agent_job_slots_are_provisioned_idempotently(tmp_path, monkeypatch):
    from app.config import settings

    engine = _engine(tmp_path / "coordinator-slots.db")
    try:
        upgrade_database(engine)
        monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 3)
        ensure_agent_job_coordinator_slots(engine)
        ensure_agent_job_coordinator_slots(engine)
        with engine.connect() as connection:
            slot_ids = connection.scalars(
                text("SELECT lock_id FROM agent_job_coordinator ORDER BY lock_id")
            ).all()
        assert slot_ids == [1, 2, 3]
        assert AgentJobCoordinatorRecord.__tablename__ == "agent_job_coordinator"
    finally:
        engine.dispose()


def test_existing_baseline_refuses_a_column_mismatch(tmp_path):
    engine = _engine(tmp_path / "mismatch.db")
    try:
        Base.metadata.create_all(engine, tables=[Base.metadata.tables["repo_sources"]])
        try:
            stamp_existing_baseline(engine)
        except RuntimeError as exc:
            assert "table set does not match baseline" in str(exc)
        else:
            raise AssertionError("partial legacy database was unexpectedly stamped")
    finally:
        engine.dispose()
