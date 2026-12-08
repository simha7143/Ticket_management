import secrets

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

import main
from models import User
from security import verify_password


def test_registration_hashes_password_and_returns_safe_response(client, db_session):
    password = secrets.token_urlsafe(24)
    response = client.post(
        "/register",
        json={
            "name": "New Ticket User",
            "email": "new-ticket-user@example.com",
            "password": password,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "New Ticket User"
    assert body["email"] == "new-ticket-user@example.com"
    assert set(body) == {"id", "name", "email", "role"}
    assert body["role"] == "employee"
    assert password not in response.text

    user = db_session.query(User).filter_by(email="new-ticket-user@example.com").one()
    assert user.hashed_password != password
    assert user.hashed_password.startswith("$argon2id$")
    assert verify_password(password, user.hashed_password)


def test_registration_rejects_duplicate_name_or_email(client):
    password = secrets.token_urlsafe(24)
    initial = {
        "name": "Unique Registration",
        "email": "unique-registration@example.com",
        "password": password,
    }
    assert client.post("/register", json=initial).status_code == 201

    duplicate_name = client.post(
        "/register",
        json={
            "username": initial["name"],
            "email": "another-address@example.com",
            "password": initial["password"],
        },
    )
    assert duplicate_name.status_code == 409

    duplicate_email = client.post(
        "/register",
        json={
            **initial,
            "name": "Another Registration",
        },
    )
    assert duplicate_email.status_code == 409


def test_registration_requires_all_fields_and_does_not_echo_password(client):
    password = secrets.token_urlsafe(24)
    response = client.post(
        "/register",
        json={"username": "Incomplete Registration", "password": password},
    )

    assert response.status_code == 422
    assert password not in response.text


def test_registration_rejects_short_password(client):
    password = secrets.token_urlsafe(3)
    response = client.post(
        "/register",
        json={
            "name": "Short Password",
            "email": "short-password@example.com",
            "password": password,
        },
    )
    assert response.status_code == 422
    assert password not in response.text


def test_registration_commit_integrity_error_returns_conflict_and_rolls_back(
    client, db_session, monkeypatch
):
    def fail_commit(_db, _user):
        raise IntegrityError("INSERT", {}, RuntimeError("constraint details"))

    monkeypatch.setattr(main, "_commit_and_refresh_user", fail_commit)
    response = client.post(
        "/register",
        json={
            "name": "Commit Conflict",
            "email": "commit-conflict@example.com",
            "password": secrets.token_urlsafe(24),
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "A user with this name or email already exists"
    )
    assert "constraint details" not in response.text
    assert (
        db_session.query(User)
        .filter_by(email="commit-conflict@example.com")
        .first()
        is None
    )


def test_registration_database_error_returns_generic_server_error(
    client, monkeypatch
):
    def fail_commit(_db, _user):
        raise SQLAlchemyError("database diagnostics")

    monkeypatch.setattr(main, "_commit_and_refresh_user", fail_commit)
    response = client.post(
        "/register",
        json={
            "name": "Database Failure",
            "email": "database-failure@example.com",
            "password": secrets.token_urlsafe(24),
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Unable to register user"
    assert "database diagnostics" not in response.text
