"""Persist cooperative AgentOS cancellation requests.

Revision ID: 0003_agent_run_cancellation
Revises: 0002_provider_call_audit
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_agent_run_cancellation"
down_revision: Union[str, None] = "0002_provider_call_audit"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "agent_run_cancellation_requests",
        sa.Column("run_id", sa.String(), nullable=False),
        sa.Column("requested_at", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["department_runs.id"]),
        sa.PrimaryKeyConstraint("run_id"),
    )


def downgrade() -> None:
    raise RuntimeError("Cancellation requests are audit records; restore a backup instead of downgrading.")
