"""Persist verified measurement bundles and append-only reviewer decisions.

Revision ID: 0008_hardware_evidence_bundles
Revises: 0007_watchlist_agent_run_links
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0008_hardware_evidence_bundles"
down_revision: Union[str, None] = "0007_watchlist_agent_run_links"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "hardware_evidence_bundles",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("bundle_sha256", sa.String(), nullable=False),
        sa.Column("archive_sha256", sa.String(), nullable=False),
        sa.Column("verification_report_sha256", sa.String(), nullable=False),
        sa.Column("verification_report_json", sa.JSON(), nullable=False),
        sa.Column("evidence_class", sa.String(), nullable=False),
        sa.Column("host_attestation", sa.String(), nullable=False),
        sa.Column("uploaded_by", sa.String(), nullable=False),
        sa.Column("archive_bytes", sa.LargeBinary(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_hardware_evidence_bundles_bundle_sha256",
        "hardware_evidence_bundles", ["bundle_sha256"], unique=True,
    )
    op.create_table(
        "hardware_evidence_reviews",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("bundle_id", sa.String(), nullable=False),
        sa.Column("bundle_sha256", sa.String(), nullable=False),
        sa.Column("verification_report_sha256", sa.String(), nullable=False),
        sa.Column("decision", sa.String(), nullable=False),
        sa.Column("reviewer", sa.String(), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["bundle_id"], ["hardware_evidence_bundles.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_hardware_evidence_reviews_bundle_id",
        "hardware_evidence_reviews", ["bundle_id"], unique=False,
    )


def downgrade() -> None:
    raise RuntimeError("Hardware evidence and review history are append-only; restore a verified database backup instead.")
