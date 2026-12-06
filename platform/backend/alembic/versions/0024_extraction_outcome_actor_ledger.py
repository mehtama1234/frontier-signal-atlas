"""Persist outcome ownership and recorder attribution as immutable columns.

Revision ID: 0024_outcome_actor_ledger
Revises: 0023_watchlist_tenant
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0024_outcome_actor_ledger"
down_revision: Union[str, None] = "0023_watchlist_tenant"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table = "extraction_outcome_observations"
    columns = {column["name"] for column in inspector.get_columns(table)}
    if "tenant_id" not in columns:
        op.add_column(table, sa.Column("tenant_id", sa.String(), nullable=True))
    if "recorded_by" not in columns:
        op.add_column(table, sa.Column("recorded_by", sa.String(), nullable=True))

    rows = sa.table(
        table,
        sa.column("run_id", sa.String()),
        sa.column("sample_id", sa.String()),
        sa.column("tenant_id", sa.String()),
        sa.column("recorded_by", sa.String()),
    )
    runs = sa.table(
        "extraction_decision_runs",
        sa.column("id", sa.String()),
        sa.column("tenant_id", sa.String()),
    )
    for row in bind.execute(sa.text(
        "SELECT run_id, sample_id FROM extraction_outcome_observations "
        "WHERE tenant_id IS NULL OR recorded_by IS NULL"
    )):
        owner = bind.execute(sa.select(runs.c.tenant_id).where(runs.c.id == row.run_id)).scalar_one_or_none()
        bind.execute(
            rows.update()
            .where(rows.c.run_id == row.run_id, rows.c.sample_id == row.sample_id)
            .values(tenant_id=owner or "legacy")
        )

    indexes = {index["name"] for index in sa.inspect(bind).get_indexes(table)}
    if "ix_extraction_outcome_observations_tenant_id" not in indexes:
        op.create_index("ix_extraction_outcome_observations_tenant_id", table, ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Outcome ownership and actor history are append-only audit metadata; restore a verified database backup instead.")
