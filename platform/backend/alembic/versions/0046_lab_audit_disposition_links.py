"""Bind verified lab audit packets to independently reviewed dispositions.

Revision ID: 0046_lab_audit_disposition_links
Revises: 0045_lab_audit_review_packets
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0046_lab_audit_disposition_links"
down_revision: Union[str, None] = "0045_lab_audit_review_packets"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "lab_audit_disposition_links",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("packet_id", sa.String(), sa.ForeignKey("lab_audit_review_packets.id"), nullable=False),
        sa.Column("disposition_id", sa.String(), sa.ForeignKey("lab_execution_dispositions.id"), nullable=False),
        sa.Column("source_execution_id", sa.String(), nullable=False),
        sa.Column("replay_execution_id", sa.String(), nullable=False),
        sa.Column("linked_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("packet_sha256", sa.String(), nullable=False),
        sa.Column("report_sha256", sa.String(), nullable=False),
        sa.Column("review_decision_id", sa.String(), sa.ForeignKey("lab_audit_review_decisions.id"), nullable=False),
        sa.Column("review_decision_sha256", sa.String(), nullable=False),
        sa.Column("disposition_sha256", sa.String(), nullable=False),
        sa.Column("link_sha256", sa.String(), nullable=False),
        sa.UniqueConstraint("tenant_id", "packet_id", "disposition_id", name="uq_lab_audit_disposition_link"),
    )
    for column in ("tenant_id", "packet_id", "disposition_id", "review_decision_id"):
        op.create_index(f"ix_lab_audit_disposition_links_{column}", "lab_audit_disposition_links", [column])
    dialect = op.get_bind().dialect.name
    if dialect == "sqlite":
        op.execute("CREATE TRIGGER lab_audit_disposition_links_reject_update BEFORE UPDATE ON lab_audit_disposition_links BEGIN SELECT RAISE(ABORT, 'Lab audit disposition links are append-only'); END")
        op.execute("CREATE TRIGGER lab_audit_disposition_links_reject_delete BEFORE DELETE ON lab_audit_disposition_links BEGIN SELECT RAISE(ABORT, 'Lab audit disposition links are append-only'); END")
    elif dialect == "postgresql":
        op.execute("CREATE FUNCTION reject_lab_audit_disposition_link_mutation() RETURNS trigger AS $$ BEGIN RAISE EXCEPTION 'Lab audit disposition links are append-only'; END; $$ LANGUAGE plpgsql")
        op.execute("CREATE TRIGGER lab_audit_disposition_links_reject_mutation BEFORE UPDATE OR DELETE ON lab_audit_disposition_links FOR EACH ROW EXECUTE FUNCTION reject_lab_audit_disposition_link_mutation()")
    else:
        raise RuntimeError(f"Lab audit disposition link immutability is unsupported for database dialect {dialect!r}")


def downgrade() -> None:
    raise RuntimeError("Lab audit disposition links are append-only audit records; restore a verified database backup to roll back.")
