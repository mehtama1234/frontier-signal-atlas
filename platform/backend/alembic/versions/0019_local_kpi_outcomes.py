"""Add tenant-private reviewed local KPI rules and outcomes.

Revision ID: 0019_local_kpi_outcomes
Revises: 0018_agent_plan_review_decisions
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0019_local_kpi_outcomes"
down_revision: Union[str, None] = "0018_agent_plan_review_decisions"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "local_kpi_rules",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("authored_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("rule_sha256", sa.String(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_local_kpi_rules_tenant_id", "local_kpi_rules", ["tenant_id"])
    op.create_table(
        "local_kpi_rule_reviews",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("rule_id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("rule_sha256", sa.String(), nullable=False),
        sa.Column("decision", sa.String(), nullable=False),
        sa.Column("reviewer", sa.String(), nullable=False),
        sa.Column("rationale", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["rule_id"], ["local_kpi_rules.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("rule_id", name="uq_local_kpi_rule_review"),
    )
    op.create_index("ix_local_kpi_rule_reviews_rule_id", "local_kpi_rule_reviews", ["rule_id"])
    op.create_index("ix_local_kpi_rule_reviews_tenant_id", "local_kpi_rule_reviews", ["tenant_id"])
    op.create_table(
        "local_kpi_outcomes",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("rule_id", sa.String(), nullable=False),
        sa.Column("benchmark_id", sa.String(), nullable=False),
        sa.Column("request_key", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("outcome_sha256", sa.String(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["benchmark_id"], ["platform_contract_records.id"]),
        sa.ForeignKeyConstraint(["rule_id"], ["local_kpi_rules.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "request_key", name="uq_local_kpi_outcome_request"),
    )
    op.create_index("ix_local_kpi_outcomes_rule_id", "local_kpi_outcomes", ["rule_id"])
    op.create_index("ix_local_kpi_outcomes_tenant_id", "local_kpi_outcomes", ["tenant_id"])
    op.create_table(
        "local_kpi_outcome_reviews",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("outcome_id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("outcome_sha256", sa.String(), nullable=False),
        sa.Column("decision", sa.String(), nullable=False),
        sa.Column("reviewer", sa.String(), nullable=False),
        sa.Column("rationale", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["outcome_id"], ["local_kpi_outcomes.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("outcome_id", name="uq_local_kpi_outcome_review"),
    )
    op.create_index("ix_local_kpi_outcome_reviews_outcome_id", "local_kpi_outcome_reviews", ["outcome_id"])
    op.create_index("ix_local_kpi_outcome_reviews_tenant_id", "local_kpi_outcome_reviews", ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Local KPI mappings and outcomes are append-only audit records; restore a verified database backup instead.")
