"""Index append-only DecisionOutcome resolution events.

Revision ID: 0014_outcome_resolution_events
Revises: 0013_agentos_active_wall_time
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0014_outcome_resolution_events"
down_revision: Union[str, None] = "0013_agentos_active_wall_time"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    table = "extraction_outcome_observations"
    if "resolves_sample_id" not in {column["name"] for column in inspector.get_columns(table)}:
        op.add_column(table, sa.Column("resolves_sample_id", sa.String(), nullable=True))
    if "uq_extraction_outcome_resolution_target" not in {
        index["name"] for index in sa.inspect(op.get_bind()).get_indexes(table)
    }:
        op.create_index(
            "uq_extraction_outcome_resolution_target",
            table,
            ["run_id", "resolves_sample_id"],
            unique=True,
        )


def downgrade() -> None:
    raise RuntimeError("DecisionOutcome history is append-only; restore a verified database backup instead.")
