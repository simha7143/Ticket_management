import pytest
from sqlalchemy import create_engine, event

import database


def test_sqlite_connection_enables_foreign_keys():
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", database._set_sqlite_pragma)
    try:
        with engine.connect() as connection:
            assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 1
    finally:
        engine.dispose()


def test_get_db_closes_session_when_generator_is_closed(monkeypatch):
    class SessionSpy:
        closed = False

        def close(self):
            self.closed = True

    session = SessionSpy()
    monkeypatch.setattr(database, "SessionLocal", lambda: session)
    session_generator = database.get_db()

    assert next(session_generator) is session
    session_generator.close()

    assert session.closed


def test_get_db_closes_session_when_caller_raises(monkeypatch):
    class SessionSpy:
        closed = False

        def close(self):
            self.closed = True

    session = SessionSpy()
    monkeypatch.setattr(database, "SessionLocal", lambda: session)
    session_generator = database.get_db()
    assert next(session_generator) is session

    with pytest.raises(RuntimeError, match="request failed"):
        session_generator.throw(RuntimeError("request failed"))

    assert session.closed
