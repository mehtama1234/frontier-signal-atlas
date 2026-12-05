"""Bind blinded extraction sessions to tenant and mapped reviewer.

Revision ID: 0033_blind_session_ownership
Revises: 0032_outcome_evidence_actors
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0033_blind_session_ownership"
down_revision: Union[str, None] = "0032_outcome_evidence_actors"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("extraction_blind_sessions")}
    if "tenant_id" not in columns:
        op.add_column("extraction_blind_sessions", sa.Column("tenant_id", sa.String(), nullable=True))
    if "authenticated_reviewer_id" not in columns:
        op.add_column("extraction_blind_sessions", sa.Column("authenticated_reviewer_id", sa.String(), nullable=True))
    op.execute(sa.text("""
        UPDATE extraction_blind_sessions
        SET tenant_id = (
            SELECT extraction_decision_runs.tenant_id
            FROM extraction_decision_runs
            WHERE extraction_decision_runs.id = extraction_blind_sessions.run_id
        )
        WHERE tenant_id IS NULL
    """))
    with op.batch_alter_table("extraction_blind_sessions") as batch_op:
        batch_op.alter_column("tenant_id", existing_type=sa.String(), nullable=False)
    indexes = {index["name"] for index in sa.inspect(op.get_bind()).get_indexes("extraction_blind_sessions")}
    if "ix_extraction_blind_sessions_tenant_id" not in indexes:
        op.create_index("ix_extraction_blind_sessions_tenant_id", "extraction_blind_sessions", ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Blind review ownership is an audit boundary; restore a verified database backup instead.")
