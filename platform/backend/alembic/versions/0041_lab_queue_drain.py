"""Persist operator-controlled lab queue drain state.

Revision ID: 0041_lab_queue_drain
Revises: 0040_fair_lab_queue_dispatch
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0041_lab_queue_drain"
down_revision: Union[str, None] = "0040_fair_lab_queue_dispatch"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("lab_execution_queue_state", sa.Column(
        "drain_mode", sa.String(), nullable=False, server_default="serving",
    ))
    op.add_column("lab_execution_queue_state", sa.Column("drain_requested_at", sa.Float(), nullable=True))
    op.add_column("lab_execution_queue_state", sa.Column("drain_requested_by", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Lab queue drain state is operational history; restore a verified backup to roll back.")
