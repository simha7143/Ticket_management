import importlib.util
from datetime import datetime
from pathlib import Path

from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    insert,
    select,
)


def test_due_at_migration_backfills_naive_timestamps_in_kolkata_time():
    engine = create_engine("sqlite:///:memory:")
    metadata = MetaData()
    tickets = Table(
        "tickets",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("priority", String(20), nullable=False),
        Column("created_at", DateTime(timezone=True), nullable=False),
    )
    metadata.create_all(engine)

    migration_path = (
        Path(__file__).parents[1]
        / "alembic"
        / "versions"
        / "c85f47d1e2a9_add_ticket_sla_due_at.py"
    )
    spec = importlib.util.spec_from_file_location(
        "sla_due_at_migration",
        migration_path,
    )
    assert spec is not None
    assert spec.loader is not None
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)

    with engine.begin() as connection:
        connection.execute(
            insert(tickets),
            [
                {
                    "id": 1,
                    "priority": "urgent",
                    "created_at": datetime(2026, 6, 1, 9),
                },
                {
                    "id": 2,
                    "priority": "high",
                    "created_at": datetime(2026, 6, 1, 9),
                },
                {
                    "id": 3,
                    "priority": "medium",
                    "created_at": datetime(2026, 6, 1, 9),
                },
                {
                    "id": 4,
                    "priority": "low",
                    "created_at": datetime(2026, 6, 1, 9),
                },
                {
                    "id": 5,
                    "priority": "high",
                    "created_at": datetime(2026, 6, 5, 17),
                },
            ],
        )
        context = MigrationContext.configure(connection)
        with Operations.context(context):
            migration.upgrade()

        migrated_tickets = Table(
            "tickets",
            MetaData(),
            autoload_with=connection,
        )
        due_dates = dict(
            connection.execute(
                select(migrated_tickets.c.id, migrated_tickets.c.due_at)
            ).all()
        )

    assert due_dates == {
        1: datetime(2026, 6, 1, 10),
        2: datetime(2026, 6, 1, 13),
        3: datetime(2026, 6, 1, 17),
        4: datetime(2026, 6, 3, 17),
        5: datetime(2026, 6, 8, 13),
    }
