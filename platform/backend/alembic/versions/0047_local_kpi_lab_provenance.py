"""Pin independently reviewed lab packet context to reviewed KPI outcomes.

Revision ID: 0047_local_kpi_lab_provenance
Revises: 0046_lab_audit_disposition_links
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0047_local_kpi_lab_provenance"
down_revision: Union[str, None] = "0046_lab_audit_disposition_links"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "local_kpi_lab_provenance_links",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("outcome_id", sa.String(), sa.ForeignKey("local_kpi_outcomes.id"), nullable=False),
        sa.Column("packet_id", sa.String(), sa.ForeignKey("lab_audit_review_packets.id"), nullable=False),
        sa.Column("packet_sha256", sa.String(), nullable=False),
        sa.Column("report_sha256", sa.String(), nullable=False),
        sa.Column("packet_review_id", sa.String(), sa.ForeignKey("lab_audit_review_decisions.id"), nullable=False),
        sa.Column("packet_review_sha256", sa.String(), nullable=False),
        sa.Column("outcome_sha256", sa.String(), nullable=False),
        sa.Column("outcome_review_id", sa.String(), sa.ForeignKey("local_kpi_outcome_reviews.id"), nullable=False),
        sa.Column("outcome_review_sha256", sa.String(), nullable=False),
        sa.Column("linked_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("link_sha256", sa.String(), nullable=False),
        sa.UniqueConstraint("tenant_id", "outcome_id", "packet_id", name="uq_local_kpi_lab_provenance"),
    )
    for column in ("tenant_id", "outcome_id", "packet_id", "packet_review_id"):
        op.create_index(f"ix_local_kpi_lab_provenance_links_{column}", "local_kpi_lab_provenance_links", [column])
    dialect = op.get_bind().dialect.name
    if dialect == "sqlite":
        op.execute("CREATE TRIGGER local_kpi_lab_provenance_links_reject_update BEFORE UPDATE ON local_kpi_lab_provenance_links BEGIN SELECT RAISE(ABORT, 'Local KPI lab provenance links are append-only'); END")
        op.execute("CREATE TRIGGER local_kpi_lab_provenance_links_reject_delete BEFORE DELETE ON local_kpi_lab_provenance_links BEGIN SELECT RAISE(ABORT, 'Local KPI lab provenance links are append-only'); END")
    elif dialect == "postgresql":
        op.execute("CREATE FUNCTION reject_local_kpi_lab_provenance_mutation() RETURNS trigger AS $$ BEGIN RAISE EXCEPTION 'Local KPI lab provenance links are append-only'; END; $$ LANGUAGE plpgsql")
        op.execute("CREATE TRIGGER local_kpi_lab_provenance_links_reject_mutation BEFORE UPDATE OR DELETE ON local_kpi_lab_provenance_links FOR EACH ROW EXECUTE FUNCTION reject_local_kpi_lab_provenance_mutation()")
    else:
        raise RuntimeError(f"Local KPI lab provenance immutability is unsupported for database dialect {dialect!r}")


def downgrade() -> None:
    raise RuntimeError("Local KPI lab provenance links are append-only audit records; restore a verified database backup to roll back.")
