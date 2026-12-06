"""Persist the tenant cursor for fair lab queue dispatch.

Revision ID: 0040_fair_lab_queue_dispatch
Revises: 0039_lab_execution_jobs
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0040_fair_lab_queue_dispatch"
down_revision: Union[str, None] = "0039_lab_execution_jobs"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "lab_execution_queue_state",
        sa.Column("last_served_tenant_id", sa.String(), nullable=True),
    )


def downgrade() -> None:
    raise RuntimeError("Fair queue cursors are operational state; restore a verified backup to roll back.")
