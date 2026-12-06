"""Add tenant-scoped, append-only Atlas feedback proposals and reviews.

Revision ID: 0048_atlas_feedback
Revises: 0047_local_kpi_lab_provenance
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0048_atlas_feedback"
down_revision: Union[str, None] = "0047_local_kpi_lab_provenance"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "atlas_feedback_proposals",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("source_run_id", sa.String(), sa.ForeignKey("department_runs.id"), nullable=False),
        sa.Column("owner_tenant_id", sa.String(200), nullable=False),
        sa.Column("created_by_subject", sa.String(200), nullable=False),
        sa.Column("proposal_sha256", sa.String(64), nullable=False),
        sa.Column("proposal_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("source_run_id", "owner_tenant_id", name="uq_atlas_feedback_run_tenant"),
    )
    op.create_index("ix_atlas_feedback_proposals_source_run_id", "atlas_feedback_proposals", ["source_run_id"])
    op.create_index("ix_atlas_feedback_proposals_owner_tenant_id", "atlas_feedback_proposals", ["owner_tenant_id"])
    op.create_table(
        "atlas_feedback_reviews",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("proposal_id", sa.String(), sa.ForeignKey("atlas_feedback_proposals.id"), nullable=False),
        sa.Column("owner_tenant_id", sa.String(200), nullable=False),
        sa.Column("created_by_subject", sa.String(200), nullable=False),
        sa.Column("decision", sa.String(16), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("proposal_sha256", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("proposal_id", "owner_tenant_id", name="uq_atlas_feedback_review_proposal_tenant"),
    )
    op.create_index("ix_atlas_feedback_reviews_proposal_id", "atlas_feedback_reviews", ["proposal_id"])
    op.create_index("ix_atlas_feedback_reviews_owner_tenant_id", "atlas_feedback_reviews", ["owner_tenant_id"])
    dialect = op.get_bind().dialect.name
    if dialect == "sqlite":
        op.execute("CREATE TRIGGER atlas_feedback_reviews_reject_update BEFORE UPDATE ON atlas_feedback_reviews BEGIN SELECT RAISE(ABORT, 'Atlas feedback reviews are append-only'); END")
        op.execute("CREATE TRIGGER atlas_feedback_reviews_reject_delete BEFORE DELETE ON atlas_feedback_reviews BEGIN SELECT RAISE(ABORT, 'Atlas feedback reviews are append-only'); END")
    elif dialect == "postgresql":
        op.execute("CREATE FUNCTION reject_atlas_feedback_review_mutation() RETURNS trigger AS $$ BEGIN RAISE EXCEPTION 'Atlas feedback reviews are append-only'; END; $$ LANGUAGE plpgsql")
        op.execute("CREATE TRIGGER atlas_feedback_reviews_reject_mutation BEFORE UPDATE OR DELETE ON atlas_feedback_reviews FOR EACH ROW EXECUTE FUNCTION reject_atlas_feedback_review_mutation()")
    else:
        raise RuntimeError(f"Atlas feedback review immutability is unsupported for database dialect {dialect!r}")


def downgrade() -> None:
    raise RuntimeError("Atlas feedback audit records are append-only; restore a verified backup to roll back.")
