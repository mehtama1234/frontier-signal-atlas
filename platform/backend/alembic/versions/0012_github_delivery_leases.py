"""Persist authenticated GitHub webhook delivery claims and recovery leases.

Revision ID: 0012_github_delivery
Revises: 0011_agentos_tenant_fair
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0012_github_delivery"
down_revision: Union[str, None] = "0011_agentos_tenant_fair"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "github_workflow_deliveries",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("payload_sha256", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("lease_expires_at", sa.Float(), nullable=True),
        sa.Column("response_status", sa.Integer(), nullable=True),
        sa.Column("response_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.Float(), nullable=False),
        sa.Column("updated_at", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    raise RuntimeError("GitHub delivery receipts are append-only; restore a verified database backup instead.")
