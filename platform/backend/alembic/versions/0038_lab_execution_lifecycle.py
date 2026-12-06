"""Append tenant-scoped lab execution lifecycle events.

Revision ID: 0038_lab_execution_lifecycle
Revises: 0037_agent_event_immutable
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0038_lab_execution_lifecycle"
down_revision: Union[str, None] = "0037_agent_event_immutable"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "lab_execution_events",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("execution_id", sa.String(), nullable=False),
        sa.Column("lab_id", sa.String(), sa.ForeignKey("lab_definitions.id"), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("reason", sa.String(), nullable=True),
    )
    op.create_index("ix_lab_execution_events_execution_id", "lab_execution_events", ["execution_id"])
    op.create_index("ix_lab_execution_events_lab_id", "lab_execution_events", ["lab_id"])
    op.create_index("ix_lab_execution_events_tenant_id", "lab_execution_events", ["tenant_id"])
    dialect = op.get_bind().dialect.name
    if dialect == "sqlite":
        op.execute("""
            CREATE TRIGGER lab_execution_events_reject_update
            BEFORE UPDATE ON lab_execution_events
            BEGIN SELECT RAISE(ABORT, 'Lab execution events are append-only'); END
        """)
        op.execute("""
            CREATE TRIGGER lab_execution_events_reject_delete
            BEFORE DELETE ON lab_execution_events
            BEGIN SELECT RAISE(ABORT, 'Lab execution events are append-only'); END
        """)
    elif dialect == "postgresql":
        op.execute("""
            CREATE FUNCTION reject_lab_execution_event_mutation() RETURNS trigger AS $$
            BEGIN RAISE EXCEPTION 'Lab execution events are append-only'; END;
            $$ LANGUAGE plpgsql
        """)
        op.execute("""
            CREATE TRIGGER lab_execution_events_reject_mutation
            BEFORE UPDATE OR DELETE ON lab_execution_events
            FOR EACH ROW EXECUTE FUNCTION reject_lab_execution_event_mutation()
        """)
    else:
        raise RuntimeError(f"Lab event immutability is unsupported for database dialect {dialect!r}")


def downgrade() -> None:
    raise RuntimeError("Lab execution history is an audit boundary; restore a verified database backup instead.")
