"""Record mapped actor for AgentOS launches and cancellation requests.

Revision ID: 0022_agent_run_actor_attribution
Revises: 0021_tenant_lab_executions
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0022_agent_run_actor_attribution"
down_revision: Union[str, None] = "0021_tenant_lab_executions"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    for table, column in (
        ("department_runs", "created_by"),
        ("agent_run_cancellation_requests", "requested_by"),
    ):
        columns = {item["name"] for item in sa.inspect(op.get_bind()).get_columns(table)}
        if column not in columns:
            op.add_column(table, sa.Column(column, sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("AgentOS actor attribution is an audit boundary; restore a verified database backup instead.")
