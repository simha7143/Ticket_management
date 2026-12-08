# SLA Tracking Validation Quickstart

This guide is for validation after the proposed policy is peer-approved and
implemented. It does not implement or execute SLA changes.

## Prerequisites

- Peer approval of the policy in `spec.md`
- Resolution of business-day arithmetic, off-hours accrual, historical
  SQLite timestamp interpretation, and due-date field/serialization details
- Implementation and Alembic backfill of the persisted due date
- Backend dependencies:

```powershell
cd ticket-api
uv sync
```

- Frontend dependencies:

```powershell
cd ticket-frontend
npm install
```

- `JWT_SECRET_KEY` available
- Controlled date/time fixtures

## Backend Unit and API Tests

```powershell
cd ticket-api
uv run pytest -v tests/test_tickets.py
uv run pytest -v tests/test_auth.py
```

Start the API:

```powershell
uv run uvicorn main:app --reload
```

Verify through `/docs`:

- Employee only sees owned-ticket SLA data
- Agent can view all ticket SLA data
- `GET /dashboard/sla-summary` returns exactly
  `total_tickets`, `open_tickets`, `closed_tickets`, `overdue_tickets`, and
  `within_sla_tickets`
- Dashboard counts match the role scope and include all permitted tickets
- Invalid priority returns HTTP 422
- Missing/invalid authentication returns HTTP 401
- Closed tickets are excluded from overdue/within-SLA counts
- Reopened tickets retain the stored due date
- A weekday public holiday is counted as a normal working day

## Frontend Validation

```powershell
cd ticket-frontend
npm run dev
npm run build
npm run lint
npm run test -- --run
```

Verify:

- Due date appears in list/detail
- Overdue indicator includes text
- Dashboard counts come from backend summary
- Frontend renders backend overdue state and does not calculate overdue status
- Loading, empty, and error states remain usable
- Employee/agent authorization remains unchanged

## Playwright Validation

After Playwright setup:

1. Sign in as an employee.
2. Create a controlled-priority ticket.
3. Open the ticket and verify its due date and state.
4. Verify dashboard counts.
5. Sign out.
6. Sign in as an agent.
7. Verify agent-wide ticket and dashboard behavior.

The workflow must control server/test time and must not wait for a real deadline.
