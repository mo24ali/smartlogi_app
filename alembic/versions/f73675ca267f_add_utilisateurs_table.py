"""Restore missing migration history."""

from alembic import op

revision = "f73675ca267f"
down_revision = "d9a520f42a45"
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
