"""Append tenant-scoped Meaning Reviews for outcome evidence pins.

Revision ID: 0017_outcome_evidence_reviews
Revises: 0016_outcome_evidence_pins
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0017_outcome_evidence_reviews"
down_revision: Union[str, None] = "0016_outcome_evidence_pins"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "extraction_outcome_evidence_reviews",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("evidence_pin_id", sa.String(), nullable=False),
        sa.Column("run_id", sa.String(), nullable=False),
        sa.Column("opening_sample_id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["evidence_pin_id"], ["extraction_outcome_evidence_pins.id"]),
        sa.ForeignKeyConstraint(["run_id", "opening_sample_id"], ["extraction_outcome_observations.run_id", "extraction_outcome_observations.sample_id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("evidence_pin_id"),
    )
    op.create_index("ix_extraction_outcome_review_run_opening", "extraction_outcome_evidence_reviews", ["run_id", "opening_sample_id"])
    op.create_index("ix_extraction_outcome_review_tenant", "extraction_outcome_evidence_reviews", ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Meaning Reviews are append-only audit records; restore a verified database backup instead.")
