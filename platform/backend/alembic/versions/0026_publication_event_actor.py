"""Record the mapped actor on new publication delivery observations.

Revision ID: 0026_publication_actor
Revises: 0025_decision_review_ledger
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0026_publication_actor"
down_revision: Union[str, None] = "0025_decision_review_ledger"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("publication_delivery_events")}
    if "recorded_by" not in columns:
        # NULL preserves the truthful unknown attribution of historical events.
        op.add_column("publication_delivery_events", sa.Column("recorded_by", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Publication delivery actor history is append-only audit metadata; restore a verified database backup instead.")
