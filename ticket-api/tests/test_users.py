from models import User


def _promote_to_agent(db_session, user):
    db_session.query(User).filter(User.id == user["id"]).update({"role": "agent"})
    db_session.commit()


def test_create_and_get_users(client, db_session, login_as):
    agent, _ = login_as("Support Agent", "support-agent@example.com")
    _promote_to_agent(db_session, agent)

    create_resp = client.post(
        "/users",
        json={"name": "Alex Kumar", "email": "alex@example.com"},
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["id"] == 2
    assert created["name"] == "Alex Kumar"
    assert created["email"] == "alex@example.com"

    list_resp = client.get("/users")
    assert list_resp.status_code == 200
    users = list_resp.json()
    assert len(users) == 2
    assert {user["email"] for user in users} == {
        "support-agent@example.com",
        "alex@example.com",
    }


def test_duplicate_email_returns_409(client, db_session, login_as):
    agent, _ = login_as("Support Agent", "support-agent@example.com")
    _promote_to_agent(db_session, agent)

    payload = {"name": "Alex Kumar", "email": "alex@example.com"}
    first = client.post("/users", json=payload)
    assert first.status_code == 201

    duplicate = client.post(
        "/users",
        json={"name": "Another User", "email": "alex@example.com"},
    )
    assert duplicate.status_code == 409
    body = duplicate.json()
    assert body["status"] == 409
    assert "already exists" in body["detail"].lower()


def test_create_user_invalid_payload_returns_422(client, db_session, login_as):
    agent, _ = login_as("Support Agent", "support-agent@example.com")
    _promote_to_agent(db_session, agent)

    resp = client.post("/users", json={"name": "A", "email": "not-an-email"})
    assert resp.status_code == 422
