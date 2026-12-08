def _create_user(login_as, name="Alex Kumar", email="alex@example.com"):
    user, _ = login_as(name, email)
    return user


def test_create_and_get_ticket(client, login_as):
    user = _create_user(login_as)

    create_resp = client.post(
        "/tickets",
        json={
            "title": "Login issue",
            "description": "Unable to log in",
            "status": "open",
            "priority": "high",
            "user_id": user["id"],
        },
    )
    assert create_resp.status_code == 201
    ticket = create_resp.json()
    assert ticket["title"] == "Login issue"
    assert ticket["status"] == "open"
    assert ticket["priority"] == "high"
    assert ticket["user_id"] == user["id"]
    assert "created_at" in ticket

    get_resp = client.get(f"/tickets/{ticket['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == ticket["id"]


def test_ticket_owner_comes_from_authenticated_user(client, login_as):
    user = _create_user(login_as)
    resp = client.post(
        "/tickets",
        json={
            "title": "Orphan ticket",
            "user_id": 999,
        },
    )
    assert resp.status_code == 201
    assert resp.json()["user_id"] == user["id"]


def test_create_ticket_invalid_status_and_priority_returns_422(client, login_as):
    user = _create_user(login_as)

    bad_status = client.post(
        "/tickets",
        json={"title": "Bad status", "status": "pending", "user_id": user["id"]},
    )
    assert bad_status.status_code == 422

    bad_priority = client.post(
        "/tickets",
        json={"title": "Bad priority", "priority": "critical", "user_id": user["id"]},
    )
    assert bad_priority.status_code == 422


def test_update_and_delete_ticket(client, login_as):
    user = _create_user(login_as)
    create_resp = client.post(
        "/tickets",
        json={"title": "Initial title", "user_id": user["id"]},
    )
    ticket_id = create_resp.json()["id"]

    patch_resp = client.patch(
        f"/tickets/{ticket_id}",
        json={"status": "in_progress", "priority": "urgent"},
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["status"] == "in_progress"
    assert updated["priority"] == "urgent"
    assert updated["title"] == "Initial title"

    null_patch = client.patch(f"/tickets/{ticket_id}", json={"status": None})
    assert null_patch.status_code == 422

    delete_resp = client.delete(f"/tickets/{ticket_id}")
    assert delete_resp.status_code == 204

    get_after_delete = client.get(f"/tickets/{ticket_id}")
    assert get_after_delete.status_code == 404


def test_missing_ticket_returns_404(client, login_as):
    _create_user(login_as)
    assert client.get("/tickets/999").status_code == 404
    assert client.patch("/tickets/999", json={"status": "closed"}).status_code == 404
    assert client.delete("/tickets/999").status_code == 404


def test_pagination_and_filtering(client, login_as):
    user = _create_user(login_as)
    fixtures = [
        ("Ticket 1", "open", "high"),
        ("Ticket 2", "open", "high"),
        ("Ticket 3", "open", "low"),
        ("Ticket 4", "in_progress", "high"),
        ("Ticket 5", "closed", "medium"),
    ]
    for title, ticket_status, priority in fixtures:
        resp = client.post(
            "/tickets",
            json={
                "title": title,
                "status": ticket_status,
                "priority": priority,
                "user_id": user["id"],
            },
        )
        assert resp.status_code == 201

    # Status filter
    open_resp = client.get("/tickets", params={"status": "open"})
    assert open_resp.status_code == 200
    assert len(open_resp.json()) == 3

    # Priority filter
    high_resp = client.get("/tickets", params={"priority": "high"})
    assert high_resp.status_code == 200
    assert len(high_resp.json()) == 3

    # Combined filter + pagination
    combined = client.get(
        "/tickets",
        params={"status": "open", "priority": "high", "skip": 1, "limit": 1},
    )
    assert combined.status_code == 200
    items = combined.json()
    assert len(items) == 1
    assert items[0]["title"] == "Ticket 2"

    # Pagination only
    paged = client.get("/tickets", params={"skip": 2, "limit": 2})
    assert paged.status_code == 200
    assert len(paged.json()) == 2


def test_invalid_pagination_and_filter_params_return_422(client, login_as):
    _create_user(login_as)
    assert client.get("/tickets", params={"skip": -1}).status_code == 422
    assert client.get("/tickets", params={"limit": 0}).status_code == 422
    assert client.get("/tickets", params={"limit": 101}).status_code == 422
    assert client.get("/tickets", params={"status": "invalid"}).status_code == 422
    assert client.get("/tickets", params={"priority": "invalid"}).status_code == 422
