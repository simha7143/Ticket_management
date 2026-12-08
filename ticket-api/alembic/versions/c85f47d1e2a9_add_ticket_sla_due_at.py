"""add and backfill ticket SLA due_at

Revision ID: c85f47d1e2a9
Revises: b31d7f20c4a1
Create Date: 2026-12-02 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from sla import calculate_due_at


revision: str = "c85f47d1e2a9"
down_revision: Union[str, Sequence[str], None] = "b31d7f20c4a1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "tickets",
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
    )

    tickets = sa.table(
        "tickets",
        sa.column("id", sa.Integer()),
        sa.column("priority", sa.String(length=20)),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("due_at", sa.DateTime(timezone=True)),
    )
    connection = op.get_bind()
    rows = connection.execute(
        sa.select(tickets.c.id, tickets.c.priority, tickets.c.created_at)
    ).mappings()

    for row in rows:
        connection.execute(
            tickets.update()
            .where(tickets.c.id == row["id"])
            .values(
                due_at=calculate_due_at(row["priority"], row["created_at"])
            )
        )


def downgrade() -> None:
    op.drop_column("tickets", "due_at")
