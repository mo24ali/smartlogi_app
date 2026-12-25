"""merge authentication and parcel migration branches

Revision ID: 47a90d2cf311
Revises: 2d7f43b8c901, 8bd3a32ce014
"""
from typing import Sequence, Union


revision: str = "47a90d2cf311"
down_revision: Union[str, Sequence[str], None] = (
    "2d7f43b8c901",
    "8bd3a32ce014",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
