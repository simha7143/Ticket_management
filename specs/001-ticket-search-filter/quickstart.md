# Quickstart: Ticket Search and Filtering Validation

## Prerequisites

- Python dependencies are installed in `ticket-api/`.
- Node.js dependencies are installed in `ticket-frontend/`.
- The existing API test suite and frontend scripts are available.

## Backend API and Authorization Tests

From `ticket-api/`, run:

```powershell
uv run pytest -q tests/test_tickets.py tests/test_auth.py
```

The tests should verify title substring matching, case-insensitivity, supported
status validation, combined-filter behavior, empty results, authentication,
employee ownership isolation, agent access, and preservation of pagination.

## Frontend Unit Tests

From `ticket-frontend/`, run:

```powershell
npm run test -- --run
```

The tests should verify the keyword and status controls, clearing/resetting
filters, correct query parameter construction, and visible empty/error states.

## Search Performance Check

The backend test suite includes an isolated performance check that seeds 10,000
tickets in its in-memory test database, performs 100 title searches, and verifies
that at least 95% complete within two seconds. Run it from `ticket-api/`:

```powershell
uv run pytest -q tests/test_tickets.py -k search_performance_10k
```

The check must not read from or write to the application's `ticket.db`.

## Frontend Static Checks

From `ticket-frontend/`, run:

```powershell
npm run build
npm run lint
```

Both commands should complete successfully.

## Manual End-to-End Scenario

1. Start the API and frontend using the existing project instructions.
2. Sign in as an employee and create or identify owned tickets with different
   titles and statuses.
3. Search using a case-insensitive title fragment and verify only matching
   owned tickets appear.
4. Add a status filter and verify every result satisfies both filters.
5. Sign in as a different employee and confirm the first employee's matching
   tickets are not visible.
6. Sign in as an agent and confirm matching tickets owned by multiple employees
   are visible.
7. Try an unsupported status and an overlength keyword; confirm each is reported
   as invalid without exposing results.
