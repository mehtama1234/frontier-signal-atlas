"""Add append-only external provider call audit rows.

Revision ID: 0002_provider_call_audit
Revises: 52064225bfd4
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_provider_call_audit"
down_revision: Union[str, None] = "52064225bfd4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "provider_call_attempts",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("run_id", sa.String(), nullable=False),
        sa.Column("budget_contract_sha256", sa.String(), nullable=False),
        sa.Column("attempt_index", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["department_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("run_id", "attempt_index", name="uq_provider_attempt_run_index"),
    )
    op.create_index("ix_provider_call_attempts_run_id", "provider_call_attempts", ["run_id"])
    op.create_table(
        "provider_call_results",
        sa.Column("attempt_id", sa.String(), nullable=False),
        sa.Column("run_id", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("duration_seconds", sa.Float(), nullable=False),
        sa.Column("duration_source", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["attempt_id"], ["provider_call_attempts.id"]),
        sa.ForeignKeyConstraint(["run_id"], ["department_runs.id"]),
        sa.PrimaryKeyConstraint("attempt_id"),
    )
    op.create_index("ix_provider_call_results_run_id", "provider_call_results", ["run_id"])


def downgrade() -> None:
    op.drop_index("ix_provider_call_results_run_id", table_name="provider_call_results")
    op.drop_table("provider_call_results")
    op.drop_index("ix_provider_call_attempts_run_id", table_name="provider_call_attempts")
    op.drop_table("provider_call_attempts")
