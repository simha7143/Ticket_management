"""use employee and agent roles

Revision ID: b31d7f20c4a1
Revises: 9a56ee7cc2e1
Create Date: 2026-11-28 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b31d7f20c4a1"
down_revision: Union[str, Sequence[str], None] = "9a56ee7cc2e1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Preserve existing accounts and their access levels. Unknown legacy role
    # values are reduced to employee access so only the two supported roles
    # remain and no unexpected value gains agent permissions.
    op.execute(
        "UPDATE users SET role = "
        "CASE WHEN role IN ('admin', 'agent') THEN 'agent' ELSE 'employee' END"
    )

    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column(
            "role",
            existing_type=sa.String(length=20),
            server_default=sa.text("'employee'"),
            existing_nullable=False,
        )
        batch_op.create_check_constraint(
            "check_user_role",
            "role IN ('employee', 'agent')",
        )


def downgrade() -> None:
    op.execute(
        "UPDATE users SET role = "
        "CASE WHEN role = 'agent' THEN 'admin' ELSE 'user' END"
    )

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_constraint("check_user_role", type_="check")
        batch_op.alter_column(
            "role",
            existing_type=sa.String(length=20),
            server_default=sa.text("'user'"),
            existing_nullable=False,
        )
