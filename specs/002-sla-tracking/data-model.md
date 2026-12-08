# SLA Tracking Data Model

## Existing Ticket Entity

The existing `Ticket` SQLAlchemy entity is in `ticket-api/models.py`.

Fields:

- `id`
- `title`
- `description`
- `status`
- `priority`
- `user_id`
- `created_at`

Constraints:

- Status is `open`, `in_progress`, or `closed`.
- Priority is `low`, `medium`, `high`, or `urgent`.
- `user_id` references `users.id` with `RESTRICT` on delete.
- `created_at` is declared timezone-aware and currently uses a UTC timestamp
  default.

## Proposed SLA Information

The proposal selects a persisted due date on the existing ticket table and
dynamic overdue calculation. The due-date column and API field name, SQLAlchemy
type/serialization convention, and treatment of timezone-naive timestamps
already stored by SQLite remain unresolved and pending peer approval. Do not
invent a field name or perform a backfill until those decisions are recorded.

The migration proposal adds only the due-date field and backfills existing
tickets using each row's existing creation timestamp and stored priority. It
does not persist an overdue field or add closure/reopen event timestamps.

## Proposed Lifecycle

- SLA starts at ticket creation.
- A priority change recalculates and persists the due date from the
  priority-change time using the new priority's proposed duration.
- A closed ticket is excluded from overdue and within-SLA counts; its stored due
  date is retained.
- Reopening retains the stored due date. If it is earlier than the current
  evaluation time, the reopened ticket is overdue.

These are proposed behaviors, not peer-approved policy yet.

## Remaining Data Decisions

- Agree on the persisted due-date column and API response field names.
- Agree how to serialize timezone-aware due dates through SQLite and the API.
- Agree how to interpret existing timezone-naive SQLite `created_at` values
  when backfilling in the `Asia/Kolkata` policy timezone.
- Confirm treatment of creation or priority changes outside working hours,
  including the 5:00 PM boundary, and whether one business day means eight
  counted business hours.
