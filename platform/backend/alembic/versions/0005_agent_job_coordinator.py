"""Add a PostgreSQL cross-process AgentOS execution gate.

Revision ID: 0005_agent_job_coordinator
Revises: 0004_durable_agent_run_jobs
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0005_agent_job_coordinator"
down_revision: Union[str, None] = "0004_durable_agent_run_jobs"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "agent_job_coordinator",
        sa.Column("lock_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("lock_id"),
    )
    op.execute(sa.text("INSERT INTO agent_job_coordinator (lock_id) VALUES (1)"))


def downgrade() -> None:
    raise RuntimeError("AgentOS coordination state is operational history; restore a backup instead of downgrading.")
