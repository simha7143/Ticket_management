# Tasks: Ticket Search and Filtering

**Input**: Design documents from `/specs/001-ticket-search-filter/`

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md),
[research.md](./research.md), [data-model.md](./data-model.md),
[contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Organization**: Tasks are grouped by user story so each story can be implemented
and tested as an increment. Tests are included because the project constitution
and feature request require unit, API, and authorization coverage.

## Phase 1: Setup

**Purpose**: Add the minimal frontend test tooling needed for the planned unit
tests. Backend pytest and API test fixtures already exist.

- [x] T001 Add Vitest, jsdom, and React Testing Library development dependencies and a `test` script in `ticket-frontend/package.json`
- [ ] T002 Configure Vitest to use jsdom and discover TypeScript tests in `ticket-frontend/vitest.config.ts`

---

## Phase 2: Foundational

**Purpose**: Shared production infrastructure required before user stories.

No new shared production infrastructure is required. Reuse the existing FastAPI
authentication, SQLAlchemy query, React API service, and backend test fixtures.
Complete Phase 1 before running frontend unit tests.

---

## Phase 3: User Story 1 - Search by Ticket Title (Priority: P1)

**Goal**: Let authenticated employees and agents find accessible tickets by a
trimmed, case-insensitive title substring while preserving current list behavior.

**Independent Test**: Search as an authenticated user and verify that results
contain the keyword in their titles, case differences do not affect matches,
blank input behaves as omitted, and invalid or unmatched queries behave as
specified.

### Tests for User Story 1

- [ ] T003 [P] [US1] Add API tests for case-insensitive title substring matching, omitted and blank keywords, the 100-character boundary, 422 validation, and no matches in `ticket-api/tests/test_tickets.py` (FR-001, FR-002, FR-008, FR-009, FR-010)
- [ ] T004 [P] [US1] Add API-client unit tests for trimmed keyword query serialization, omission of blank keywords, and preservation of status, priority, skip, and limit in `ticket-frontend/src/services/ticketApi.test.ts` (FR-001, FR-008)
- [ ] T005 [P] [US1] Add component tests for the labeled keyword input, entered value changes, and clearing search in `ticket-frontend/src/components/TicketFilters.test.tsx` (FR-001, FR-008)
- [ ] T006 [P] [US1] Add ticket-list tests for applying the keyword, loading and error handling, and the no-match empty state in `ticket-frontend/src/components/TicketList.test.tsx` (FR-001, FR-010)

### Implementation for User Story 1

- [ ] T007 [US1] Add the optional keyword field to `TicketFilterParams` in `ticket-frontend/src/types/ticket.ts` (FR-001)
- [ ] T008 [P] [US1] Validate and trim the optional keyword, reject values over 100 trimmed characters, and apply case-insensitive title substring matching in the authenticated ticket-list query in `ticket-api/main.py` (FR-001, FR-002, FR-008, FR-009)
- [ ] T009 [US1] Serialize a non-blank trimmed keyword in the existing ticket-list request while preserving current filters and pagination in `ticket-frontend/src/services/ticketApi.ts` (FR-001, FR-008)
- [ ] T010 [P] [US1] Add an accessible keyword input and change callback while preserving status, priority, and reset controls in `ticket-frontend/src/components/TicketFilters.tsx` (FR-001, FR-008)
- [ ] T011 [US1] Wire keyword state into ticket loading, dependencies, filtered-state reporting, and the no-results message in `ticket-frontend/src/components/TicketList.tsx` (FR-001, FR-010)

**Checkpoint**: Title search works independently; employees remain scoped by
the existing authenticated-user query and agents retain the existing all-ticket
scope.

---

## Phase 4: User Story 2 - Filter Tickets by Status (Priority: P1)

**Goal**: Preserve status-only filtering alongside title search. The existing
API and UI already provide status filtering, so this phase adds focused
regression coverage rather than duplicate production behavior.

**Independent Test**: Select a supported status with no keyword and verify the
existing status-only results and reset behavior remain unchanged. The backend
status and invalid-value checks are already present in
`ticket-api/tests/test_tickets.py`.

### Tests for User Story 2

- [ ] T012 [P] [US2] Add frontend regression tests for status-only selection, supported status values, and resetting status together with keyword and priority in `ticket-frontend/src/components/TicketFiltersStatus.test.tsx` (FR-003, FR-008)

**Checkpoint**: Status-only filtering remains independently usable and continues
to pass the existing API status and validation tests.

---

## Phase 5: User Story 3 - Combine Filters Within Role Permissions (Priority: P1)

**Goal**: Ensure combined filters return only tickets matching both criteria
within the caller's existing authorization scope.

**Independent Test**: Search with both keyword and status as an employee and as
an agent; verify the employee sees only their own matches and the agent sees all
matching owners' tickets.

### Tests for User Story 3

- [ ] T013 [P] [US3] Add API integration tests proving keyword and status filters are conjunctive and pagination is applied to filtered results in `ticket-api/tests/test_tickets.py` (FR-003, FR-004, FR-007)
- [ ] T014 [P] [US3] Add positive and negative authorization tests proving employees cannot discover other owners' matching tickets, agents can search all owners, and unauthenticated searches return 401 in `ticket-api/tests/test_auth.py` (FR-005, FR-006, FR-007, FR-011)

**Checkpoint**: Combined search and status results preserve employee ownership,
agent-wide access, authentication, and pagination.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Document the request behavior and validate the complete feature.

- [ ] T015 [P] Document the optional keyword, matching rules, status values, and validation errors in `ticket-api/API_SPECIFICATION.md` (FR-001, FR-002, FR-003, FR-008, FR-009)
- [ ] T016 Add a repeatable isolated-database performance test that measures 100 searches over 10,000 tickets and verifies the 95th-percentile latency target in `ticket-api/tests/test_tickets.py` (SC-006)
- [ ] T017 Run the backend and frontend tests, frontend build and lint, and the 10,000-ticket latency check in `specs/001-ticket-search-filter/quickstart.md` (SC-001, SC-002, SC-003, SC-004, SC-005, SC-006)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; required only to run the new frontend unit
  tests.
- **Foundational (Phase 2)**: No new work; existing authentication, database,
  API, and backend test infrastructure are reused.
- **User Stories (Phase 3+)**: All depend on Phase 1 for frontend tests.
- **Polish (Phase 6)**: Depends on the desired user stories being complete.

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Setup. Adds keyword search to the
  existing listing and does not require the other stories.
- **User Story 2 (P1)**: Can be tested after Setup independently of User Story 1;
  production status filtering already exists.
- **User Story 3 (P1)**: Depends on User Story 1's keyword behavior and the
  existing User Story 2 status filter; it verifies the combined query and role
  boundaries.

### Within Each User Story

- Write and run the story's tests before its implementation tasks.
- Complete the shared `TicketFilterParams` type before serializing keyword
  requests in the frontend service.
- Complete the filter controls before wiring their state into `TicketList`.
- Keep employee ownership scope and agent-wide visibility in the existing
  authenticated ticket query; do not authorize search results on the client.

### Database and API Scope

- Use the existing `Ticket.title`, `Ticket.status`, and `Ticket.user_id` fields
  as documented in [data-model.md](./data-model.md).
- No database schema, migration, or new endpoint is required.
- Extend the existing ticket-list query contract in
  [contracts/get-tickets.md](./contracts/get-tickets.md).

### Parallel Opportunities

- After Setup, T003–T006 can be written in parallel because they touch separate
  backend or frontend test files.
- After T007, T008 and T010 can proceed in parallel because they change separate
  files and do not depend on one another.
- T012 can be developed independently of User Story 1 because it covers the
  existing status filter in a separate test file.
- T013 and T014 can proceed in parallel because they cover distinct API test
  files.
- T015 can proceed alongside independent story work; T016 is the final
  validation gate.

## Parallel Example: User Story 1

```text
After T001-T002, run these independent test-writing tasks in parallel:
Task: T003 API keyword behavior tests in ticket-api/tests/test_tickets.py
Task: T004 request serialization tests in ticket-frontend/src/services/ticketApi.test.ts
Task: T005 filter control tests in ticket-frontend/src/components/TicketFilters.test.tsx
Task: T006 ticket list tests in ticket-frontend/src/components/TicketList.test.tsx
```

## Implementation Strategy

### MVP First

1. Complete frontend test setup.
2. Complete User Story 1 to deliver title search alongside the already-existing
   status filter.
3. Validate User Story 1 independently.
4. Require the User Story 3 employee/agent authorization tests to pass before
   releasing the search feature.

### Incremental Delivery

1. Add and validate title search (User Story 1).
2. Verify status-only behavior and reset interactions remain intact (User Story
   2).
3. Validate combined filters, employee ownership isolation, and agent-wide
   access (User Story 3).
4. Update the API specification and run all checks in the quickstart guide.

## Notes

- Every task uses the required checkbox, sequential ID, optional parallel marker,
  user-story label where applicable, and a concrete file path.
- `[P]` tasks use distinct files and have no dependency on unfinished work.
- No migration or database-schema task is included because the feature uses
  existing ticket fields.
- Task-specific validation values are governed by the feature spec and
  [data-model.md](./data-model.md).
