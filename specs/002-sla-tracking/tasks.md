# Tasks: SLA Tracking

**Input**: `specs/002-sla-tracking/spec.md`, `specs/002-sla-tracking/plan.md`, and supporting design documents.

**Organization**: Tasks are grouped in implementation order. Story labels are included where a task serves a user story.

**Approval record for the policy in [spec.md](./spec.md)**:
**Approval status**: APPROVED  
**Reviewer**: Project Owner (Self-review)  
**Approval date**: 2026-12-02

The reviewer accepted the
`Asia/Kolkata` interpretation of timezone-naive SQLite timestamps for backfill
despite the existing model's UTC default. T001-T003 and T015 record completed
approval checks; implementation tasks remain unchecked.

## Phase 1: Backend SLA Calculation

**Purpose**: Implement the shared backend source of truth for SLA calculation and classification.

- [x] T001 [US4] Record approval for the priority durations (`urgent` 1 business hour, `high` 4 business hours, `medium` 1 business day, `low` 3 business days; one business day is 8 working hours) by Project Owner (Self-review), 2026-12-02 (FR-001 to FR-004, FR-004a).
- [x] T002 [US4] Record approval for the Monday-Friday, 9:00 AM-5:00 PM `Asia/Kolkata` calendar, inclusive 9:00 AM/exclusive 5:00 PM boundary, weekend exclusion, no-holiday-exclusion rule, and outside-hours creation start at 9:00 AM on the next working day by Project Owner (Self-review), 2026-12-02 (FR-004, FR-004a, FR-005).
- [x] T003 [US4] Record approval for ticket creation as the SLA start event, priority-change time as the recalculation anchor with accrual resuming at the next working interval when outside hours, strict-after overdue comparison, closed-ticket exclusion, and retained due date on reopen by Project Owner (Self-review), 2026-12-02 (FR-003, FR-004, FR-004a, FR-010 to FR-014).
- [ ] T004 [P] [US4] Implement the approved priority mapping for `urgent` 1 business hour, `high` 4 business hours, `medium` 1 business day, and `low` 3 business days (FR-001, FR-003).
- [ ] T005 [US4] Implement timezone-aware ticket due-date calculation from ticket creation or priority-change time using the approved business-time rules (FR-002, FR-004, FR-004a, FR-005).
- [ ] T006 [P] [US4] Implement the approved Monday-Friday, 9:00 AM-5:00 PM `Asia/Kolkata` business-hours advance rule, with an inclusive 9:00 AM start and exclusive 5:00 PM end (FR-004).
- [ ] T007 [P] [US4] Exclude weekends and count weekday public holidays as ordinary working days under the approved policy (FR-004).
- [ ] T008 [US4] Centralize overdue classification so list, detail, and dashboard routes use one result for a fixed evaluation time in `ticket-api/main.py` (FR-010 to FR-016).
- [ ] T009 [US2] Implement overdue detection for active tickets as overdue only when the controlled evaluation time is strictly later than `due_at`; exact equality remains within SLA in `ticket-api/main.py` (FR-010 to FR-012, acceptance 11-15).
- [ ] T010 [US2] Count closed tickets as closed but exclude them from overdue and within-SLA states while retaining their due date, as approved (FR-013, acceptance 16-17).
- [ ] T011 [US4] Preserve the stored deadline when a ticket is reopened; classify it against current time when it becomes open or in progress (FR-014, acceptance 18-20).
- [ ] T012 [US4] On a priority change, recalculate and persist the due date from the priority-change time using the new priority's approved duration (FR-003, acceptance 5).
- [ ] T013 [US1] Return or derive missing-SLA state without selecting an arbitrary duration in `ticket-api/main.py` and `ticket-api/schemas.py` (FR-008, FR-009, FR-031, acceptance 36).

**Checkpoint**: Shared backend calculation and classification are ready for route and persistence integration.

## Phase 2: Database and Migration

**Purpose**: Persist the approved due-date field and backfill existing records.

- [ ] T014 [US4] Confirm the approved persisted `due_at` design and migration/backfill requirements against the spec and plan before editing the model (FR-008).
- [x] T015 [P] [US4] Verify the approved `due_at` field, timezone-aware ISO 8601 serialization, business-time rules, and `Asia/Kolkata` interpretation of timezone-naive historical timestamps; record that the reviewer accepted its difference from the existing UTC model default (FR-004a, FR-005, FR-008, FR-009).
- [ ] T016 [US4] Add the approved persisted `due_at` field to the existing `Ticket` entity only; do not persist overdue status (FR-008, FR-034, FR-035).
- [ ] T017 [US4] Confirm the migration adds no unrequested closure or reopen timestamp fields beyond the approved `due_at` contract (FR-013, FR-014).
- [ ] T018 [US4] Create one Alembic revision to add `due_at` and backfill existing tickets using their existing creation timestamps, interpreted as `Asia/Kolkata` local time when timezone-naive, and stored priorities (FR-009, FR-035).
- [ ] T019 [US4] Add no migration or index solely for SLA counts unless persisted dashboard query profiling or approved policy justifies a schema change (plan Database Design).
- [ ] T020 [US4] Test migration backfill for existing `Ticket` records, including the approved `Asia/Kolkata` interpretation of timezone-naive creation timestamps and all valid priorities (FR-009, edge cases).
- [ ] T021 [US4] Verify backward compatibility for existing `Ticket.status`, `Ticket.priority`, `Ticket.created_at`, and owner fields against `ticket-api/models.py` and `ticket-api/tests/test_tickets.py` (FR-009, acceptance 36).

**Checkpoint**: The due-date migration and backfill are tested; overdue remains dynamically calculated.

## Phase 3: Backend API

**Purpose**: Integrate SLA behavior into existing ticket routes and the dashboard.

- [ ] T022 [US4] Add contract tests before implementation for the ticket `due_at` field, timezone-aware ISO 8601 serialization, SLA response fields, and exact dashboard response fields in `ticket-api/tests/test_tickets.py` (FR-005, FR-036, FR-040).
- [ ] T023 [US4] Extend `TicketRead` and add a dashboard response schema with exactly the five proposed count fields in `ticket-api/schemas.py`; preserve existing priority/status Literal validation (FR-006, FR-007, FR-039).
- [ ] T024 [US4] Integrate due-date calculation into `create_ticket()` in `ticket-api/main.py` after the existing `Ticket.created_at` value is available (FR-002, FR-003, acceptance 1-4).
- [ ] T025 [US4] Recalculate and persist the deadline from the priority-change time; preserve the stored deadline on reopen in `update_ticket()` without trusting client ownership or role fields (FR-003, FR-014, AC-007).
- [ ] T026 [US1] Add the `due_at` field and backend overdue state to `TicketRead` responses from `get_tickets()` and `get_ticket()` in `ticket-api/main.py` (FR-005, FR-015, FR-027).
- [ ] T027 [US1] Preserve `_get_accessible_ticket()` for every client-supplied ticket ID in `ticket-api/main.py` so employee and agent SLA detail responses remain authorization-checked (AC-003, AC-006, AC-007).
- [ ] T028 [US3] Implement authenticated `GET /dashboard/sla-summary` with an explicit response model containing exactly the five specified fields (FR-017 to FR-026).
- [ ] T029 [US3] Calculate `total_tickets`, `open_tickets`, and `closed_tickets` from the complete employee/agent-scoped query (FR-017, FR-022 to FR-025).
- [ ] T030 [US3] Calculate `overdue_tickets` and `within_sla_tickets` from open tickets using the shared backend classification and strict-after boundary (FR-018, FR-019, FR-021).
- [ ] T031 [US3] Ensure closed tickets contribute to total and closed counts only, and the dashboard response contains no priority groups or extra fields (FR-020, FR-022, FR-025).
- [ ] T032 [US3] Ensure dashboard aggregation covers the complete role-scoped result set rather than `skip/limit` page boundaries in `ticket-api/main.py` (FR-026).
- [ ] T033 [US1] Reject invalid priority values in create/update with existing Pydantic validation in `ticket-api/schemas.py`; do not infer a due date or silently default invalid input (FR-006, FR-039).
- [ ] T034 [US1] Preserve the existing create default `medium` and omitted-update behavior in `ticket-api/schemas.py` and `ticket-api/main.py` (FR-007, acceptance 34-35).
- [ ] T035 [US1] Preserve existing HTTP 401/403/404/422 and safe response behavior for SLA ticket/dashboard operations in `ticket-api/main.py` (AC-001, AC-003, FR-036).

**Checkpoint**: Ticket and dashboard APIs consistently expose the peer-approved SLA contract and enforce authorization.

## Phase 4: Frontend Ticket Integration

**Purpose**: Display SLA information in existing ticket list/detail views.

- [ ] T036 [P] [US1] Extend the existing `Ticket` interface and API payload types in `ticket-frontend/src/types/ticket.ts` with only approved SLA response fields (FR-033, FR-036).
- [ ] T037 [P] [US3] Add the dashboard response type with exactly `total_tickets`, `open_tickets`, `closed_tickets`, `overdue_tickets`, and `within_sla_tickets` to `ticket-frontend/src/types/ticket.ts`; preserve existing status/priority unions (FR-017 to FR-026).
- [ ] T038 [US3] Add the authenticated `GET /dashboard/sla-summary` Fetch call to `ticket-frontend/src/services/ticketApi.ts` while preserving bearer-token and error parsing behavior (FR-030, FR-036).
- [ ] T039 [US1] Display the timezone-aware `due_at` value in `ticket-frontend/src/components/TicketCard.tsx` (FR-027, FR-033).
- [ ] T040 [US1] Display due-date and backend overdue state in `ticket-frontend/src/components/TicketDetails.tsx` without locally reimplementing overdue calculation (FR-028, FR-015).
- [ ] T041 [US2] Add an understandable text-plus-style overdue indicator to `ticket-frontend/src/components/TicketCard.tsx` and `ticket-frontend/src/components/TicketDetails.tsx`; do not rely on color alone (FR-029).
- [ ] T042 [US1] Distinguish missing SLA data from within-SLA state in the existing ticket views using `ticket-frontend/src/components/TicketCard.tsx` and `TicketDetails.tsx` (FR-031).
- [ ] T043 [US1] Preserve loading, retry, empty, success, and API error states in `TicketList.tsx` and `TicketDetails.tsx` while adding SLA fields (FR-030).
- [ ] T044 [US1] Integrate SLA fields into `ticket-frontend/src/components/TicketList.tsx` without changing existing status/priority filters (FR-027, FR-032).
- [ ] T045 [US4] Preserve existing status updates and add no priority update UI unless it is already needed by the approved policy in `ticket-frontend/src/components/TicketDetails.tsx` (FR-032).
- [ ] T046 [P] [US2] Add accessible overdue, within-SLA, and missing-SLA styling in `ticket-frontend/src/App.css` (FR-029).

**Checkpoint**: Ticket list and detail views show backend-provided SLA information consistently.

## Phase 5: Frontend Dashboard

**Purpose**: Replace or supplement browser-only summary totals with the permission-aware backend SLA summary.

- [ ] T047 [US3] Integrate the dashboard summary call into `ticket-frontend/src/App.tsx`; do not calculate SLA counts or overdue status from the browser's ticket subset (FR-017 to FR-026).
- [ ] T048 [US3] Display `total_tickets` and `open_tickets` in the existing dashboard stats grid in `ticket-frontend/src/App.tsx` (FR-017).
- [ ] T049 [US3] Display `within_sla_tickets` and `overdue_tickets` from the backend summary in `ticket-frontend/src/App.tsx` (FR-018, FR-019).
- [ ] T050 [US3] Display `closed_tickets` from the backend summary; add no priority groups or extra summary fields (FR-020, FR-022).
- [ ] T051 [US3] Preserve employee/agent role rendering and ensure all dashboard values come from permission-scoped API data in `ticket-frontend/src/App.tsx` (AC-002, AC-004, AC-005).
- [ ] T052 [US3] Add loading, empty, and API error presentation to the existing dashboard summary in `ticket-frontend/src/App.tsx` (FR-030).

**Checkpoint**: Dashboard displays complete role-scoped SLA counts with existing loading/error behavior.

## Phase 6: Unit Tests

**Purpose**: Verify SLA calculation and state behavior with controlled time.

- [ ] T053 [P] [US4] Add unit tests for the approved `urgent` 1 business hour, `high` 4 business hours, `medium` 1 business day (8 working hours), and `low` 3 business days mapping (acceptance 1-4).
- [ ] T054 [P] [US4] Add unit tests for the approved Monday-Friday, 9:00 AM-5:00 PM `Asia/Kolkata` business-hours advance rule, including the inclusive 9:00 AM and exclusive 5:00 PM boundaries (FR-004, acceptance 8-10).
- [ ] T055 [P] [US4] Add unit tests proving weekends are excluded and weekday public holidays are not excluded (acceptance 6-7, 10).
- [ ] T056 [P] [US4] Add unit tests that creation before 9:00 AM, at or after 5:00 PM, or on a non-working day starts at 9:00 AM on the next working day; verify priority changes use the change time and accrue from the next working interval when changed outside hours (acceptance 5, 8-9).
- [ ] T057 [P] [US2] Add controlled-time unit tests for overdue before, exact-at, and after due-time behavior in `ticket-api/tests/test_tickets.py` (acceptance 11-14).
- [ ] T058 [P] [US2] Add unit tests that closed tickets are excluded from overdue/within-SLA states and retain their deadline (acceptance 16-17).
- [ ] T059 [P] [US4] Add unit tests that reopening retains the stored deadline and overdue status reflects current time (acceptance 18-20).
- [ ] T060 [P] [US4] Add unit tests that priority changes recalculate due date from the priority-change time (acceptance 5).
- [ ] T061 [P] [US1] Add unit tests for invalid, missing, null, and legacy/mismapped priority behavior in `ticket-api/tests/test_tickets.py` (FR-006, FR-007, acceptance 33-36).
- [ ] T062 [P] [US1] Add fixed `Asia/Kolkata` timezone and timezone-naive legacy timestamp interpretation tests in `ticket-api/tests/test_tickets.py` (FR-005, edge cases).

**Checkpoint**: SLA calculation behavior is deterministic and covered by controlled unit fixtures.

## Phase 7: API Tests

**Purpose**: Verify API responses, dashboard counts, and authorization.

- [ ] T063 [P] [US1] Extend `ticket-api/tests/test_tickets.py` with create/list/detail SLA response-field tests (FR-002, FR-015, FR-027, FR-028).
- [ ] T064 [P] [US1] Extend `ticket-api/tests/test_tickets.py` with update SLA-field and priority-change/reopen tests (acceptance 5, 19-20).
- [ ] T065 [P] [US3] Add tests for the exact five dashboard response fields and their total/open/closed/overdue/within-SLA definitions (FR-017 to FR-026).
- [ ] T066 [P] [US3] Add no-tickets and pagination-independent dashboard test cases to `ticket-api/tests/test_tickets.py` (acceptance 22-24).
- [ ] T067 [P] [US3] Add employee dashboard ownership and employee cross-ticket detail tests to `ticket-api/tests/test_auth.py` (AC-002, AC-003, AC-004).
- [ ] T068 [P] [US3] Add agent dashboard and cross-owner ticket access tests to `ticket-api/tests/test_auth.py` (AC-005, AC-006).
- [ ] T069 [P] [US1] Add unauthenticated SLA ticket/dashboard requests tests to `ticket-api/tests/test_auth.py` (AC-001).
- [ ] T070 [P] [US1] Add invalid/missing priority API tests to `ticket-api/tests/test_tickets.py` (FR-006, FR-007, acceptance 33-35).
- [ ] T071 [P] [US1] Verify API responses never expose password hashes or credentials in SLA ticket/dashboard tests in `ticket-api/tests/test_auth.py` and `ticket-api/tests/test_tickets.py` (FR-036).

**Checkpoint**: Backend API and dashboard behavior pass focused integration and authorization tests.

## Phase 8: Frontend Unit Tests

**Purpose**: Verify frontend SLA display and dashboard integration.

- [ ] T072 [P] [US1] Add Vitest/React Testing Library tests beside the relevant component or under an established source test location for due-date rendering in `ticket-frontend/src/components/TicketCard.tsx` and `TicketDetails.tsx` (FR-027, FR-028).
- [ ] T073 [P] [US2] Add frontend tests for overdue text indicators and exact/missing SLA states in `ticket-frontend/src/components/TicketCard.tsx` and `TicketDetails.tsx` (FR-029, FR-031).
- [ ] T074 [P] [US3] Add frontend dashboard tests for all five summary fields and verify overdue is rendered from backend data without local calculation (FR-017 to FR-022).
- [ ] T075 [P] [US1] Add frontend loading, empty, and API error tests for SLA ticket views and dashboard in `ticket-frontend/src/App.tsx`, `TicketList.tsx`, and `TicketDetails.tsx` (FR-030).
- [ ] T076 [P] [US1] Add service tests for the approved dashboard Fetch call and bearer authorization in `ticket-frontend/src/services/ticketApi.ts` (FR-037, AC-001).

**Checkpoint**: Frontend unit/component tests cover approved SLA display and error states.

## Phase 9: Playwright E2E Test

**Purpose**: Verify one complete employee/agent SLA workflow.

- [ ] T077 [US1] Add at least one Playwright workflow using controlled server/data time to create or open a ticket and verify its due date against the approved policy (acceptance 1-4).
- [ ] T078 [US2] In the Playwright workflow, verify within-SLA and overdue indicators using controlled past, exact, and future time fixtures (acceptance 11-15).
- [ ] T079 [US3] In the Playwright workflow, verify the five dashboard summary fields and their definitions (FR-017 to FR-022).
- [ ] T080 [US3] Complete the Playwright employee-to-agent flow and verify employee ownership scope and agent-wide visibility (AC-002 to AC-006).

**Checkpoint**: One end-to-end workflow proves the core SLA feature and role scope.

## Phase 10: Final Verification

**Purpose**: Run complete regression and prepare review evidence.

- [ ] T081 Run the complete backend test suite with `cd ticket-api && uv run pytest -v` (constitution Delivery and Compliance).
- [ ] T082 Run backend security checks with Bandit and pip-audit if dependencies/security-sensitive code changed (plan Final Verification).
- [ ] T083 Run `cd ticket-frontend && npm run test -- --run`, `npm run build`, and `npm run lint` (FR-030, constitution Delivery and Compliance).
- [ ] T084 Run the complete Playwright workflow and fix feature regressions (plan Implementation Sequence).
- [ ] T085 Review every numbered acceptance criterion in `specs/002-sla-tracking/spec.md` against implementation and tests; document any deviations or unresolved items.
- [ ] T086 Review every functional requirement in `specs/002-sla-tracking/spec.md` against implementation and test coverage.
- [ ] T087 Fix regressions introduced by SLA changes and rerun the narrowest relevant checks before full suites.
- [ ] T088 Prepare GitHub PR evidence: summary, test commands/results, screenshots or output, and migration status if applicable.
- [ ] T089 Prepare the three-minute demo covering employee ticket view, overdue indicator, dashboard, and agent access.

**Checkpoint**: Implementation and evidence are ready for peer review.

## Dependencies & Execution Order

### Phase Dependencies

- T001-T003 record the approval completed by Project Owner (Self-review) on
  2026-12-02. T015 records approval of the storage contract and explicit
  acceptance of the legacy timestamp compatibility impact. These approval
  gates are complete; implementation tasks remain unchecked.
- T014 remains a design confirmation before model changes. T016 and T018 depend
  on T014/T015; T018 also
  depends on T016. T020 depends on T018, and T021 verifies the resulting schema
  and backfill.
- Phase 3 depends on the calculation and migration work in Phases 1 and 2.
- Phase 6 unit/API tests depend on the corresponding backend implementation.
- Frontend integration tasks T036-T052 depend on the agreed ticket/dashboard
  API fields and `GET /dashboard/sla-summary` implementation.
- Playwright depends on frontend and backend integration.
- Final verification depends on all feature phases.

### Within Each Phase

- T001-T003 and T015 approval checks are complete before implementation tasks.
- Shared calculation before route integration.
- T014/T015 before T016-T020; T016 before T018; T018 before T020-T021.
- Backend API before frontend API integration.
- Unit/API tests before frontend test/E2E completion.
- All user stories require independent test evidence.

## Parallel Opportunities

- T004, T006, and T007 are calculation subtasks; their approval prerequisite
  T001-T003 is complete.
- T016 and T018 depend on T014 and T015; T020 validates T018's backfill.
- T023 and T027 can be reviewed independently after the calculation contract is settled.
- T036 and T037 can run in parallel after the response types are settled.
- T039 and T046 are independent frontend display/style tasks.
- Unit test tasks T053-T062 can run in parallel when they target separate calculation behaviors.
- API test tasks T063-T071 can run in parallel once fixture/setup conventions are settled.
- Frontend test tasks T072-T076 can run in parallel across components/services.

## Implementation Strategy

### MVP

Use the approved policy for shared backend calculation, ticket API fields, and
ticket detail/list display before dashboard and E2E expansion.

### Incremental Delivery

1. Use the approved proposal, including its accepted legacy timestamp
   interpretation, and establish controlled test fixtures.
2. Implement calculation and overdue classification.
3. Persist due dates and backfill existing tickets through Alembic.
4. Integrate ticket APIs and dashboard API.
5. Integrate ticket list/detail UI.
6. Integrate dashboard UI.
7. Add frontend/API/unit/E2E tests.
8. Run full verification and prepare evidence.

## Traceability Summary

- SLA due-date requirements FR-001 through FR-009 map to T001-T007, T013-T026,
  and migration/backfill tasks T014-T021.
- Overdue and closure requirements FR-010 through FR-016 map to T008-T013 and T057-T064.
- Dashboard requirements FR-017 through FR-026 map to T028-T32 and T047-T052.
- Frontend requirements FR-027 through FR-33 map to T036-T46.
- Backend/authorization requirements FR-034 through FR-040 and AC-001 through AC-007 map to T023-T35 and T063-T71.
- All 36 numbered acceptance scenarios and 7 access-control criteria have corresponding implementation or test tasks.
- Existing priority/status constraints are explicitly retained in T023, T033, T034, and T061.
- Database tasks specify persisted due dates, dynamic overdue classification,
  and migration backfill; they do not retain the former dynamic-storage option.

## Notes

- [P] tasks are independent only after their listed dependencies and policy decisions are complete.
- Implementation tasks remain unchecked until implementation and verification.
- Policy values and calculation/storage decisions were approved by Project
  Owner (Self-review) on 2026-12-02. The existing UTC model default and
  `Asia/Kolkata` interpretation for naive SQLite values were explicitly
  considered and accepted. All implementation tasks remain unchecked.
- No task creates a duplicate model, route, dashboard implementation, or authentication system.
