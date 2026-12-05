"""Record mapped actor for new tenant-local KPI outcomes.

Revision ID: 0031_local_kpi_outcome_actor
Revises: 0030_tenant_capacity_policy
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0031_local_kpi_outcome_actor"
down_revision: Union[str, None] = "0030_tenant_capacity_policy"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("local_kpi_outcomes")}
    if "evaluated_by" not in columns:
        # Keep historical outcomes unknown; the payload's legacy display field is not authoritative identity.
        op.add_column("local_kpi_outcomes", sa.Column("evaluated_by", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("KPI outcome actor history is an audit record; restore a verified database backup instead.")
