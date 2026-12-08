import pytest


def _register_and_login(login_as, name="Task User", email="task-user@example.com"):
    user, _ = login_as(name, email)
    return user


def _create_ticket(client, title="Integration task", status="open", priority="medium"):
    response = client.post(
        "/tickets",
        json={
            "title": title,
            "description": "Created by the task CRUD integration tests",
            "status": status,
            "priority": priority,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_create_ticket(client, login_as):
    user = _register_and_login(login_as)

    ticket = _create_ticket(
        client,
        title="Create ticket integration test",
        status="open",
        priority="high",
    )

    assert ticket["title"] == "Create ticket integration test"
    assert ticket["description"] == "Created by the task CRUD integration tests"
    assert ticket["status"] == "open"
    assert ticket["priority"] == "high"
    assert ticket["user_id"] == user["id"]
    assert isinstance(ticket["id"], int)
    assert "created_at" in ticket
    assert "due_at" in ticket


def test_get_ticket_list(client, login_as):
    _register_and_login(login_as)
    first = _create_ticket(client, title="First ticket")
    second = _create_ticket(client, title="Second ticket")

    response = client.get("/tickets")

    assert response.status_code == 200
    returned_ids = {ticket["id"] for ticket in response.json()}
    assert returned_ids == {first["id"], second["id"]}


def test_get_individual_ticket(client, login_as):
    _register_and_login(login_as)
    created = _create_ticket(client, title="Individual ticket")

    response = client.get(f"/tickets/{created['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]
    assert response.json()["title"] == "Individual ticket"


def test_update_existing_ticket(client, login_as):
    _register_and_login(login_as)
    created = _create_ticket(
        client,
        title="Before update",
        status="open",
        priority="low",
    )

    response = client.patch(
        f"/tickets/{created['id']}",
        json={
            "title": "After update",
            "description": "Updated description",
            "status": "in_progress",
            "priority": "urgent",
        },
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["id"] == created["id"]
    assert updated["title"] == "After update"
    assert updated["description"] == "Updated description"
    assert updated["status"] == "in_progress"
    assert updated["priority"] == "urgent"


def test_delete_existing_ticket(client, login_as):
    _register_and_login(login_as)
    created = _create_ticket(client, title="Ticket to delete")

    delete_response = client.delete(f"/tickets/{created['id']}")

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = client.get(f"/tickets/{created['id']}")
    assert get_response.status_code == 404
    assert get_response.json()["detail"] == "Ticket not found"


@pytest.mark.parametrize(
    ("title", "status", "priority"),
    [
        ("Login issue", "open", "low"),
        ("Payment problem", "in_progress", "high"),
        ("Resolved incident", "closed", "medium"),
        ("Urgent outage", "open", "urgent"),
    ],
)
def test_create_valid_ticket_inputs(client, login_as, title, status, priority):
    _register_and_login(
        login_as,
        name=f"Valid {status}",
        email=f"valid-{status}-{priority}@example.com",
    )

    response = client.post(
        "/tickets",
        json={"title": title, "status": status, "priority": priority},
    )

    assert response.status_code == 201
    ticket = response.json()
    assert ticket["title"] == title
    assert ticket["status"] == status
    assert ticket["priority"] == priority


@pytest.mark.parametrize(
    ("payload", "invalid_field"),
    [
        ({"title": "AB", "status": "open", "priority": "medium"}, "title"),
        ({"title": "Valid title", "status": "pending", "priority": "medium"}, "status"),
        ({"title": "Valid title", "status": "open", "priority": "critical"}, "priority"),
    ],
)
def test_create_rejects_invalid_ticket_inputs(
    client,
    login_as,
    payload,
    invalid_field,
):
    _register_and_login(
        login_as,
        name=f"Invalid {invalid_field}",
        email=f"invalid-{invalid_field}@example.com",
    )

    response = client.post("/tickets", json=payload)

    assert response.status_code == 422
    assert any(
        error["loc"][-1] == invalid_field
        for error in response.json()["detail"]
    )


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_nonexistent_ticket_returns_404(client, login_as, method):
    _register_and_login(login_as)

    if method == "patch":
        response = client.patch("/tickets/999999", json={"status": "closed"})
    elif method == "delete":
        response = client.delete("/tickets/999999")
    else:
        response = client.get("/tickets/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found"
