"""Record the mapped actor that freezes a Watchlist publication proposal.

Revision ID: 0027_watchlist_proposal_actor
Revises: 0026_publication_actor
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0027_watchlist_proposal_actor"
down_revision: Union[str, None] = "0026_publication_actor"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("watchlist_publication_outbox")}
    if "created_by" not in columns:
        # Existing proposal snapshots have no trustworthy creator attribution.
        op.add_column("watchlist_publication_outbox", sa.Column("created_by", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Watchlist proposal actor attribution is append-only audit metadata; restore a verified database backup instead.")
