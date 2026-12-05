"""Record mapped actor for shared Atlas reviews and publication proposals.

Revision ID: 0028_shared_atlas_actor
Revises: 0027_watchlist_proposal_actor
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0028_shared_atlas_actor"
down_revision: Union[str, None] = "0027_watchlist_proposal_actor"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    for table in ("meaning_reviews", "publication_outbox"):
        columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns(table)}
        if "created_by" not in columns:
            # Historical reviewer labels cannot establish mapped identity.
            op.add_column(table, sa.Column("created_by", sa.String(), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Shared Atlas actor attribution is append-only audit metadata; restore a verified database backup instead.")
