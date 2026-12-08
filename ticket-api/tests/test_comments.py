def _create_user_and_ticket(client, login_as):
    user, _ = login_as("Maya Chen", "maya@example.com")

    ticket_resp = client.post(
        "/tickets",
        json={"title": "API error on checkout", "user_id": user["id"]},
    )
    assert ticket_resp.status_code == 201
    ticket = ticket_resp.json()
    return user, ticket


def test_create_and_get_comments(client, login_as):
    user, ticket = _create_user_and_ticket(client, login_as)

    create_resp = client.post(
        f"/tickets/{ticket['id']}/comments",
        json={"content": "We are investigating the issue.", "user_id": user["id"]},
    )
    assert create_resp.status_code == 201
    comment = create_resp.json()
    assert comment["content"] == "We are investigating the issue."
    assert comment["ticket_id"] == ticket["id"]
    assert comment["user_id"] == user["id"]
    assert "created_at" in comment

    list_resp = client.get(f"/tickets/{ticket['id']}/comments")
    assert list_resp.status_code == 200
    comments = list_resp.json()
    assert len(comments) == 1
    assert comments[0]["id"] == comment["id"]


def test_comment_missing_ticket_returns_404_and_client_user_id_is_ignored(
    client, login_as
):
    user, ticket = _create_user_and_ticket(client, login_as)

    missing_ticket_post = client.post(
        "/tickets/999/comments",
        json={"content": "Hello", "user_id": user["id"]},
    )
    assert missing_ticket_post.status_code == 404
    assert missing_ticket_post.json()["detail"] == "Ticket not found"

    missing_ticket_get = client.get("/tickets/999/comments")
    assert missing_ticket_get.status_code == 404

    client_user_id = client.post(
        f"/tickets/{ticket['id']}/comments",
        json={"content": "Hello", "user_id": 999},
    )
    assert client_user_id.status_code == 201
    assert client_user_id.json()["user_id"] == user["id"]


def test_comment_empty_content_returns_422(client, login_as):
    user, ticket = _create_user_and_ticket(client, login_as)
    resp = client.post(
        f"/tickets/{ticket['id']}/comments",
        json={"content": "", "user_id": user["id"]},
    )
    assert resp.status_code == 422


def test_delete_ticket_cascades_comments(client, login_as):
    user, ticket = _create_user_and_ticket(client, login_as)
    create_resp = client.post(
        f"/tickets/{ticket['id']}/comments",
        json={"content": "Cascade test comment", "user_id": user["id"]},
    )
    assert create_resp.status_code == 201

    delete_resp = client.delete(f"/tickets/{ticket['id']}")
    assert delete_resp.status_code == 204

    comments_after = client.get(f"/tickets/{ticket['id']}/comments")
    assert comments_after.status_code == 404
