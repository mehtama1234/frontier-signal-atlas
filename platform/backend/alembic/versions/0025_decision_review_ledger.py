"""Persist extraction decision sign-offs in an append-only tenant ledger.

Revision ID: 0025_decision_review_ledger
Revises: 0024_outcome_actor_ledger
"""
from hashlib import sha256
import json
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0025_decision_review_ledger"
down_revision: Union[str, None] = "0024_outcome_actor_ledger"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    op.create_table(
        "extraction_decision_review_records",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("run_id", sa.String(), nullable=False),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("reviewed_by", sa.String(), nullable=True),
        sa.Column("created_at", sa.String(), nullable=False),
        sa.Column("review_sha256", sa.String(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["extraction_decision_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("run_id", name="uq_extraction_decision_review_run"),
    )
    op.create_index("ix_extraction_decision_review_records_run_id", "extraction_decision_review_records", ["run_id"])
    op.create_index("ix_extraction_decision_review_records_tenant_id", "extraction_decision_review_records", ["tenant_id"])

    bind = op.get_bind()
    runs = sa.table(
        "extraction_decision_runs",
        sa.column("id", sa.String()), sa.column("tenant_id", sa.String()),
        sa.column("created_at", sa.String()), sa.column("review", sa.JSON()),
    )
    ledger = sa.table(
        "extraction_decision_review_records",
        sa.column("id", sa.String()), sa.column("run_id", sa.String()),
        sa.column("tenant_id", sa.String()), sa.column("reviewed_by", sa.String()),
        sa.column("created_at", sa.String()), sa.column("review_sha256", sa.String()),
        sa.column("payload", sa.JSON()),
    )
    for run_id, tenant_id, created_at, payload in bind.execute(
        sa.select(runs.c.id, runs.c.tenant_id, runs.c.created_at, runs.c.review)
        .where(runs.c.review.is_not(None))
    ):
        if isinstance(payload, str):
            payload = json.loads(payload)
        if not isinstance(payload, dict):
            raise RuntimeError(f"Extraction decision run {run_id} has a non-object legacy review; preserving it requires manual migration repair")
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        digest = sha256(canonical.encode("utf-8")).hexdigest()
        timestamp = str(payload.get("at") or created_at)
        bind.execute(ledger.insert().values(
            id="legacy-review:" + sha256(str(run_id).encode("utf-8")).hexdigest()[:24],
            run_id=run_id, tenant_id=tenant_id or "legacy", reviewed_by=None,
            created_at=timestamp, review_sha256=digest, payload=payload,
        ))


def downgrade() -> None:
    raise RuntimeError("Extraction decision reviews are append-only audit records; restore a verified database backup instead.")
