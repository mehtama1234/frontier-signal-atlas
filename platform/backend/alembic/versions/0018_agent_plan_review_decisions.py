"""Persist tenant-scoped plan decisions and local simulation authorization.

Revision ID: 0018_agent_plan_review_decisions
Revises: 0017_outcome_evidence_reviews
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0018_agent_plan_review_decisions"
down_revision: Union[str, None] = "0017_outcome_evidence_reviews"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "agent_plan_review_decisions",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("run_id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["department_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("run_id", name="uq_agent_plan_review_decision_run"),
    )
    op.create_index("ix_agent_plan_review_decisions_tenant_id", "agent_plan_review_decisions", ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Plan review decisions are append-only audit records; restore a verified database backup instead.")
