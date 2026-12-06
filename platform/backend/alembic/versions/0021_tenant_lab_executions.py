"""Store each lab execution as tenant-owned history.

Revision ID: 0021_tenant_lab_executions
Revises: 0020_decision_run_creator
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0021_tenant_lab_executions"
down_revision: Union[str, None] = "0020_decision_run_creator"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    op.create_table(
        "lab_execution_records",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("lab_id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("metrics_json", sa.JSON(), nullable=False),
        sa.Column("takeaway", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(["lab_id"], ["lab_definitions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_lab_execution_records_lab_id", "lab_execution_records", ["lab_id"])
    op.create_index("ix_lab_execution_records_tenant_id", "lab_execution_records", ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Lab execution history is an audit record; restore a verified database backup instead.")
