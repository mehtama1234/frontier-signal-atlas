"""Persist AgentOS execution requests and lease state.

Revision ID: 0004_durable_agent_run_jobs
Revises: 0003_agent_run_cancellation
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0004_durable_agent_run_jobs"
down_revision: Union[str, None] = "0003_agent_run_cancellation"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "agent_run_jobs",
        sa.Column("run_id", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("execution_context_json", sa.JSON(), nullable=False),
        sa.Column("context_sha256", sa.String(), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("lease_expires_at", sa.Float(), nullable=True),
        sa.Column("updated_at", sa.Float(), nullable=False),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["run_id"], ["department_runs.id"]),
        sa.PrimaryKeyConstraint("run_id"),
    )
    op.create_index("ix_agent_run_jobs_status_lease", "agent_run_jobs", ["status", "lease_expires_at"])


def downgrade() -> None:
    raise RuntimeError("AgentOS job state is operational history; restore a backup instead of downgrading.")
