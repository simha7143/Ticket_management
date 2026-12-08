import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from models import User
from security import verify_password


def test_login_accepts_registered_email_as_username(client):
    password = secrets.token_urlsafe(24)
    registered = client.post(
        "/register",
        json={
            "name": "Email Login User",
            "email": "email-login@example.com",
            "password": password,
        },
    )
    assert registered.status_code == 201

    login = client.post(
        "/token",
        data={"username": "email-login@example.com", "password": password},
    )

    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    profile = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {login.json()['access_token']}"},
    )
    assert profile.status_code == 200
    assert profile.json()["id"] == registered.json()["id"]


def test_login_issues_jwt_with_required_claims_and_rejects_bad_password(client):
    password = secrets.token_urlsafe(24)
    registered = client.post(
        "/register",
        json={
            "name": "User A",
            "email": "user-a-auth@example.com",
            "password": password,
            "role": "agent",
        },
    )
    assert registered.status_code == 201
    assert registered.json()["role"] == "employee"

    login = client.post(
        "/token",
        data={"username": "User A", "password": password},
    )
    assert login.status_code == 200
    token_response = login.json()
    assert token_response["token_type"] == "bearer"
    claims = jwt.decode(
        token_response["access_token"],
        os.environ["JWT_SECRET_KEY"],
        algorithms=["HS256"],
    )
    assert claims["sub"] == str(registered.json()["id"])
    assert isinstance(claims["iat"], int)
    assert isinstance(claims["exp"], int)
    assert "role" not in claims

    invalid_login = client.post(
        "/token",
        data={"username": "User A", "password": secrets.token_urlsafe(24)},
    )
    assert invalid_login.status_code == 401
    assert invalid_login.headers["www-authenticate"] == "Bearer"


def test_malformed_stored_password_hash_fails_closed():
    assert not verify_password("any-password", "unsupported-hash-format")


def test_protected_routes_reject_missing_invalid_expired_and_unknown_tokens(client):
    missing = client.get("/tickets")
    assert missing.status_code == 401
    assert missing.headers["www-authenticate"] == "Bearer"

    invalid = client.get(
        "/tickets",
        headers={"Authorization": "Bearer not-a-jwt"},
    )
    assert invalid.status_code == 401

    now = datetime.now(timezone.utc)
    expired_token = jwt.encode(
        {
            "sub": "1",
            "iat": now - timedelta(minutes=2),
            "exp": now - timedelta(minutes=1),
        },
        os.environ["JWT_SECRET_KEY"],
        algorithm="HS256",
    )
    expired = client.get(
        "/tickets",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert expired.status_code == 401

    now = datetime.now(timezone.utc)
    unknown_user_token = jwt.encode(
        {
            "sub": "999999",
            "iat": now,
            "exp": now + timedelta(minutes=5),
        },
        os.environ["JWT_SECRET_KEY"],
        algorithm="HS256",
    )
    unknown_user = client.get(
        "/tickets",
        headers={"Authorization": f"Bearer {unknown_user_token}"},
    )
    assert unknown_user.status_code == 401


@pytest.mark.parametrize("subject", ["not-a-user-id", "0"])
def test_protected_route_rejects_invalid_jwt_subject(client, subject):
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": subject,
            "iat": now,
            "exp": now + timedelta(minutes=5),
        },
        os.environ["JWT_SECRET_KEY"],
        algorithm="HS256",
    )

    response = client.get(
        "/tickets",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize("secret", [None, "short"])
def test_login_fails_when_jwt_secret_is_not_configured(
    client, monkeypatch, secret
):
    password = secrets.token_urlsafe(24)
    registered = client.post(
        "/register",
        json={
            "name": "Unconfigured Auth User",
            "email": "unconfigured-auth@example.com",
            "password": password,
        },
    )
    assert registered.status_code == 201

    if secret is None:
        monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    else:
        monkeypatch.setenv("JWT_SECRET_KEY", secret)

    response = client.post(
        "/token",
        data={"username": "Unconfigured Auth User", "password": password},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Authentication is not configured"


def test_users_can_only_access_their_own_tickets(client, login_as):
    user_a, token_a = login_as("User A", "owner-a@example.com")
    user_b_password = secrets.token_urlsafe(24)
    user_b_response = client.post(
        "/register",
        json={
            "name": "User B",
            "email": "owner-b@example.com",
            "password": user_b_password,
        },
    )
    assert user_b_response.status_code == 201
    user_b = user_b_response.json()
    token_b = client.post(
        "/token",
        data={"username": "User B", "password": user_b_password},
    ).json()["access_token"]

    created = client.post(
        "/tickets",
        json={"title": "A private ticket", "user_id": user_b["id"]},
    )
    assert created.status_code == 201
    ticket_id = created.json()["id"]
    assert created.json()["user_id"] == user_a["id"]

    client.headers["Authorization"] = f"Bearer {token_b}"
    assert client.get("/tickets").json() == []
    assert client.get(f"/tickets/{ticket_id}").status_code == 403
    assert client.patch(
        f"/tickets/{ticket_id}", json={"status": "closed"}
    ).status_code == 403
    assert client.delete(f"/tickets/{ticket_id}").status_code == 403
    assert client.post(
        f"/tickets/{ticket_id}/comments",
        json={"content": "Not allowed", "user_id": user_a["id"]},
    ).status_code == 403
    assert client.get(f"/tickets/{ticket_id}/comments").status_code == 403

    client.headers["Authorization"] = f"Bearer {token_a}"
    assert client.get(f"/tickets/{ticket_id}").status_code == 200
    updated = client.patch(
        f"/tickets/{ticket_id}", json={"status": "in_progress"}
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "in_progress"


def test_agent_access_uses_database_role_and_user_response_is_safe(
    client, db_session, login_as
):
    user, token = login_as("Promoted User", "promoted-user@example.com")

    registration_role = db_session.query(User).filter(User.id == user["id"]).one().role
    assert registration_role == "employee"
    client.headers.pop("Authorization")
    assert client.get("/admin/users").status_code == 401
    assert client.get("/users").status_code == 401
    assert client.post(
        "/users", json={"name": "Blocked User", "email": "blocked@example.com"}
    ).status_code == 401
    client.headers["Authorization"] = f"Bearer {token}"
    assert client.get("/admin/users").status_code == 403
    assert client.get("/users").status_code == 403
    assert client.post(
        "/users", json={"name": "Blocked User", "email": "blocked@example.com"}
    ).status_code == 403

    db_session.query(User).filter(User.id == user["id"]).update({"role": "agent"})
    db_session.commit()

    # The same token gains agent access only after the database role changes;
    # no role claim is trusted from the token or the registration request.
    agent_users = client.get("/admin/users")
    assert agent_users.status_code == 200
    assert len(agent_users.json()) == 1
    assert set(agent_users.json()[0]) == {"id", "name", "email", "role"}
    assert agent_users.json()[0]["role"] == "agent"
    assert client.get("/users").status_code == 200
    created_user = client.post(
        "/users",
        json={
            "name": "Legacy User",
            "email": "legacy@example.com",
            "role": "agent",
        },
    )
    assert created_user.status_code == 201
    assert created_user.json()["role"] == "employee"


def test_agent_can_access_all_tickets_and_employees_only_see_their_own(
    client, db_session, login_as
):
    employee_a, token_a = login_as("Employee A", "employee-a@example.com")
    ticket_a = client.post("/tickets", json={"title": "A private ticket"}).json()

    employee_b, token_b = login_as("Employee B", "employee-b@example.com")
    ticket_b = client.post("/tickets", json={"title": "B private ticket"}).json()
    assert ticket_b["user_id"] == employee_b["id"]

    agent, token_agent = login_as("Support Agent", "agent@example.com")
    db_session.query(User).filter(User.id == agent["id"]).update({"role": "agent"})
    db_session.commit()

    client.headers["Authorization"] = f"Bearer {token_a}"
    assert [ticket["id"] for ticket in client.get("/tickets").json()] == [ticket_a["id"]]

    client.headers["Authorization"] = f"Bearer {token_b}"
    assert [ticket["id"] for ticket in client.get("/tickets").json()] == [ticket_b["id"]]

    client.headers["Authorization"] = f"Bearer {token_agent}"
    all_tickets = client.get("/tickets")
    assert all_tickets.status_code == 200
    assert {ticket["id"] for ticket in all_tickets.json()} == {
        ticket_a["id"], ticket_b["id"]
    }
    assert client.get(f"/tickets/{ticket_a['id']}").status_code == 200
    assert client.patch(
        f"/tickets/{ticket_a['id']}", json={"status": "in_progress"}
    ).status_code == 200
    assert client.post(
        f"/tickets/{ticket_a['id']}/comments", json={"content": "Agent note"}
    ).status_code == 201
    assert client.delete(f"/tickets/{ticket_a['id']}").status_code == 204


def test_registration_cannot_assign_agent_role(client, db_session):
    password = secrets.token_urlsafe(24)
    response = client.post(
        "/register",
        json={
            "name": "Attempted Agent",
            "email": "attempted-agent@example.com",
            "password": password,
            "role": "agent",
        },
    )
    assert response.status_code == 201
    assert response.json()["role"] == "employee"
    user = db_session.query(User).filter_by(email="attempted-agent@example.com").one()
    assert user.role == "employee"

    login = client.post(
        "/token",
        data={"username": user.email, "password": password},
    )
    client.headers["Authorization"] = f"Bearer {login.json()['access_token']}"
    assert client.get("/users/me").json()["role"] == "employee"
    assert client.get("/users").status_code == 403
    profile_update = client.patch("/users/me", json={"role": "agent"})
    assert profile_update.status_code == 405
    assert profile_update.headers["allow"] == "GET"


def test_ticket_and_comment_endpoints_require_authentication(client):
    assert client.get("/tickets").status_code == 401
    assert client.post("/tickets", json={"title": "No token"}).status_code == 401
    assert client.get("/tickets/1").status_code == 401
    assert client.patch("/tickets/1", json={"status": "closed"}).status_code == 401
    assert client.delete("/tickets/1").status_code == 401
    assert client.get("/tickets/1/comments").status_code == 401
    assert client.post(
        "/tickets/1/comments", json={"content": "No token"}
    ).status_code == 401

