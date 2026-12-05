"""Bind extraction decisions and outcomes to their owner's tenant.

Revision ID: 0015_decision_run_tenants
Revises: 0014_outcome_resolution_events
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0015_decision_run_tenants"
down_revision: Union[str, None] = "0014_outcome_resolution_events"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    table = "extraction_decision_runs"
    columns = {column["name"] for column in inspector.get_columns(table)}
    if "tenant_id" not in columns:
        op.add_column(table, sa.Column("tenant_id", sa.String(), nullable=True))
    op.execute(sa.text("UPDATE extraction_decision_runs SET tenant_id = 'legacy' WHERE tenant_id IS NULL"))
    if "ix_extraction_decision_runs_tenant_id" not in {
        index["name"] for index in sa.inspect(op.get_bind()).get_indexes(table)
    }:
        op.create_index("ix_extraction_decision_runs_tenant_id", table, ["tenant_id"])
    with op.batch_alter_table(table) as batch:
        batch.alter_column("tenant_id", existing_type=sa.String(), nullable=False)


def downgrade() -> None:
    raise RuntimeError("Decision ownership is an append-only audit record boundary; restore a verified database backup instead.")
