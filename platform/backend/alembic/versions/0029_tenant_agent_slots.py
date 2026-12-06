"""Add optional tenant-scoped AgentOS concurrency slots.

Revision ID: 0029_tenant_agent_slots
Revises: 0028_shared_atlas_actor
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0029_tenant_agent_slots"
down_revision: Union[str, None] = "0028_shared_atlas_actor"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    if "agent_tenant_job_coordinator" not in sa.inspect(op.get_bind()).get_table_names():
        op.create_table(
            "agent_tenant_job_coordinator",
            sa.Column("tenant_id", sa.String(), nullable=False),
            sa.Column("lock_id", sa.Integer(), nullable=False),
            sa.PrimaryKeyConstraint("tenant_id", "lock_id"),
        )


def downgrade() -> None:
    raise RuntimeError("AgentOS tenant coordination state is operational history; restore a verified database backup instead.")
