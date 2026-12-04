"""Bind AgentOS execution records to tenants and add fair queue state.

Revision ID: 0011_agentos_tenants_fair_dispatch
Revises: 0010_atlas_tenant_isolation
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0011_agentos_tenants_fair_dispatch"
down_revision: Union[str, None] = "0010_atlas_tenant_isolation"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

RUN_OWNED_TABLES = (
    "agent_run_jobs", "work_nodes", "platform_contract_records",
    "provider_call_attempts", "provider_call_results", "agent_run_cancellation_requests",
)


def upgrade() -> None:
    tenant_tables = ("department_runs", *RUN_OWNED_TABLES)
    inspector = sa.inspect(op.get_bind())
    for table in tenant_tables:
        if "tenant_id" not in {column["name"] for column in inspector.get_columns(table)}:
            op.add_column(table, sa.Column("tenant_id", sa.String(), nullable=True))

    op.execute(sa.text("UPDATE department_runs SET tenant_id = 'legacy' WHERE tenant_id IS NULL"))
    for table in RUN_OWNED_TABLES:
        op.execute(sa.text(f"""
            UPDATE {table} SET tenant_id = COALESCE(
                (SELECT department_runs.tenant_id FROM department_runs WHERE department_runs.id = {table}.run_id),
                'legacy'
            ) WHERE tenant_id IS NULL
        """))

    bind = op.get_bind()
    for table in RUN_OWNED_TABLES:
        mismatch = bind.execute(sa.text(f"""
            SELECT {table}.run_id FROM {table}
            JOIN department_runs ON department_runs.id = {table}.run_id
            WHERE {table}.tenant_id != department_runs.tenant_id LIMIT 1
        """)).first()
        if mismatch:
            raise RuntimeError(f"AgentOS tenant backfill found a {table}/run ownership mismatch")

    for table in tenant_tables:
        with op.batch_alter_table(table) as batch:
            batch.alter_column("tenant_id", existing_type=sa.String(), nullable=False)

    inspector = sa.inspect(op.get_bind())
    if "agent_scheduler_state" not in inspector.get_table_names():
        op.create_table(
            "agent_scheduler_state",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("last_tenant_id", sa.String(), nullable=True),
            sa.Column("updated_at", sa.Float(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
    bind.execute(sa.text(
        "INSERT INTO agent_scheduler_state (id, last_tenant_id, updated_at) "
        "SELECT 1, NULL, 0 WHERE NOT EXISTS "
        "(SELECT 1 FROM agent_scheduler_state WHERE id = 1)"
    ))

    inspector = sa.inspect(op.get_bind())
    for table in tenant_tables:
        index_name = f"ix_{table}_tenant_id"
        if index_name not in {index["name"] for index in inspector.get_indexes(table)}:
            op.create_index(index_name, table, ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("AgentOS tenant ownership and dispatch history are append-only; restore a verified database backup instead.")
