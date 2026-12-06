"""Link operator-approved retries to their uncertain source execution.

Revision ID: 0043_operator_lab_replay
Revises: 0042_lab_rpc_recovery
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0043_operator_lab_replay"
down_revision: Union[str, None] = "0042_lab_rpc_recovery"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("lab_execution_jobs", sa.Column("replay_of_execution_id", sa.String(), nullable=True))
    op.create_index("ix_lab_execution_jobs_replay_of_execution_id", "lab_execution_jobs", ["replay_of_execution_id"])


def downgrade() -> None:
    raise RuntimeError("Lab replay lineage is operational evidence; restore a verified backup to roll back.")
