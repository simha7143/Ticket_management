import os
import secrets

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

TEST_JWT_SECRET = secrets.token_urlsafe(48)
os.environ["JWT_SECRET_KEY"] = TEST_JWT_SECRET

from database import Base, get_db
from main import app

TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@event.listens_for(test_engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


@pytest.fixture()
def client():
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        assert not app.dependency_overrides
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def db_session(client):
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def login_as(client):
    def _login_as(name, email, password=None):
        if password is None:
            password = secrets.token_urlsafe(24)
        registered = client.post(
            "/register",
            json={"name": name, "email": email, "password": password},
        )
        assert registered.status_code == 201, registered.text

        token_response = client.post(
            "/token",
            data={"username": name, "password": password},
        )
        assert token_response.status_code == 200, token_response.text
        token = token_response.json()["access_token"]
        client.headers["Authorization"] = f"Bearer {token}"
        return registered.json(), token

    return _login_as
