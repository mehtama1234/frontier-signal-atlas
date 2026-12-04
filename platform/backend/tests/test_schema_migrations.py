from sqlalchemy import create_engine, inspect, text

from app.db.schema_migrations import (
    migrate_blind_session_identity,
    migrate_department_run_identity,
    migrate_department_run_cancellation,
    migrate_department_run_recovery,
    migrate_extraction_run_identity,
)


def test_department_run_identity_migration_adds_and_indexes_tenant_owner(tmp_path):
    engine = create_engine("sqlite:///" + str(tmp_path / "legacy.db"))
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE department_runs (id VARCHAR PRIMARY KEY)"))

    migrate_department_run_identity(engine)
    migrate_department_run_identity(engine)

    columns = {column["name"] for column in inspect(engine).get_columns("department_runs")}
    indexes = {index["name"] for index in inspect(engine).get_indexes("department_runs")}
    assert "owner_tenant_id" in columns
    assert "created_by_subject" in columns
    assert "ix_department_runs_owner_tenant_id" in indexes
    engine.dispose()


def test_extraction_run_identity_migration_adds_and_indexes_tenant_owner(tmp_path):
    engine = create_engine("sqlite:///" + str(tmp_path / "legacy-extraction.db"))
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE extraction_decision_runs (id VARCHAR PRIMARY KEY)"))

    migrate_extraction_run_identity(engine)
    migrate_extraction_run_identity(engine)

    columns = {column["name"] for column in inspect(engine).get_columns("extraction_decision_runs")}
    indexes = {index["name"] for index in inspect(engine).get_indexes("extraction_decision_runs")}
    assert "owner_tenant_id" in columns
    assert "created_by_subject" in columns
    assert "ix_extraction_decision_runs_owner_tenant_id" in indexes
    engine.dispose()


def test_blind_session_identity_migration_hides_legacy_sessions(tmp_path):
    engine = create_engine("sqlite:///" + str(tmp_path / "legacy-blind.db"))
    with engine.begin() as connection:
        connection.execute(text("""
            CREATE TABLE extraction_blind_sessions (
                id VARCHAR PRIMARY KEY, run_id VARCHAR NOT NULL, reviewer VARCHAR NOT NULL,
                items JSON NOT NULL, answers JSON NOT NULL, cursor INTEGER NOT NULL
            )
        """))
        connection.execute(text(
            "INSERT INTO extraction_blind_sessions (id, run_id, reviewer, items, answers, cursor) "
            "VALUES ('legacy-session', 'legacy-run', 'Legacy label', '[]', '[]', 0)"
        ))

    migrate_blind_session_identity(engine)
    migrate_blind_session_identity(engine)

    columns = {column["name"] for column in inspect(engine).get_columns("extraction_blind_sessions")}
    indexes = {index["name"] for index in inspect(engine).get_indexes("extraction_blind_sessions")}
    assert {"owner_tenant_id", "created_by_subject"} <= columns
    assert "ix_extraction_blind_sessions_owner_creator" in indexes
    with engine.connect() as connection:
        assert connection.execute(text(
            "SELECT owner_tenant_id, created_by_subject FROM extraction_blind_sessions WHERE id='legacy-session'"
        )).one() == (None, None)
    engine.dispose()


def test_department_run_recovery_migration_adds_columns_to_existing_table():
    engine = create_engine("sqlite://")
    try:
        with engine.begin() as connection:
            connection.execute(text(
                "CREATE TABLE department_runs (id VARCHAR PRIMARY KEY, name VARCHAR NOT NULL, "
                "blueprint_id VARCHAR NOT NULL, status VARCHAR NOT NULL)"
            ))
        migrate_department_run_recovery(engine)
        migrate_department_run_recovery(engine)
        columns = {column["name"] for column in inspect(engine).get_columns("department_runs")}
        assert {
            "recovery_input_json", "recovery_input_sha256", "worker_lease_token",
            "worker_lease_expires_at_epoch",
        } <= columns
    finally:
        engine.dispose()


def test_department_run_cancellation_migration_adds_false_by_default_and_is_idempotent():
    engine = create_engine("sqlite://")
    try:
        with engine.begin() as connection:
            connection.execute(text(
                "CREATE TABLE department_runs (id VARCHAR PRIMARY KEY, name VARCHAR NOT NULL, "
                "blueprint_id VARCHAR NOT NULL, status VARCHAR NOT NULL)"
            ))
            connection.execute(text(
                "INSERT INTO department_runs (id, name, blueprint_id, status) "
                "VALUES ('legacy', 'legacy', 'roofline-plan-review', 'running')"
            ))
        migrate_department_run_cancellation(engine)
        migrate_department_run_cancellation(engine)
        columns = {column["name"] for column in inspect(engine).get_columns("department_runs")}
        assert {
            "cancellation_requested", "cancellation_requested_by_subject",
            "cancellation_requested_at_epoch",
        } <= columns
        with engine.connect() as connection:
            assert connection.execute(text(
                "SELECT cancellation_requested FROM department_runs WHERE id='legacy'"
            )).scalar_one() in (False, 0)
    finally:
        engine.dispose()
