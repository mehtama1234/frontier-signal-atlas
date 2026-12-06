"""Retain verified lab audit archives and independent review decisions.

Revision ID: 0045_lab_audit_review_packets
Revises: 0044_lab_replay_disposition
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0045_lab_audit_review_packets"
down_revision: Union[str, None] = "0044_lab_replay_disposition"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _immutability(table: str, trigger: str, function: str) -> None:
    dialect = op.get_bind().dialect.name
    if dialect == "sqlite":
        op.execute(f"CREATE TRIGGER {trigger}_update BEFORE UPDATE ON {table} BEGIN SELECT RAISE(ABORT, '{table} are append-only'); END")
        op.execute(f"CREATE TRIGGER {trigger}_delete BEFORE DELETE ON {table} BEGIN SELECT RAISE(ABORT, '{table} are append-only'); END")
    elif dialect == "postgresql":
        op.execute(f"CREATE FUNCTION {function}() RETURNS trigger AS $$ BEGIN RAISE EXCEPTION '{table} are append-only'; END; $$ LANGUAGE plpgsql")
        op.execute(f"CREATE TRIGGER {trigger} BEFORE UPDATE OR DELETE ON {table} FOR EACH ROW EXECUTE FUNCTION {function}()")
    else:
        raise RuntimeError(f"Lab audit packet immutability is unsupported for database dialect {dialect!r}")


def upgrade() -> None:
    op.create_table(
        "lab_audit_review_packets",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("uploaded_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("archive_sha256", sa.String(), nullable=False),
        sa.Column("payload_sha256", sa.String(), nullable=False),
        sa.Column("manifest_sha256", sa.String(), nullable=False),
        sa.Column("evidence_class", sa.String(), nullable=False),
        sa.Column("report_json", sa.JSON(), nullable=False),
        sa.Column("report_sha256", sa.String(), nullable=False),
        sa.Column("archive_json", sa.Text(), nullable=False),
        sa.Column("entry_count", sa.Integer(), nullable=False),
        sa.Column("truncated", sa.Boolean(), nullable=False),
        sa.UniqueConstraint("tenant_id", "archive_sha256", name="uq_lab_audit_packet_tenant_archive"),
    )
    op.create_index("ix_lab_audit_review_packets_tenant_id", "lab_audit_review_packets", ["tenant_id"])
    op.create_table(
        "lab_audit_review_decisions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("packet_id", sa.String(), sa.ForeignKey("lab_audit_review_packets.id"), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("reviewer", sa.String(), nullable=False),
        sa.Column("decision", sa.String(), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("packet_sha256", sa.String(), nullable=False),
        sa.Column("report_sha256", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
    )
    for column in ("packet_id", "tenant_id"):
        op.create_index(f"ix_lab_audit_review_decisions_{column}", "lab_audit_review_decisions", [column])
    _immutability("lab_audit_review_packets", "lab_audit_review_packet_guard", "reject_lab_audit_review_packet_mutation")
    _immutability("lab_audit_review_decisions", "lab_audit_review_decision_guard", "reject_lab_audit_review_decision_mutation")


def downgrade() -> None:
    raise RuntimeError("Lab audit review packets and decisions are append-only audit records; restore a verified database backup to roll back.")
