from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

import main
from models import Ticket, User
from sla import calculate_due_at, classify_sla_state


def _add_ticket(db_session, user_id, *, status="open", due_at=None):
    ticket = Ticket(
        title="SLA dashboard ticket",
        status=status,
        priority="medium",
        user_id=user_id,
        created_at=datetime(
            2026,
            6,
            1,
            9,
            tzinfo=ZoneInfo("Asia/Kolkata"),
        ),
        due_at=due_at,
    )
    db_session.add(ticket)
    db_session.commit()
    db_session.refresh(ticket)
    return ticket


@pytest.fixture
def fixed_evaluation_time(monkeypatch):
    evaluation_time = datetime(
        2026,
        6,
        1,
        17,
        30,
        tzinfo=ZoneInfo("Asia/Kolkata"),
    )
    monkeypatch.setattr(main, "utc_now", lambda: evaluation_time)
    return evaluation_time


def test_agent_dashboard_counts_all_tickets_and_excludes_closed_from_sla(
    client, db_session, login_as, fixed_evaluation_time
):
    owner_a, _ = login_as("Owner A", "sla-owner-a@example.com")
    _add_ticket(
        db_session,
        owner_a["id"],
        due_at=fixed_evaluation_time - timedelta(seconds=1),
    )
    _add_ticket(
        db_session,
        owner_a["id"],
        status="in_progress",
        due_at=fixed_evaluation_time,
    )

    owner_b = User(
        name="Owner B",
        email="sla-owner-b@example.com",
        role="employee",
    )
    db_session.add(owner_b)
    db_session.commit()
    db_session.refresh(owner_b)
    registered_agent, token = login_as(
        "SLA Agent",
        "sla-agent@example.com",
        password="Sla-agent-password-123!",
    )
    db_session.query(User).filter(User.id == registered_agent["id"]).update(
        {"role": "agent"}
    )
    db_session.commit()
    _add_ticket(
        db_session,
        owner_b.id,
        due_at=fixed_evaluation_time + timedelta(seconds=1),
    )
    _add_ticket(
        db_session,
        owner_b.id,
        status="closed",
        due_at=fixed_evaluation_time - timedelta(days=1),
    )
    _add_ticket(db_session, owner_b.id, due_at=None)

    client.headers["Authorization"] = f"Bearer {token}"

    response = client.get("/dashboard/sla-summary")
    assert response.status_code == 200
    assert set(response.json()) == {
        "total_tickets",
        "open_tickets",
        "closed_tickets",
        "overdue_tickets",
        "within_sla_tickets",
    }
    assert response.json() == {
        "total_tickets": 5,
        "open_tickets": 4,
        "closed_tickets": 1,
        "overdue_tickets": 1,
        "within_sla_tickets": 2,
    }


def test_employee_dashboard_counts_only_owned_tickets(
    client, db_session, login_as, fixed_evaluation_time
):
    owner, token = login_as("SLA Employee", "sla-employee@example.com")
    other_owner = User(
        name="Other Employee",
        email="sla-other-employee@example.com",
        role="employee",
    )
    db_session.add(other_owner)
    db_session.commit()
    db_session.refresh(other_owner)
    _add_ticket(
        db_session,
        owner["id"],
        due_at=fixed_evaluation_time + timedelta(hours=1),
    )
    _add_ticket(
        db_session,
        other_owner.id,
        due_at=fixed_evaluation_time - timedelta(hours=1),
    )
    client.headers["Authorization"] = f"Bearer {token}"

    response = client.get("/dashboard/sla-summary")
    assert response.status_code == 200
    assert response.json() == {
        "total_tickets": 1,
        "open_tickets": 1,
        "closed_tickets": 0,
        "overdue_tickets": 0,
        "within_sla_tickets": 1,
    }


def test_employee_with_no_accessible_tickets_gets_zero_counts(
    client, db_session, login_as
):
    owner, _ = login_as("Different Employee", "different-sla-owner@example.com")
    _add_ticket(db_session, owner["id"], due_at=None)
    empty_employee, token = login_as(
        "Empty Employee", "empty-sla-employee@example.com"
    )
    assert empty_employee["id"] != owner["id"]
    client.headers["Authorization"] = f"Bearer {token}"

    response = client.get("/dashboard/sla-summary")
    assert response.status_code == 200
    assert response.json() == {
        "total_tickets": 0,
        "open_tickets": 0,
        "closed_tickets": 0,
        "overdue_tickets": 0,
        "within_sla_tickets": 0,
    }


def test_dashboard_counts_tickets_beyond_ticket_list_page_limit(
    client, db_session, login_as, fixed_evaluation_time
):
    employee, token = login_as("Many Tickets", "many-sla-tickets@example.com")
    due_at = fixed_evaluation_time + timedelta(hours=1)
    for _ in range(12):
        _add_ticket(db_session, employee["id"], due_at=due_at)
    client.headers["Authorization"] = f"Bearer {token}"

    response = client.get("/dashboard/sla-summary")
    assert response.status_code == 200
    assert response.json() == {
        "total_tickets": 12,
        "open_tickets": 12,
        "closed_tickets": 0,
        "overdue_tickets": 0,
        "within_sla_tickets": 12,
    }


def test_dashboard_requires_authentication(client):
    response = client.get("/dashboard/sla-summary")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_missing_or_invalid_due_date_is_not_classified_as_sla_state(
    fixed_evaluation_time,
):
    assert (
        classify_sla_state(
            "open",
            None,
            fixed_evaluation_time,
            priority="medium",
        )
        == "missing"
    )
    assert (
        classify_sla_state(
            "open",
            "not-a-timestamp",
            fixed_evaluation_time,
            priority="medium",
        )
        == "missing"
    )
    assert (
        classify_sla_state(
            "open",
            fixed_evaluation_time,
            fixed_evaluation_time,
            priority="unrecognized",
        )
        == "missing"
    )


def test_business_hour_calculation_uses_approved_calendar():
    monday_open = datetime(2026, 6, 1, 9, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert calculate_due_at("urgent", monday_open).isoformat() == (
        "2026-06-01T10:00:00+05:30"
    )
    assert calculate_due_at("high", monday_open).isoformat() == (
        "2026-06-01T13:00:00+05:30"
    )
    assert calculate_due_at("medium", monday_open).isoformat() == (
        "2026-06-01T17:00:00+05:30"
    )
    assert calculate_due_at("low", monday_open).isoformat() == (
        "2026-06-03T17:00:00+05:30"
    )

    monday_before_open = datetime(
        2026, 6, 1, 8, tzinfo=ZoneInfo("Asia/Kolkata")
    )
    due_at = calculate_due_at("urgent", monday_before_open)
    assert due_at.isoformat() == "2026-06-02T10:00:00+05:30"

    friday_after_close = datetime(
        2026, 6, 5, 17, 30, tzinfo=ZoneInfo("Asia/Kolkata")
    )
    due_at = calculate_due_at("urgent", friday_after_close)
    assert due_at.isoformat() == "2026-06-08T10:00:00+05:30"


def test_ticket_creation_and_priority_change_persist_timezone_aware_due_at(
    client, login_as, monkeypatch
):
    _, token = login_as("SLA Writer", "sla-writer@example.com")
    client.headers["Authorization"] = f"Bearer {token}"

    created = client.post(
        "/tickets",
        json={"title": "Due date response", "priority": "medium"},
    )
    assert created.status_code == 201
    initial_due_at = created.json()["due_at"]
    assert initial_due_at.endswith("+05:30")

    priority_change_time = datetime(
        2026,
        6,
        1,
        17,
        30,
        tzinfo=ZoneInfo("Asia/Kolkata"),
    )
    monkeypatch.setattr(main, "utc_now", lambda: priority_change_time)
    updated = client.patch(
        f"/tickets/{created.json()['id']}",
        json={"priority": "urgent"},
    )
    assert updated.status_code == 200
    expected_due_at = calculate_due_at("urgent", priority_change_time).isoformat()
    assert updated.json()["due_at"] == expected_due_at

    reopened = client.patch(
        f"/tickets/{created.json()['id']}",
        json={"status": "closed"},
    )
    assert reopened.status_code == 200
    closed_due_at = reopened.json()["due_at"]
    reopened = client.patch(
        f"/tickets/{created.json()['id']}",
        json={"status": "open"},
    )
    assert reopened.status_code == 200
    assert reopened.json()["due_at"] == closed_due_at


def test_swagger_lists_protected_dashboard_with_exact_response_fields(client):
    docs_response = client.get("/docs")
    assert docs_response.status_code == 200

    openapi_response = client.get("/openapi.json")
    assert openapi_response.status_code == 200
    operation = openapi_response.json()["paths"]["/dashboard/sla-summary"]["get"]
    assert "security" in operation
    schema_ref = operation["responses"]["200"]["content"]["application/json"][
        "schema"
    ]["$ref"]
    schema_name = schema_ref.rsplit("/", 1)[-1]
    properties = openapi_response.json()["components"]["schemas"][schema_name][
        "properties"
    ]
    assert set(properties) == {
        "total_tickets",
        "open_tickets",
        "closed_tickets",
        "overdue_tickets",
        "within_sla_tickets",
    }
