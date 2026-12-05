"""Scope manual Watchlist status overrides to each tenant.

Revision ID: 0023_tenant_watchlist_status_overrides
Revises: 0022_agent_run_actor_attribution
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0023_tenant_watchlist_status_overrides"
down_revision: Union[str, None] = "0022_agent_run_actor_attribution"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    table = "watchlist_status_reviews"
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns(table)}
    if "tenant_id" not in columns:
        op.add_column(table, sa.Column("tenant_id", sa.String(), nullable=True))
    indexes = {index["name"] for index in sa.inspect(op.get_bind()).get_indexes(table)}
    if "ix_watchlist_status_reviews_tenant_id" not in indexes:
        op.create_index("ix_watchlist_status_reviews_tenant_id", table, ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Watchlist status review history is an append-only audit record; restore a verified database backup instead.")
