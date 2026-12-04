"""Link candidate watchlist observations to verified AgentOS plan-review runs.

Revision ID: 0007_watchlist_agent_run_links
Revises: 0006_watchlist_status_reviews
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0007_watchlist_agent_run_links"
down_revision: Union[str, None] = "0006_watchlist_status_reviews"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "watchlist_agent_run_links",
        sa.Column("observation_id", sa.String(), nullable=False),
        sa.Column("agent_run_id", sa.String(), nullable=False),
        sa.Column("agent_replay_run_id", sa.String(), nullable=True),
        sa.Column("meaning_review_id", sa.String(), nullable=True),
        sa.Column("source_sha256", sa.String(), nullable=True),
        sa.Column("execution_plan_sha256", sa.String(), nullable=False),
        sa.Column("decision_receipt_sha256", sa.String(), nullable=False),
        sa.Column("replay_input_sha256", sa.String(), nullable=True),
        sa.Column("replay_comparison_sha256", sa.String(), nullable=True),
        sa.Column("reviewer", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["observation_id"], ["watchlist_observations.id"]),
        sa.ForeignKeyConstraint(["agent_run_id"], ["department_runs.id"]),
        sa.ForeignKeyConstraint(["agent_replay_run_id"], ["department_runs.id"]),
        sa.ForeignKeyConstraint(["meaning_review_id"], ["meaning_reviews.id"]),
        sa.PrimaryKeyConstraint("observation_id"),
    )
    op.create_index(
        "ix_watchlist_agent_run_links_agent_run_id",
        "watchlist_agent_run_links", ["agent_run_id"], unique=False,
    )


def downgrade() -> None:
    raise RuntimeError("Watchlist AgentOS run links are append-only audit history; restore a verified database backup instead.")
