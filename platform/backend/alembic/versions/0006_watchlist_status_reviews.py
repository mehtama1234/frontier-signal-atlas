"""Append-only authenticated watchlist status review history.

Revision ID: 0006_watchlist_status_reviews
Revises: 0005_agent_job_coordinator
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0006_watchlist_status_reviews"
down_revision: Union[str, None] = "0005_agent_job_coordinator"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "watchlist_status_reviews",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("signal_id", sa.String(), nullable=False),
        sa.Column("previous_status", sa.String(), nullable=False),
        sa.Column("new_status", sa.String(), nullable=False),
        sa.Column("reviewer", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["signal_id"], ["watchlist_signals.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_watchlist_status_reviews_signal_id",
        "watchlist_status_reviews", ["signal_id"], unique=False,
    )


def downgrade() -> None:
    raise RuntimeError("Watchlist status review history is append-only audit records; restore a verified database backup instead.")
