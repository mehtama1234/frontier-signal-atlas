"""Add community workspace sync, jargon clarity flags, annotations, and export kit audit tables.

Revision ID: 0049_community_dossiers_and_workspace
Revises: 0048_atlas_feedback
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0049_community_dossiers_and_workspace"
down_revision: Union[str, None] = "0048_atlas_feedback"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    existing = set(sa.inspect(op.get_bind()).get_table_names())
    if "community_workspace_items" not in existing:
        op.create_table(
            "community_workspace_items",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("principal_id", sa.String(200), nullable=False),
            sa.Column("tenant_id", sa.String(200), nullable=False),
            sa.Column("item_kind", sa.String(32), nullable=False),
            sa.Column("target_id", sa.String(240), nullable=False),
            sa.Column("note", sa.Text(), nullable=False, server_default=""),
            sa.Column("role_lens", sa.String(32), nullable=False, server_default="reader"),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("principal_id", "tenant_id", "item_kind", "target_id", name="uq_workspace_principal_target"),
        )
        op.create_index("ix_community_workspace_principal_tenant", "community_workspace_items", ["principal_id", "tenant_id"])

    if "community_clarity_flags" not in existing:
        op.create_table(
            "community_clarity_flags",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("field_id", sa.String(160), nullable=False),
            sa.Column("section_key", sa.String(80), nullable=False),
            sa.Column("flagged_phrase", sa.String(240), nullable=False),
            sa.Column("suggested_plain_wording", sa.Text(), nullable=False, server_default=""),
            sa.Column("reporter_id", sa.String(200), nullable=False),
            sa.Column("tenant_id", sa.String(200), nullable=False),
            sa.Column("status", sa.String(32), nullable=False, server_default="open"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_community_clarity_flags_field", "community_clarity_flags", ["field_id"])

    if "community_annotations" not in existing:
        op.create_table(
            "community_annotations",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("field_id", sa.String(160), nullable=False),
            sa.Column("anchor_key", sa.String(120), nullable=False),
            sa.Column("kind", sa.String(32), nullable=False),
            sa.Column("body", sa.Text(), nullable=False),
            sa.Column("source_url", sa.String(500), nullable=True),
            sa.Column("author_id", sa.String(200), nullable=False),
            sa.Column("tenant_id", sa.String(200), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_community_annotations_field", "community_annotations", ["field_id"])

    if "export_kit_audits" not in existing:
        op.create_table(
            "export_kit_audits",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("kit_kind", sa.String(64), nullable=False),
            sa.Column("target_id", sa.String(160), nullable=False),
            sa.Column("format", sa.String(32), nullable=False),
            sa.Column("branding_org", sa.String(200), nullable=True),
            sa.Column("actor_id", sa.String(200), nullable=False),
            sa.Column("tenant_id", sa.String(200), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_export_kit_audits_tenant", "export_kit_audits", ["tenant_id"])


def downgrade() -> None:
    op.drop_table("export_kit_audits")
    op.drop_table("community_annotations")
    op.drop_table("community_clarity_flags")
    op.drop_table("community_workspace_items")
