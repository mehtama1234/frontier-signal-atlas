"""Persist the configured AgentOS tenant capacity policy.

Revision ID: 0030_tenant_capacity_policy
Revises: 0029_tenant_agent_slots
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0030_tenant_capacity_policy"
down_revision: Union[str, None] = "0029_tenant_agent_slots"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("agent_scheduler_state")}
    if "tenant_concurrency_limit" not in columns:
        # Zero means disabled. Startup records the configured shared policy.
        op.add_column("agent_scheduler_state", sa.Column(
            "tenant_concurrency_limit", sa.Integer(), nullable=False, server_default="0",
        ))


def downgrade() -> None:
    raise RuntimeError("AgentOS scheduler policy is operational history; restore a verified database backup instead.")
