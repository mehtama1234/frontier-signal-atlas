"""Bind private Atlas evidence and publication records to tenants.

Revision ID: 0010_atlas_tenant_isolation
Revises: 0009_hardware_candidate_links
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0010_atlas_tenant_isolation"
down_revision: Union[str, None] = "0009_hardware_candidate_links"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Preserve historical data under an explicit migration tenant. Generic older
    # observations remain shared (NULL); only hardware-derived candidates are private.
    tables = (
        "watchlist_observations", "hardware_evidence_bundles", "hardware_evidence_reviews",
        "hardware_evidence_candidate_links", "watchlist_publication_outbox", "publication_delivery_events",
    )
    inspector = sa.inspect(op.get_bind())
    for table in tables:
        columns = {column["name"] for column in inspector.get_columns(table)}
        if "tenant_id" not in columns:
            op.add_column(table, sa.Column("tenant_id", sa.String(), nullable=True))

    for table in (
        "hardware_evidence_bundles", "hardware_evidence_reviews",
        "hardware_evidence_candidate_links", "watchlist_publication_outbox",
        "publication_delivery_events",
    ):
        op.execute(sa.text(f"UPDATE {table} SET tenant_id = 'legacy' WHERE tenant_id IS NULL"))
    op.execute(sa.text("""
        UPDATE watchlist_observations SET tenant_id = (
            SELECT hardware_evidence_candidate_links.tenant_id
            FROM hardware_evidence_candidate_links
            WHERE hardware_evidence_candidate_links.observation_id = watchlist_observations.id
        )
        WHERE id IN (SELECT observation_id FROM hardware_evidence_candidate_links)
    """))

    # Reject duplicate legacy digests rather than silently merging evidence.
    bind = op.get_bind()
    duplicate_bundle = bind.execute(sa.text("""
        SELECT bundle_sha256 FROM hardware_evidence_bundles
        GROUP BY bundle_sha256 HAVING COUNT(*) > 1 LIMIT 1
    """)).first()
    if duplicate_bundle:
        raise RuntimeError("Cannot assign legacy tenant: duplicate hardware bundle digest exists")

    def has_index(table: str, name: str) -> bool:
        return name in {item["name"] for item in sa.inspect(op.get_bind()).get_indexes(table)}

    def has_unique(table: str, name: str) -> bool:
        return name in {item.get("name") for item in sa.inspect(op.get_bind()).get_unique_constraints(table)}

    with op.batch_alter_table("hardware_evidence_bundles") as batch:
        batch.alter_column("tenant_id", existing_type=sa.String(), nullable=False)
        if has_index("hardware_evidence_bundles", "ix_hardware_evidence_bundles_bundle_sha256"):
            batch.drop_index("ix_hardware_evidence_bundles_bundle_sha256")
        if not has_unique("hardware_evidence_bundles", "uq_hw_bundle_tenant_digest"):
            batch.create_unique_constraint("uq_hw_bundle_tenant_digest", ["tenant_id", "bundle_sha256"])
    with op.batch_alter_table("hardware_evidence_reviews") as batch:
        batch.alter_column("tenant_id", existing_type=sa.String(), nullable=False)
    with op.batch_alter_table("hardware_evidence_candidate_links") as batch:
        batch.alter_column("tenant_id", existing_type=sa.String(), nullable=False)
        if has_index("hardware_evidence_candidate_links", "ix_hardware_evidence_candidate_links_request_key"):
            batch.drop_index("ix_hardware_evidence_candidate_links_request_key")
        if not has_unique("hardware_evidence_candidate_links", "uq_hw_candidate_tenant_request"):
            batch.create_unique_constraint("uq_hw_candidate_tenant_request", ["tenant_id", "request_key"])
    with op.batch_alter_table("watchlist_publication_outbox") as batch:
        batch.alter_column("tenant_id", existing_type=sa.String(), nullable=False)
        for index in ("ix_watchlist_publication_outbox_request_key", "ix_watchlist_publication_outbox_snapshot_sha256"):
            if has_index("watchlist_publication_outbox", index):
                batch.drop_index(index)
        if not has_unique("watchlist_publication_outbox", "uq_watchlist_outbox_tenant_request"):
            batch.create_unique_constraint("uq_watchlist_outbox_tenant_request", ["tenant_id", "request_key"])
        if not has_unique("watchlist_publication_outbox", "uq_watchlist_outbox_tenant_snapshot"):
            batch.create_unique_constraint("uq_watchlist_outbox_tenant_snapshot", ["tenant_id", "snapshot_sha256"])
    with op.batch_alter_table("publication_delivery_events") as batch:
        batch.alter_column("tenant_id", existing_type=sa.String(), nullable=False)
        if has_index("publication_delivery_events", "ix_publication_delivery_events_report_key"):
            batch.drop_index("ix_publication_delivery_events_report_key")
        if not has_unique("publication_delivery_events", "uq_delivery_tenant_report"):
            batch.create_unique_constraint("uq_delivery_tenant_report", ["tenant_id", "report_key"])

    for table in (
        "hardware_evidence_bundles", "hardware_evidence_reviews",
        "hardware_evidence_candidate_links", "watchlist_publication_outbox",
        "publication_delivery_events",
    ):
        index_name = f"ix_{table}_tenant_id"
        if not has_index(table, index_name):
            op.create_index(index_name, table, ["tenant_id"])
    if not has_index("watchlist_observations", "ix_watchlist_observations_tenant_id"):
        op.create_index("ix_watchlist_observations_tenant_id", "watchlist_observations", ["tenant_id"])


def downgrade() -> None:
    raise RuntimeError("Tenant bindings protect private Atlas evidence and are append-only; restore a verified database backup instead.")
