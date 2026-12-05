"""Append tenant-scoped pins for follow-up evidence on open outcomes.

Revision ID: 0016_outcome_evidence_pins
Revises: 0015_decision_run_tenants
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0016_outcome_evidence_pins"
down_revision: Union[str, None] = "0015_decision_run_tenants"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    op.create_table(
        "extraction_outcome_evidence_pins",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("run_id", sa.String(), nullable=False),
        sa.Column("opening_sample_id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["run_id", "opening_sample_id"],
            ["extraction_outcome_observations.run_id", "extraction_outcome_observations.sample_id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_extraction_outcome_evidence_run_opening",
        "extraction_outcome_evidence_pins",
        ["run_id", "opening_sample_id"],
    )
    op.create_index(
        "ix_extraction_outcome_evidence_tenant",
        "extraction_outcome_evidence_pins",
        ["tenant_id"],
    )


def downgrade() -> None:
    raise RuntimeError("Outcome evidence pins are append-only audit records; restore a verified database backup instead.")
