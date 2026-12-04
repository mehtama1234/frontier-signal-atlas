"""Link Atlas watchlist candidates to accepted hardware evidence reviews.

Revision ID: 0009_hardware_candidate_links
Revises: 0008_hardware_evidence_bundles
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0009_hardware_candidate_links"
down_revision: Union[str, None] = "0008_hardware_evidence_bundles"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "hardware_evidence_candidate_links",
        sa.Column("observation_id", sa.String(), nullable=False),
        sa.Column("bundle_id", sa.String(), nullable=False),
        sa.Column("review_id", sa.String(), nullable=False),
        sa.Column("bundle_sha256", sa.String(), nullable=False),
        sa.Column("verification_report_sha256", sa.String(), nullable=False),
        sa.Column("evidence_class", sa.String(), nullable=False),
        sa.Column("linked_by", sa.String(), nullable=False),
        sa.Column("request_key", sa.String(), nullable=False),
        sa.Column("request_sha256", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["observation_id"], ["watchlist_observations.id"]),
        sa.ForeignKeyConstraint(["bundle_id"], ["hardware_evidence_bundles.id"]),
        sa.ForeignKeyConstraint(["review_id"], ["hardware_evidence_reviews.id"]),
        sa.PrimaryKeyConstraint("observation_id"),
    )
    op.create_index(
        "ix_hardware_evidence_candidate_links_bundle_id",
        "hardware_evidence_candidate_links", ["bundle_id"], unique=False,
    )
    op.create_index(
        "ix_hardware_evidence_candidate_links_review_id",
        "hardware_evidence_candidate_links", ["review_id"], unique=False,
    )
    op.create_index(
        "ix_hardware_evidence_candidate_links_request_key",
        "hardware_evidence_candidate_links", ["request_key"], unique=True,
    )


def downgrade() -> None:
    raise RuntimeError("Hardware evidence candidate links are append-only; restore a verified database backup instead.")
