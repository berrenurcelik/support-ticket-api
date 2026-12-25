"""Enable pgvector extension

Revision ID: 3ab992018a8b
Revises: 9b54b0aed00b
Create Date: 2026-12-25 21:42:16.800557

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "3ab992018a8b"
down_revision: str | Sequence[str] | None = "9b54b0aed00b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")


def downgrade() -> None:
    op.execute("DROP EXTENSION IF EXISTS vector")
