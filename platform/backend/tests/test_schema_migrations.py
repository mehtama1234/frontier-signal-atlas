from sqlalchemy import create_engine, inspect, text

from app.db.schema_migrations import migrate_department_run_identity, migrate_extraction_run_identity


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
