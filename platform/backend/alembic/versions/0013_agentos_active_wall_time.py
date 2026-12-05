"""Persist active run wall-time budget across worker recovery.

Revision ID: 0013_agentos_active_wall_time
Revises: 0012_github_delivery
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0013_agentos_active_wall_time"
down_revision: Union[str, None] = "0012_github_delivery"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("agent_run_jobs", sa.Column("active_started_at", sa.Float(), nullable=True))
    op.add_column("agent_run_jobs", sa.Column("active_wall_time_seconds", sa.Float(), nullable=False, server_default="0"))


def downgrade() -> None:
    raise RuntimeError("AgentOS execution history is operational history; restore a verified database backup instead.")
