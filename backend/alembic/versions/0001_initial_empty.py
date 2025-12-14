"""Initial empty revision for Sprint 0

Revision ID: 0001_initial_empty
Revises:
Create Date: 2025-06-01 00:00:00.000000
"""

from alembic import op  # noqa: F401
import sqlalchemy as sa  # noqa: F401


# revision identifiers, used by Alembic.
revision = "0001_initial_empty"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # No tables yet in Sprint 0
    pass


def downgrade() -> None:
    pass
