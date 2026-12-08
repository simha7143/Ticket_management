"""add user role

Revision ID: 9a56ee7cc2e1
Revises: 4b6f1d9c2a30
Create Date: 2026-11-28 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9a56ee7cc2e1"
down_revision: Union[str, Sequence[str], None] = "4b6f1d9c2a30"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "role",
            sa.String(length=20),
            server_default=sa.text("'user'"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "role")
