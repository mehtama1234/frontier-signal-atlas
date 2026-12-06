"""Persist immutable operator dispositions for replay pairs.

Revision ID: 0044_lab_replay_disposition
Revises: 0043_operator_lab_replay
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0044_lab_replay_disposition"
down_revision: Union[str, None] = "0043_operator_lab_replay"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "lab_execution_dispositions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("source_execution_id", sa.String(), sa.ForeignKey("lab_execution_jobs.id"), nullable=False),
        sa.Column("replay_execution_id", sa.String(), sa.ForeignKey("lab_execution_jobs.id"), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("outcome", sa.String(), nullable=False),
        sa.Column("rationale", sa.String(), nullable=False),
        sa.Column("source_metrics_sha256", sa.String(), nullable=True),
        sa.Column("replay_metrics_sha256", sa.String(), nullable=True),
        sa.UniqueConstraint("source_execution_id", name="uq_lab_disposition_source_execution"),
    )
    for column in ("source_execution_id", "replay_execution_id", "tenant_id"):
        op.create_index(f"ix_lab_execution_dispositions_{column}", "lab_execution_dispositions", [column])
    dialect = op.get_bind().dialect.name
    if dialect == "sqlite":
        op.execute("""
            CREATE TRIGGER lab_execution_dispositions_reject_update
            BEFORE UPDATE ON lab_execution_dispositions
            BEGIN SELECT RAISE(ABORT, 'Lab execution dispositions are append-only'); END
        """)
        op.execute("""
            CREATE TRIGGER lab_execution_dispositions_reject_delete
            BEFORE DELETE ON lab_execution_dispositions
            BEGIN SELECT RAISE(ABORT, 'Lab execution dispositions are append-only'); END
        """)
    elif dialect == "postgresql":
        op.execute("""
            CREATE FUNCTION reject_lab_execution_disposition_mutation() RETURNS trigger AS $$
            BEGIN RAISE EXCEPTION 'Lab execution dispositions are append-only'; END;
            $$ LANGUAGE plpgsql
        """)
        op.execute("""
            CREATE TRIGGER lab_execution_dispositions_reject_mutation
            BEFORE UPDATE OR DELETE ON lab_execution_dispositions
            FOR EACH ROW EXECUTE FUNCTION reject_lab_execution_disposition_mutation()
        """)
    else:
        raise RuntimeError(f"Lab disposition immutability is unsupported for database dialect {dialect!r}")


def downgrade() -> None:
    raise RuntimeError("Lab outcome dispositions are audit evidence; restore a verified database backup to roll back.")
