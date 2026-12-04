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


def migrate_department_run_recovery(engine: Engine) -> None:
    inspector = inspect(engine)
    if "department_runs" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("department_runs")}
    with engine.begin() as connection:
        if "recovery_input_json" not in columns:
            connection.execute(text("ALTER TABLE department_runs ADD COLUMN recovery_input_json JSON"))
        if "recovery_input_sha256" not in columns:
            connection.execute(text("ALTER TABLE department_runs ADD COLUMN recovery_input_sha256 VARCHAR(64)"))
        if "worker_lease_token" not in columns:
            connection.execute(text("ALTER TABLE department_runs ADD COLUMN worker_lease_token VARCHAR(64)"))
        if "worker_lease_expires_at_epoch" not in columns:
            connection.execute(text("ALTER TABLE department_runs ADD COLUMN worker_lease_expires_at_epoch FLOAT"))


def migrate_department_run_cancellation(engine: Engine) -> None:
    inspector = inspect(engine)
    if "department_runs" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("department_runs")}
    with engine.begin() as connection:
        if "cancellation_requested" not in columns:
            connection.execute(text(
                "ALTER TABLE department_runs ADD COLUMN cancellation_requested BOOLEAN NOT NULL DEFAULT 0"
            ))
        if "cancellation_requested_by_subject" not in columns:
            connection.execute(text(
                "ALTER TABLE department_runs ADD COLUMN cancellation_requested_by_subject VARCHAR(200)"
            ))
        if "cancellation_requested_at_epoch" not in columns:
            connection.execute(text(
                "ALTER TABLE department_runs ADD COLUMN cancellation_requested_at_epoch FLOAT"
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


def migrate_blind_session_identity(engine: Engine) -> None:
    inspector = inspect(engine)
    if "extraction_blind_sessions" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("extraction_blind_sessions")}
    with engine.begin() as connection:
        if "owner_tenant_id" not in columns:
            connection.execute(text("ALTER TABLE extraction_blind_sessions ADD COLUMN owner_tenant_id VARCHAR(200)"))
        if "created_by_subject" not in columns:
            connection.execute(text("ALTER TABLE extraction_blind_sessions ADD COLUMN created_by_subject VARCHAR(200)"))
        connection.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_extraction_blind_sessions_owner_creator "
            "ON extraction_blind_sessions (owner_tenant_id, created_by_subject)"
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


def migrate_meaning_review_identity(engine: Engine) -> None:
    inspector = inspect(engine)
    if "meaning_reviews" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("meaning_reviews")}
    with engine.begin() as connection:
        if "owner_tenant_id" not in columns:
            connection.execute(text("ALTER TABLE meaning_reviews ADD COLUMN owner_tenant_id VARCHAR(200)"))
        if "created_by_subject" not in columns:
            connection.execute(text("ALTER TABLE meaning_reviews ADD COLUMN created_by_subject VARCHAR(200)"))
        connection.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_meaning_reviews_owner_tenant_id "
            "ON meaning_reviews (owner_tenant_id)"
        ))

    # Prior unsigned review writes could leave a cached claim promotion behind.
    # Fail closed until an attributed acceptance is present.
    from sqlalchemy import select
    from sqlalchemy.orm import Session

    from .models import MeaningReviewRecord, ThemeRecord

    with Session(engine) as db:
        for theme in db.scalars(select(ThemeRecord)):
            packet = dict(theme.mml_json or {})
            if packet.get("claims_allowed") is not True:
                continue
            signed_accept = db.scalar(
                select(MeaningReviewRecord.id)
                .where(
                    MeaningReviewRecord.theme_id == theme.id,
                    MeaningReviewRecord.decision == "accept",
                    MeaningReviewRecord.claims_allowed.is_(True),
                    MeaningReviewRecord.owner_tenant_id.is_not(None),
                    MeaningReviewRecord.created_by_subject.is_not(None),
                )
                .limit(1)
            )
            if signed_accept is None:
                packet["claims_allowed"] = False
                packet["review_status"] = "draft_awaiting_meaning_review"
                theme.mml_json = packet
        db.commit()
