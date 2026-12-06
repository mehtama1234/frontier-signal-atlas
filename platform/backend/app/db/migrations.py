"""Versioned schema upgrades and guarded adoption of pre-Alembic databases."""
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect

from .models import Base
# These ORM models currently live beside their route handlers.
from ..routers import blind_review as _blind_review
from ..routers import decisions as _decisions
from ..routers import outcomes as _outcomes
from ..routers import agents as _agents
from ..routers import local_kpis as _local_kpis

BACKEND_ROOT = Path(__file__).resolve().parents[2]
ALEMBIC_CONFIG = BACKEND_ROOT / "alembic.ini"
BASELINE_REVISION = "52064225bfd4"
NEW_TABLES = {
    "provider_call_attempts", "provider_call_results", "agent_run_jobs", "agent_job_coordinator",
    "agent_scheduler_state",
    "agent_run_events",
    "agent_tenant_job_coordinator",
    "github_workflow_deliveries",
    "watchlist_agent_run_links",
    "hardware_evidence_bundles", "hardware_evidence_reviews", "hardware_evidence_candidate_links",
    "extraction_outcome_evidence_pins",
    "extraction_outcome_evidence_reviews",
    "lab_execution_records",
    "lab_execution_events",
    "lab_execution_jobs",
    "lab_execution_queue_state",
    "lab_execution_dispositions", "lab_audit_review_packets", "lab_audit_review_decisions",
    "lab_audit_disposition_links",
    "local_kpi_lab_provenance_links",
    "agent_plan_review_decisions",
    "extraction_decision_review_records",
    "local_kpi_rules", "local_kpi_rule_reviews", "local_kpi_outcomes", "local_kpi_outcome_reviews",
    "atlas_feedback_proposals", "atlas_feedback_reviews",
}
MIGRATED_TABLES = NEW_TABLES | {
    "agent_run_cancellation_requests", "watchlist_status_reviews", "watchlist_agent_run_links",
    "hardware_evidence_bundles", "hardware_evidence_reviews", "hardware_evidence_candidate_links",
    "extraction_outcome_evidence_pins",
    "extraction_outcome_evidence_reviews",
    "agent_plan_review_decisions",
    "extraction_decision_review_records",
    "local_kpi_rules", "local_kpi_rule_reviews", "local_kpi_outcomes", "local_kpi_outcome_reviews",
    "atlas_feedback_proposals", "atlas_feedback_reviews",
}
MIGRATED_COLUMNS = {
    "agent_scheduler_state": {"tenant_concurrency_limit"},
    "publication_delivery_events": {"recorded_by"},
    "watchlist_publication_outbox": {"created_by"},
    "meaning_reviews": {"created_by"},
    "publication_outbox": {"created_by"},
    "local_kpi_outcomes": {"evaluated_by"},
}


def _config(engine: Engine) -> Config:
    config = Config(str(ALEMBIC_CONFIG))
    config.set_main_option("script_location", str(BACKEND_ROOT / "alembic"))
    database_url = engine.url.render_as_string(hide_password=False).replace("%", "%%")
    config.set_main_option("sqlalchemy.url", database_url)
    config.attributes["signal_desk_override_url"] = True
    return config


def upgrade_database(engine: Engine) -> None:
    """Upgrade a fresh or versioned database; refuse to guess at legacy state."""
    tables = set(inspect(engine).get_table_names())
    if tables and "alembic_version" not in tables:
        raise RuntimeError(
            "Database has an unversioned schema. Back it up, verify it matches the "
            "documented baseline, then run `python -m app.db.migrations stamp-existing`."
        )
    config = _config(engine)
    with engine.connect() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")


def stamp_existing_baseline(engine: Engine) -> None:
    """Adopt only a database whose tables and columns match the frozen baseline."""
    inspector = inspect(engine)
    tables = set(inspector.get_table_names()) - {"alembic_version"}
    expected_tables = set(Base.metadata.tables) - MIGRATED_TABLES
    if tables != expected_tables:
        missing = sorted(expected_tables - tables)
        extra = sorted(tables - expected_tables)
        raise RuntimeError(f"Existing database table set does not match baseline (missing={missing}, extra={extra})")
    for table_name in sorted(expected_tables):
        observed = {column["name"] for column in inspector.get_columns(table_name)}
        migrated = MIGRATED_COLUMNS.get(table_name, set())
        expected = set(Base.metadata.tables[table_name].columns.keys()) - migrated
        observed -= migrated
        if observed != expected:
            raise RuntimeError(
                f"Existing database columns for {table_name} do not match baseline "
                f"(missing={sorted(expected - observed)}, extra={sorted(observed - expected)})"
            )
    config = _config(engine)
    with engine.connect() as connection:
        config.attributes["connection"] = connection
        command.stamp(config, BASELINE_REVISION)
        command.upgrade(config, "head")


if __name__ == "__main__":
    from .session import engine

    import sys

    if len(sys.argv) != 2 or sys.argv[1] != "stamp-existing":
        raise SystemExit("usage: python -m app.db.migrations stamp-existing")
    stamp_existing_baseline(engine)
