# SLA API Contract

This contract records the proposed API behavior from `spec.md`. The proposal
remains pending peer approval. The ticket due-date field name and serialized
timestamp convention must be agreed before implementation.

## Existing Ticket Routes

- `POST /tickets`
- `GET /tickets`
- `GET /tickets/{ticket_id}`
- `PATCH /tickets/{ticket_id}`
- `DELETE /tickets/{ticket_id}`

Existing response fields remain:

- `id`
- `title`
- `description`
- `status`
- `priority`
- `user_id`
- `created_at`

Ticket responses are proposed to include the persisted timezone-aware SLA due
date and backend-computed overdue state. Do not invent their field names before
the API contract is finalized. Do not persist overdue status.

## Proposed Dashboard Summary

- Method and path: `GET /dashboard/sla-summary`
- Authentication: existing JWT bearer authentication is required.
- Response contains exactly these five integer fields and no additional summary
  fields:
  - `total_tickets`
  - `open_tickets`
  - `closed_tickets`
  - `overdue_tickets`
  - `within_sla_tickets`

Definitions:

- `total_tickets`: all tickets visible to the authenticated user.
- `open_tickets`: tickets whose status is not `closed` (`open` or
  `in_progress`).
- `closed_tickets`: tickets whose status is `closed`.
- `overdue_tickets`: open tickets whose SLA due date is earlier than the
  evaluation time.
- `within_sla_tickets`: open tickets whose SLA due date is equal to or later
  than the evaluation time.

The counts cover the complete permitted ticket set, independent of list
pagination. No priority groups are included. Employees see only their own
counts; agents see all tickets. Closed tickets are excluded from overdue and
within-SLA counts.

## Proposed SLA Policy

- `urgent`: 1 business hour.
- `high`: 4 business hours.
- `medium`: 1 business day.
- `low`: 3 business days.
- Monday-Friday, 9:00 AM-5:00 PM in `Asia/Kolkata`.
- Weekends are excluded; public holidays are not excluded in this version.
- The SLA starts at ticket creation.
- Priority changes recalculate and persist the due date from the change time.
- Closing stops overdue counting; reopening retains the stored due date.
- Existing tickets receive a due date from their existing creation timestamp
  and stored priority during migration.

These values and behaviors are proposed, not peer-approved. Business-day
arithmetic, off-hours start boundaries, historical SQLite timestamp
interpretation, and due-date field naming remain open.

## Authorization and Validation

- Missing or invalid credentials: HTTP 401.
- Employee access to another employee's ticket: existing 403 or not-found
  behavior.
- Employee dashboard summary: owned tickets only.
- Agent dashboard summary: all tickets.
- Invalid priority: HTTP 422.
- Missing create priority: existing `medium` default.
- Missing update priority: existing priority unchanged.
- Never expose passwords, password hashes, or authentication credentials.
