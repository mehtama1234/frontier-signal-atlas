"""Persist lab RPC failure class and recovery decision.

Revision ID: 0042_lab_rpc_recovery
Revises: 0041_lab_queue_drain
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0042_lab_rpc_recovery"
down_revision: Union[str, None] = "0041_lab_queue_drain"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("lab_execution_jobs", sa.Column("last_failure_class", sa.String(), nullable=True))
    op.add_column("lab_execution_jobs", sa.Column(
        "recovery_state", sa.String(), nullable=False, server_default="none",
    ))


def downgrade() -> None:
    raise RuntimeError("Lab RPC recovery decisions are operational evidence; restore a verified backup to roll back.")
