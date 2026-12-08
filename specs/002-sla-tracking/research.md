# SLA Tracking Research

## Decision: Preserve the existing architecture

**Decision**: Extend `ticket-api/main.py`, `ticket-api/models.py`,
`ticket-api/schemas.py`, the existing React components, and
`ticket-frontend/src/services/ticketApi.ts`.

**Rationale**: The repository has direct FastAPI routes, direct SQLAlchemy
sessions, and no implemented CRUD abstraction or existing dashboard service.

**Alternatives considered**:

- Separate SLA application: rejected as a duplicate architecture.
- Separate dashboard implementation: rejected due to authorization and count
  consistency risks.

## Decision: Record proposed policy values without claiming approval

**Decision**: Record the user's proposed durations and calendar in `spec.md`,
but keep them explicitly pending peer approval. Implementation remains blocked
until that approval and the listed boundary decisions are recorded.

**Rationale**: The proposal is specific but has not been identified as peer
approved. It must not be silently promoted to an approved implementation
default.

**Alternatives considered**:

- Changing the proposed values: rejected because the user explicitly supplied
  them.
- Frontend policy constants: rejected because backend authority is required.

## Decision: Preserve timezone-aware timestamps

**Decision**: Use timezone-aware timestamps and an explicit approved timezone
interpretation.

**Rationale**: Existing `Ticket.created_at` uses a timezone-aware SQLAlchemy
column and UTC model default.

**Alternatives considered**:

- Browser timezone as authority: rejected as inconsistent across clients.
- Naive SQLite datetime: rejected as ambiguous for exact boundaries.

## Decision: Backend-computed overdue state

**Decision**: The API should classify overdue state; frontend code should format
and display it.

**Rationale**: This keeps list, detail, and dashboard behavior consistent.

**Alternatives considered**:

- Frontend-only classification: rejected because timezone and active-state
  policy would vary.
- Independent route-level calculations: rejected due to inconsistency risk.

## Decision: Persist due date under the proposal

**Decision**: The proposal selects a persisted due date with dynamic overdue
classification and a migration backfill based on existing creation timestamps
and priorities. No overdue boolean or closure/reopen event timestamp is
proposed.

**Rationale**: The user explicitly proposed persistent deadlines and historical
backfill. Peer approval and timestamp/field-contract decisions are still
required before implementation.

**Alternatives considered**:

- Dynamic due dates: not the current proposal.
- Persisted overdue flags: not the current proposal; overdue is evaluated at
  request time.

## Decision: Proposed backend summary route

**Decision**: The proposed route is `GET /dashboard/sla-summary`; its response
has exactly `total_tickets`, `open_tickets`, `closed_tickets`,
`overdue_tickets`, and `within_sla_tickets`.

**Rationale**: The existing frontend requests at most 100 tickets and aggregates
in-browser. That is incomplete for dashboard totals and mixes data retrieval
with summary policy.

**Alternatives considered**:

- Existing paginated ticket list only: rejected for complete-count accuracy.
- Frontend-only dashboard: rejected for authorization and consistency.

## Remaining Unresolved Decisions

- Peer approval of the recorded policy proposal.
- Whether a business day means eight counted business hours.
- Accrual behavior for creation or priority changes outside working hours,
  including the exact 5:00 PM boundary.
- Interpretation of timezone-naive historical SQLite timestamps during
  `Asia/Kolkata` backfill.
- Persisted due-date column/API field name and timestamp serialization.
