"""Small, explicit in-place migrations for the existing SQLAlchemy schema."""
from sqlalchemy import Engine, inspect, text


def migrate_department_run_identity(engine: Engine) -> None:
    inspector = inspect(engine)
    if "department_runs" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("department_runs")}
    with engine.begin() as connection:
        if "owner_tenant_id" not in columns:
            connection.execute(text("ALTER TABLE department_runs ADD COLUMN owner_tenant_id VARCHAR(200)"))
        if "created_by_subject" not in columns:
            connection.execute(text("ALTER TABLE department_runs ADD COLUMN created_by_subject VARCHAR(200)"))
        connection.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_department_runs_owner_tenant_id "
            "ON department_runs (owner_tenant_id)"
        ))


def migrate_extraction_run_identity(engine: Engine) -> None:
    inspector = inspect(engine)
    if "extraction_decision_runs" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("extraction_decision_runs")}
    with engine.begin() as connection:
        if "owner_tenant_id" not in columns:
            connection.execute(text("ALTER TABLE extraction_decision_runs ADD COLUMN owner_tenant_id VARCHAR(200)"))
        if "created_by_subject" not in columns:
            connection.execute(text("ALTER TABLE extraction_decision_runs ADD COLUMN created_by_subject VARCHAR(200)"))
        connection.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_extraction_decision_runs_owner_tenant_id "
            "ON extraction_decision_runs (owner_tenant_id)"
        ))


def migrate_watchlist_observation_identity(engine: Engine) -> None:
    inspector = inspect(engine)
    if "watchlist_observations" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("watchlist_observations")}
    with engine.begin() as connection:
        if "owner_tenant_id" not in columns:
            connection.execute(text("ALTER TABLE watchlist_observations ADD COLUMN owner_tenant_id VARCHAR(200)"))
        if "created_by_subject" not in columns:
            connection.execute(text("ALTER TABLE watchlist_observations ADD COLUMN created_by_subject VARCHAR(200)"))
        connection.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_watchlist_observations_owner_tenant_id "
            "ON watchlist_observations (owner_tenant_id)"
        ))
