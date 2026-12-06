"""Add mapped actors to authenticated platform contract gates.

Revision ID: 0035_platform_contract_actor
Revises: 0034_agent_plan_review_actor
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0035_platform_contract_actor"
down_revision: Union[str, None] = "0034_agent_plan_review_actor"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("platform_contract_records")}
    if "authenticated_actor_id" not in columns:
        op.add_column("platform_contract_records", sa.Column("authenticated_actor_id", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Platform contract actor attribution is an audit record; restore a verified database backup instead.")
