"""Backfill append-only hash-linked AgentOS run event timelines.

Revision ID: 0036_agent_run_event_ledger
Revises: 0035_platform_contract_actor
"""
from datetime import datetime, timezone
import hashlib
import json
import uuid
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0036_agent_run_event_ledger"
down_revision: Union[str, None] = "0035_platform_contract_actor"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _digest(run_id, tenant_id, sequence, event, previous):
    payload = json.dumps({"run_id": run_id, "tenant_id": tenant_id, "sequence": sequence,
                          "event": event, "previous_sha256": previous},
                         sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def upgrade() -> None:
    bind = op.get_bind()
    op.create_table(
        "agent_run_events",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("run_id", sa.String(), nullable=False, index=True),
        sa.Column("tenant_id", sa.String(), nullable=False, index=True),
        sa.Column("sequence", sa.Integer(), nullable=False),
        sa.Column("event_json", sa.JSON(), nullable=False),
        sa.Column("previous_sha256", sa.String(), nullable=False),
        sa.Column("event_sha256", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("run_id", "sequence", name="uq_agent_run_event_sequence"),
    )
    rows = bind.execute(sa.text("SELECT id, tenant_id, events FROM department_runs ORDER BY id")).mappings()
    table = sa.table("agent_run_events", sa.column("id"), sa.column("run_id"), sa.column("tenant_id"),
                     sa.column("sequence"), sa.column("event_json", sa.JSON()), sa.column("previous_sha256"),
                     sa.column("event_sha256"), sa.column("created_at"))
    for run in rows:
        events = run["events"] or []
        if isinstance(events, str):
            events = json.loads(events)
        if not isinstance(events, list) or any(not isinstance(item, dict) for item in events):
            raise RuntimeError(f"DepartmentRun {run['id']} has a malformed event timeline; refusing lossy ledger migration")
        previous = "0" * 64
        for sequence, item in enumerate(events):
            digest = _digest(run["id"], run["tenant_id"], sequence, item, previous)
            bind.execute(table.insert().values(
                id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"frontier-signal-atlas:agent-run-event:{run['id']}:{sequence}")),
                run_id=run["id"], tenant_id=run["tenant_id"], sequence=sequence, event_json=item,
                previous_sha256=previous, event_sha256=digest, created_at=datetime.now(timezone.utc)))
            previous = digest


def downgrade() -> None:
    raise RuntimeError("AgentOS run event ledger is append-only recovery and audit history; restore a verified database backup instead.")
