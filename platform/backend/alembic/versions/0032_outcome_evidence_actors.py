"""Record mapped actors for extraction follow-up evidence and reviews.

Revision ID: 0032_outcome_evidence_actors
Revises: 0031_local_kpi_outcome_actor
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0032_outcome_evidence_actors"
down_revision: Union[str, None] = "0031_local_kpi_outcome_actor"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pin_columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("extraction_outcome_evidence_pins")}
    review_columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("extraction_outcome_evidence_reviews")}
    if "submitted_by_actor" not in pin_columns:
        op.add_column("extraction_outcome_evidence_pins", sa.Column("submitted_by_actor", sa.String(), nullable=True))
    if "reviewed_by_actor" not in review_columns:
        op.add_column("extraction_outcome_evidence_reviews", sa.Column("reviewed_by_actor", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Outcome evidence actor history is an audit record; restore a verified database backup instead.")
