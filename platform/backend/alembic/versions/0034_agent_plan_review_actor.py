"""Record the mapped reviewer on AgentOS plan decisions.

Revision ID: 0034_agent_plan_review_actor
Revises: 0033_blind_session_ownership
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0034_agent_plan_review_actor"
down_revision: Union[str, None] = "0033_blind_session_ownership"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("agent_plan_review_decisions")}
    if "reviewed_by_actor" not in columns:
        op.add_column("agent_plan_review_decisions", sa.Column("reviewed_by_actor", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Agent plan reviewer attribution is an audit record; restore a verified database backup instead.")
