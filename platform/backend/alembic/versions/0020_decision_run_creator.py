"""Record extraction decision authors for independent sign-off.

Revision ID: 0020_decision_run_creator
Revises: 0019_local_kpi_outcomes
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0020_decision_run_creator"
down_revision: Union[str, None] = "0019_local_kpi_outcomes"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("extraction_decision_runs")}
    if "created_by" not in columns:
        op.add_column("extraction_decision_runs", sa.Column("created_by", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Creator attribution is an append-only review boundary; restore a verified database backup instead.")
