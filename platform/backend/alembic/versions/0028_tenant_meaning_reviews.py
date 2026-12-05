"""Scope Meaning Reviews and their publication proposals by tenant.

Revision ID: 0028_tenant_meaning_reviews
Revises: 0027_watchlist_proposal_actor
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0028_tenant_meaning_reviews"
down_revision: Union[str, None] = "0027_watchlist_proposal_actor"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _columns(table: str) -> set[str]:
    return {column["name"] for column in sa.inspect(op.get_bind()).get_columns(table)}


def _indexes(table: str) -> dict[str, dict]:
    return {index["name"]: index for index in sa.inspect(op.get_bind()).get_indexes(table)}


def upgrade() -> None:
    if "tenant_id" not in _columns("meaning_reviews"):
        op.add_column("meaning_reviews", sa.Column("tenant_id", sa.String(), nullable=False, server_default="legacy"))
    if "created_by" not in _columns("meaning_reviews"):
        # Historical reviewer labels predate mapped identity; keep attribution unknown.
        op.add_column("meaning_reviews", sa.Column("created_by", sa.String(), nullable=True))
    if "tenant_id" not in _columns("publication_outbox"):
        op.add_column("publication_outbox", sa.Column("tenant_id", sa.String(), nullable=False, server_default="legacy"))
    if "created_by" not in _columns("publication_outbox"):
        op.add_column("publication_outbox", sa.Column("created_by", sa.String(), nullable=True))

    for name in ("ix_publication_outbox_request_key", "ix_publication_outbox_snapshot_sha256"):
        if name in _indexes("publication_outbox"):
            op.drop_index(name, table_name="publication_outbox")
    indexes = _indexes("publication_outbox")
    if "uq_publication_outbox_tenant_request" not in indexes:
        op.create_index("uq_publication_outbox_tenant_request", "publication_outbox", ["tenant_id", "request_key"], unique=True)
    if "uq_publication_outbox_tenant_snapshot" not in indexes:
        op.create_index("uq_publication_outbox_tenant_snapshot", "publication_outbox", ["tenant_id", "snapshot_sha256"], unique=True)
    indexes = _indexes("publication_outbox")
    if "ix_publication_outbox_tenant_id" not in indexes:
        op.create_index("ix_publication_outbox_tenant_id", "publication_outbox", ["tenant_id"])
    if "ix_meaning_reviews_tenant_id" not in _indexes("meaning_reviews"):
        op.create_index("ix_meaning_reviews_tenant_id", "meaning_reviews", ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Tenant review boundaries are append-only audit metadata; restore a verified database backup instead.")
