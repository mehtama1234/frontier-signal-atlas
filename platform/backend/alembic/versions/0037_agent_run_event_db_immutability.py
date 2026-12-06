"""Enforce AgentOS run event immutability in the database.

Revision ID: 0037_agent_run_event_db_immutability
Revises: 0036_agent_run_event_ledger
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0037_agent_run_event_db_immutability"
down_revision: Union[str, None] = "0036_agent_run_event_ledger"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    dialect = op.get_bind().dialect.name
    if dialect == "sqlite":
        op.execute("""
            CREATE TRIGGER agent_run_events_reject_update
            BEFORE UPDATE ON agent_run_events
            BEGIN
                SELECT RAISE(ABORT, 'AgentOS run event ledger is append-only');
            END
        """)
        op.execute("""
            CREATE TRIGGER agent_run_events_reject_delete
            BEFORE DELETE ON agent_run_events
            BEGIN
                SELECT RAISE(ABORT, 'AgentOS run event ledger is append-only');
            END
        """)
    elif dialect == "postgresql":
        op.execute("""
            CREATE FUNCTION reject_agent_run_event_mutation() RETURNS trigger AS $$
            BEGIN
                RAISE EXCEPTION 'AgentOS run event ledger is append-only';
            END;
            $$ LANGUAGE plpgsql
        """)
        op.execute("""
            CREATE TRIGGER agent_run_events_reject_mutation
            BEFORE UPDATE OR DELETE ON agent_run_events
            FOR EACH ROW EXECUTE FUNCTION reject_agent_run_event_mutation()
        """)
    else:
        raise RuntimeError(f"AgentOS event ledger immutability is unsupported for database dialect {dialect!r}")


def downgrade() -> None:
    raise RuntimeError("AgentOS run event database immutability is an audit boundary; restore a verified database backup instead.")
