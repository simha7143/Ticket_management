"""add user password hash

Revision ID: 4b6f1d9c2a30
Revises: e2006e2a6293
Create Date: 2026-11-28 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "4b6f1d9c2a30"
down_revision: Union[str, Sequence[str], None] = "e2006e2a6293"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("hashed_password", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "hashed_password")
