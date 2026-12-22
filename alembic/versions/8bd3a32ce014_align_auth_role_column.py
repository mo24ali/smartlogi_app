"""Align the auth role column with the SQLAlchemy model.

Revision ID: 8bd3a32ce014
Revises: 7308ff7bd5c0
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "8bd3a32ce014"
down_revision: Union[str, Sequence[str], None] = "7308ff7bd5c0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("utilisateurs")}
    if "user_role" in columns and "role" not in columns:
        op.alter_column("utilisateurs", "user_role", new_column_name="role")


def downgrade() -> None:
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("utilisateurs")}
    if "role" in columns and "user_role" not in columns:
        op.alter_column("utilisateurs", "role", new_column_name="user_role")
