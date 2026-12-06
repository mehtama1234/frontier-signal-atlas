"""Persist bounded lab execution queue jobs and worker leases.

Revision ID: 0039_lab_execution_jobs
Revises: 0038_lab_execution_lifecycle
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0039_lab_execution_jobs"
down_revision: Union[str, None] = "0038_lab_execution_lifecycle"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "lab_execution_queue_state",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("updated_at", sa.Float(), nullable=False),
        sa.Column("active_execution_id", sa.String(), nullable=True),
        sa.Column("active_lease_expires_at", sa.Float(), nullable=True),
    )
    op.bulk_insert(
        sa.table("lab_execution_queue_state", sa.column("id", sa.Integer()), sa.column("updated_at", sa.Float()),
                 sa.column("active_execution_id", sa.String()), sa.column("active_lease_expires_at", sa.Float())),
        [{"id": 1, "updated_at": 0.0, "active_execution_id": None, "active_lease_expires_at": None}],
    )
    op.create_table(
        "lab_execution_jobs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("lab_id", sa.String(), sa.ForeignKey("lab_definitions.id"), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("available_at", sa.Float(), nullable=False),
        sa.Column("lease_expires_at", sa.Float(), nullable=True),
        sa.Column("lease_token", sa.String(), nullable=True),
        sa.Column("updated_at", sa.Float(), nullable=False),
        sa.Column("last_error", sa.String(), nullable=True),
    )
    for column in ("lab_id", "tenant_id", "status", "available_at", "lease_expires_at"):
        op.create_index(f"ix_lab_execution_jobs_{column}", "lab_execution_jobs", [column])


def downgrade() -> None:
    raise RuntimeError("Lab queue lease state is operational evidence; restore a verified backup to roll back.")
