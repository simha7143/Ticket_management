# Implementation Plan: SLA Tracking

**Branch**: `002-sla-tracking` | **Date**: 2026-12-01 | **Spec**: [spec.md](./spec.md)

**Input**: Proposed SLA Tracking policy in `specs/002-sla-tracking/spec.md`;
approved by Project Owner (Self-review) on 2026-12-02.

## Summary

Extend the existing FastAPI and React application with persisted, timezone-aware
SLA `due_at` values, backend overdue classification, and role-scoped dashboard
counts. Use the existing `Ticket` model, Pydantic schemas, `main.py` routes,
JWT dependency, React components, and Fetch service. The policy is recorded in
the spec and was approved by Project Owner (Self-review) on 2026-12-02.
Implementation remains pending and must follow the approved policy and
storage/API contract.

## Technical Context

**Language/Version**: Python 3.14+ backend; TypeScript/React 19 frontend.

**Primary Dependencies**: FastAPI, Pydantic, SQLAlchemy, Alembic, PyJWT,
pwdlib/Argon2, pytest/FastAPI `TestClient`, React, Vite, Fetch. Playwright is
not currently installed or configured.

**Storage**: SQLite at `ticket-api/ticket.db`; SQLAlchemy sessions through
`ticket-api/database.py`; Alembic migrations under `ticket-api/alembic/`.

**Testing**: pytest under `ticket-api/tests/`. Frontend dependencies include
Vitest and React Testing Library, but no test source or Vitest configuration is
present. Playwright is not present.

**Target Platform**: Browser frontend and HTTP FastAPI server.

**Project Type**: Two existing applications in separate directories.

**Performance Goals**: Dashboard counts must cover the complete role-scoped
ticket set, independent of pagination.

**Constraints**:

- Priorities: `low`, `medium`, `high`, `urgent`
- Statuses: `open`, `in_progress`, `closed`
- Roles: `employee`, `agent`
- Employees: `Ticket.user_id == current_user.id`
- Agents: all accessible tickets
- Ticket/comment IDs must use `_get_accessible_ticket()`
- JWT authentication and database-backed roles must remain unchanged
- Approved SLA policy (Project Owner self-review, 2026-12-02):
  - `urgent`: 1 business hour
  - `high`: 4 business hours
  - `medium`: 1 business day
  - `low`: 3 business days
  - One business day is 8 working hours. Work Monday-Friday, 9:00 AM-5:00 PM
    in `Asia/Kolkata`; exclude weekends and do not exclude holidays. The working
    interval includes 9:00 AM and excludes 5:00 PM.
  - Tickets created during working hours start immediately; tickets created
    outside working hours start at 9:00 AM on the next working day. Priority
    changes recalculate from the change time, with accrual limited to the same
    working calendar and resuming at the next working interval when changed
    outside working hours.
  - Persist due date as `due_at` in the database and ticket API response;
    serialize it as ISO 8601 with timezone information. Interpret existing
    timezone-naive SQLite timestamps as `Asia/Kolkata` local time.
  - Calculate overdue dynamically; it begins strictly after `due_at`. Closed
    tickets count as closed but neither overdue nor within SLA. Reopening
    retains the stored deadline.
  - Backfill existing tickets using their creation timestamps under the
    approved legacy timestamp interpretation and their stored priorities.
- Proposed summary API: `GET /dashboard/sla-summary`; response has exactly
  `total_tickets`, `open_tickets`, `closed_tickets`, `overdue_tickets`, and
  `within_sla_tickets`
- The policy approval gate is complete. Implementation tasks remain unchecked
  and must follow the recorded policy.

## Constitution Check

The plan passes the constitution gates:

- It preserves the existing FastAPI/React architecture.
- It uses Pydantic validation and explicit response schemas.
- It uses SQLAlchemy and Alembic if database changes are approved.
- It preserves employee ownership and agent-wide access.
- It does not introduce another model, API application, dashboard system, or role
  system.
- It requires unit, API, authorization, and E2E coverage.

No constitution violation requires a complexity exception.

## Architecture Overview

SLA logic should have one backend source of truth. The existing repository has
direct route implementations in `main.py` and no implemented CRUD helper in
`crud.py`. The implementation should first extend existing modules rather than
create a parallel architecture.

A small SLA policy/calculation module is technically appropriate if it keeps
policy and calculation logic centralized, but its exact filename is not an
existing repository file and must be introduced only during implementation.
This plan does not invent a name or implementation class.

The existing calculation inputs are:

- `Ticket.created_at`
- `Ticket.priority`
- priority-change time, when priority changes
- `Ticket.status`
- the authenticated evaluation time

The existing authorization inputs are:

- `get_current_user()` from `ticket-api/auth.py`
- `_get_accessible_ticket()` from `ticket-api/main.py`
- employee/agent role checks in `main.py`

## Backend Files to Modify

| File | Existing responsibility | Required modification |
|------|-------------------------|-----------------------|
| `ticket-api/main.py` | FastAPI app, routes, custom errors, CRUD | Integrate approved due-date calculation at creation/update; expose due date and backend overdue state in existing ticket routes; add `GET /dashboard/sla-summary`; retain `_get_accessible_ticket()` and role-scoped list queries |
| `ticket-api/models.py` | SQLAlchemy entities | Persist the SLA due date as `Ticket.due_at` on the existing `Ticket` |
| `ticket-api/schemas.py` | Pydantic request and response models | Extend `TicketRead` with `due_at` and backend SLA-state fields; add a summary response with exactly the five specified names; preserve priority/status enums |
| `ticket-api/database.py` | SQLite engine, sessions, foreign keys | No change unless timezone/database behavior is separately approved |
| `ticket-api/auth.py` | JWT validation and role dependencies | No authentication replacement; continue using `get_current_user()` and `require_role()` |
| `ticket-api/alembic/env.py` | Migration environment | No direct change expected |
| `ticket-api/alembic/versions/` | Migration revisions | Add one migration for `due_at` and backfill existing tickets under the approved policy |
| `ticket-api/crud.py` | Empty placeholder | Do not add duplicate CRUD logic unless an implementation explicitly adopts it; preserve existing `main.py` patterns |
| `ticket-api/security.py` | Password hashing | No change |

## Database Design

The existing `Ticket` model has no SLA field:

- `id`
- `title`
- `description`
- `status`
- `priority`
- `user_id`
- `created_at`

The proposal selects a persisted `due_at` field on the existing `Ticket` table.
A single Alembic migration is required to add the field and backfill existing
rows using their existing `created_at` values and stored priorities. Existing
timezone-naive SQLite timestamps are interpreted as `Asia/Kolkata` local time
for this backfill. The API serializes `due_at` as an ISO 8601 timestamp
including timezone information. Overdue status is dynamic and must not be
persisted. No closure/reopen timestamp is proposed: the current status and
retained due date define the stated behavior. These choices were approved by Project Owner (Self-review) on 2026-12-02.

The plan does not add any other columns or index.

An index is not justified solely by SLA counts. Add an index only after the
approved dashboard query and data volume demonstrate it is necessary.

## SLA Calculation Approach

### Ticket creation

1. `create_ticket()` receives `TicketCreate`, where `priority` is validated
   against the four existing values and omitted priority defaults to `medium`.
2. Ownership is set from `current_user.id`.
3. `Ticket.created_at` is created by the existing UTC-aware model default.
4. The approved policy maps priority to 1 business hour (`urgent`), 4 business
   hours (`high`), 1 business day (`medium`), or 3 business days (`low`).
5. One business day is 8 working hours. Advance only during Monday-Friday,
   9:00 AM-5:00 PM in `Asia/Kolkata`; weekends do not count and holidays are
   not excluded. The working interval includes 9:00 AM and excludes 5:00 PM.
6. If creation occurs within that interval, start immediately. If it occurs
   before 9:00 AM, at or after 5:00 PM, or on a non-working day, start at
   9:00 AM on the next working day.
7. Persist the calculated deadline as `due_at`; serialize it in API responses
   as ISO 8601 with timezone information.

### Proposed business-hours flow

```text
remaining = proposed_duration(ticket.priority)
start = ticket.created_at
due_at = advance_business_time(
    start,
    remaining,
    timezone="Asia/Kolkata",
    working_days="Monday-Friday",
    working_hours="09:00-17:00",
    exclude_holidays=False
)
```

The approved algorithm is ready for implementation. Tests must cover
creation and reprioritization before, during, and after working hours, weekends,
non-excluded weekday holidays, and exact deadline equality. Reprioritization
uses the change instant as its calculation start and accrues only during the
same working calendar; a change outside working hours accrues from the next
working interval.

### Overdue flow

```text
if due_at is missing or invalid:
    state = missing
elif status == "closed":
    state = closed
elif evaluation_time > due_at:
    state = overdue
else:
    state = within_sla
```

This is the approved behavior. The due-date
instant itself is within SLA; overdue begins strictly after it. Closed tickets
are counted as closed and excluded from overdue and within-SLA counts.
Reopening retains the stored deadline. A priority change recalculates and
persists a new deadline from the change time using the new priority. The
frontend displays the backend state and does not independently calculate
overdue status.

## Ticket API Integration

- `ticket-api/schemas.py` must retain Pydantic constraints for the existing
  priorities and statuses.
- `TicketRead` should expose persisted `due_at` as an ISO 8601 timestamp with
  timezone information and the backend-computed overdue state.
- `create_ticket()` must integrate due-date creation after the ticket's
  `created_at` is available.
- `update_ticket()` must recalculate and persist the due date from the
  priority-change time when priority changes.
- Reopening from `closed` to `open` or `in_progress` retains the stored due date.
- `get_tickets()` and `get_ticket()` must use the same overdue-state function.
- `_get_accessible_ticket()` must remain the server-side ticket authorization
  boundary.
- Invalid priority remains HTTP 422 and must not infer any SLA duration.

## Dashboard API Plan

Add the proposed authenticated `GET /dashboard/sla-summary` route to
`ticket-api/main.py`, using `get_current_user()` and an explicit Pydantic
response model. The response has exactly five fields:
`total_tickets`, `open_tickets`, `closed_tickets`, `overdue_tickets`, and
`within_sla_tickets`. The API is the source of truth; the frontend must not
recalculate overdue status.

Proposed counting rules:

- Employee base query: `Ticket.user_id == current_user.id`
- Agent base query: all tickets
- Total: all accessible tickets
- Open: status is `open` or `in_progress`
- Closed: status is `closed`
- Within SLA: open tickets with due date greater than or equal to evaluation time
- Overdue: open tickets with due date earlier than evaluation time
- No priority groups or extra response fields

Counts must cover the complete role-scoped result set, not the existing
`skip/limit` page. Open and closed partition total; overdue and within-SLA are
mutually exclusive subsets of open tickets when all due dates are present.

## Frontend Files to Modify

| File | Existing responsibility | Planned modification |
|------|-------------------------|----------------------|
| `ticket-frontend/src/types/ticket.ts` | Ticket, payload, filter, and API types | Add the agreed SLA fields and exact five-field dashboard summary type; preserve existing status/priority unions |
| `ticket-frontend/src/services/ticketApi.ts` | Fetch, bearer token, endpoint calls | Add the `GET /dashboard/sla-summary` service call and preserve `requestJson`, `setAccessToken`, and bearer handling |
| `ticket-frontend/src/components/TicketCard.tsx` | Ticket list card display | Display the agreed due date and backend-provided text-plus-style overdue indicator |
| `ticket-frontend/src/components/TicketDetails.tsx` | Ticket detail and status update | Display due date/backend SLA state; preserve loading, retry, success, and status-update states |
| `ticket-frontend/src/components/TicketList.tsx` | Ticket filtering and list loading | Pass SLA fields to cards and preserve loading/empty/error behavior |
| `ticket-frontend/src/App.tsx` | Auth state, navigation, dashboard totals | Fetch and display the five backend summary fields; do not calculate overdue status or dashboard SLA counts from a browser-side ticket subset |
| `ticket-frontend/src/components/StatusBadge.tsx` | Status/priority badges | Optionally extend the existing badge pattern for readable SLA state; do not duplicate status enums |
| `ticket-frontend/src/components/TicketForm.tsx` | Create ticket form | No client-supplied due-date field; priority remains one of the existing values |
| `ticket-frontend/src/App.css` | Application styling | Add accessible overdue, within-SLA, and missing-SLA styles |

The browser should format timezone-aware API dates but must not independently
calculate overdue status. It consumes the exact five dashboard summary fields
from the backend. Existing loading, error, and empty components should remain
in use.

## Testing Strategy

### Unit Tests

Add SLA calculation tests beside the existing backend test modules or in a
focused module introduced only for centralized SLA logic.

Required coverage for the approved policy:

- The four approved priority durations
- Business-hours behavior with Monday-Friday, 09:00-17:00 `Asia/Kolkata`
- Weekend boundaries and a weekday public holiday that is not excluded
- Working-hour boundaries, including the resolved outside-hours start rule
- Due-time exact equality
- A few minutes before/after deadline
- Closed tickets excluded from overdue/within-SLA; reopen retains the stored due date
- Priority changes recalculate from the priority-change time
- Missing/invalid priority
- Fixed `Asia/Kolkata` timezone fixtures and the approved legacy timestamp interpretation

Use controlled datetimes rather than real-time waiting.

### API Tests

Extend:

- `ticket-api/tests/test_tickets.py`
- `ticket-api/tests/test_auth.py`
- `ticket-api/tests/conftest.py`

Required coverage:

- Ticket create exposes the approved SLA fields
- Ticket update recalculates from priority-change time and retains the deadline
  on reopen
- List/detail expose consistent SLA state
- Invalid priority returns HTTP 422
- Missing create priority uses `medium`
- Missing update priority leaves the existing deadline behavior unchanged
- Employee cannot access another employee's ticket SLA
- Employee dashboard is ownership-scoped
- Agent dashboard includes all tickets
- Missing/invalid authentication returns HTTP 401
- No-ticket dashboard returns zeros
- Dashboard returns exactly the five specified fields
- Closed/reopened behavior matches the approved definitions

### Frontend Tests

No Vitest source/config currently exists. A minimal Vitest/React Testing Library
setup must be added if implementation proceeds.

Required coverage:

- Due-date rendering
- Overdue text indicator
- Missing-SLA state
- Rendering the five dashboard count fields without local overdue calculation
- Loading, empty, and API error states
- Existing priority/status controls
- Service bearer/header behavior

### Playwright E2E

Add Playwright setup and at least one workflow:

1. Sign in as an employee.
2. Create a controlled-priority ticket.
3. Open its details.
4. Verify its due date and controlled overdue state.
5. Verify dashboard counts.
6. Sign out.
7. Sign in as an agent.
8. Verify agent-wide visibility and dashboard counts.

The E2E test must use controlled server/data time rather than real delay.

## Implementation Sequence

1. Use the approved policy, including its accepted legacy timestamp
   interpretation, and establish controlled test fixtures.
2. Add the backend calculation with controlled unit tests.
3. Use the specified `due_at` field and timezone-aware ISO 8601 API
   serialization contract.
4. Add the due-date model field and Alembic migration/backfill under the
   approved policy.
5. Integrate calculation with create/update/list/detail routes.
6. Add the permission-scoped dashboard API.
7. Add backend API and authorization tests.
8. Extend frontend types and `ticketApi.ts`.
9. Add due-date/overdue UI to cards and details.
10. Add dashboard backend-summary UI.
11. Add frontend unit tests.
12. Add the Playwright E2E workflow.
13. Run full backend/frontend regression and build checks.

## Risk and Compatibility Review

| Risk | Mitigation |
|------|------------|
| Existing tickets have no due date | Backfill from existing creation timestamps and priorities using the approved `Asia/Kolkata` interpretation |
| API response compatibility | Preserve existing fields and add only approved optional or explicit SLA fields |
| Timezone inconsistency | Use timezone-aware values and one backend policy authority |
| Incorrect boundary behavior | Centralize calculation and use controlled exact-time tests |
| Employee access leak | Preserve `_get_accessible_ticket()` and filter dashboard queries before aggregation |
| Dashboard mismatch | Aggregate the complete role-scoped database query, not a 100-ticket frontend subset |
| Closed/reopen inconsistency | Apply the approved exclusion and retained-deadline behavior |
| Historical timestamp semantics | Self-review approval accepts interpreting timezone-naive stored values as `Asia/Kolkata` despite the UTC model default; migration/backfill must implement this interpretation consistently. |
| Existing tests breaking | Run targeted tests, then full pytest/build/lint suites |
| Approved policy changed unintentionally | Implement the recorded values; obtain approval before changing policy |

## Assumptions and Approval Record

**Approval status**: APPROVED  
**Reviewer**: Project Owner (Self-review)  
**Approval date**: 2026-12-02

The policy approval gate is complete. Approval covers the durations, calendar,
outside-hours boundaries, historical timestamp interpretation, `due_at` field,
timezone-aware ISO 8601 serialization, priority-change calculation, overdue
comparison, and closed/reopened behavior. Implementation tasks remain pending.

The reviewer explicitly accepted interpreting timezone-naive SQLite timestamps
as `Asia/Kolkata` local time for backfill despite the existing model's
timezone-aware UTC default.

## Project Structure

### Documentation

```text
specs/002-sla-tracking/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── checklists/
```

### Source

```text
ticket-api/
├── main.py
├── models.py
├── schemas.py
├── auth.py
├── database.py
├── security.py
├── alembic/
└── tests/

ticket-frontend/
└── src/
    ├── App.tsx
    ├── components/
    ├── services/
    └── types/
```

**Structure Decision**: Extend the existing applications. Do not add a parallel
ticket model, API application, authentication system, or dashboard implementation.
