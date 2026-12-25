"""add updated_at to colis

Revision ID: 2d7f43b8c901
Revises: d9a520f42a45
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "2d7f43b8c901"
down_revision: Union[str, Sequence[str], None] = "d9a520f42a45"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "colis",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("colis", "updated_at")
