# Feature Specification: SLA Tracking

**Feature Branch**: `002-sla-tracking`

**Created**: 2026-12-01

**Status**: Draft - SLA Policy Approved; Implementation Pending

**Input**: User description: "Implement end-to-end SLA Tracking in the existing Ticket Management application, using the actual `low`, `medium`, `high`, and `urgent` priorities and `open`, `in_progress`, and `closed` statuses. Calculate due dates, identify overdue tickets, display SLA information and dashboard counts, and preserve employee and agent authorization."

## Scope

This specification records SLA behavior for the existing Ticket Management
application. The project owner approved the SLA policy by self-review on
2026-12-02. Implementation remains pending and must follow the approved values
below.

## Existing Application Context

- Ticket priorities are exactly `low`, `medium`, `high`, and `urgent`.
- Ticket statuses are exactly `open`, `in_progress`, and `closed`.
- Registered users receive the `employee` role.
- `agent` is the only elevated role.
- Employees may access only their own tickets.
- Agents may access all tickets.
- Ticket lookup and comment access must use the existing server-side
  authorization behavior.
- No dashboard summary API currently exists.
- The existing dashboard statistics are calculated from the accessible ticket
  list in the frontend.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Understand a Ticket's SLA Deadline (Priority: P1)

An authenticated employee or agent opens a ticket and can understand when its
SLA deadline occurs.

**Why this priority**: A visible due date is the foundation of SLA Tracking.
Without it, users cannot act before or report after a deadline.

**Independent Test**: Create an accessible ticket for each priority and verify
that the ticket presents the correct due date after the approved SLA policy is
applied.

**Acceptance Scenarios**:

1. **Given** an authenticated employee owns a ticket, **When** the employee
   opens the ticket details, **Then** the employee sees the ticket's SLA due
   date and any overdue indicator appropriate to the approved policy.
2. **Given** an authenticated agent can access a ticket owned by an employee,
   **When** the agent opens the ticket details, **Then** the agent sees the same
   SLA due date and overdue state presented to the ticket owner.
3. **Given** an accessible ticket has no valid displayed overdue state,
   **When** it is viewed, **Then** the page MUST show the due date without
   showing a false overdue indicator.

### User Story 2 - Identify Tickets That Exceed Their SLA (Priority: P1)

An employee or agent reviews a ticket list and can quickly identify overdue
work.

**Why this priority**: Overdue identification is required to prioritize support
actions.

**Independent Test**: Create tickets whose deadlines are in the past, equal to
the current time, and in the future, then verify that overdue indicators and
API overdue results are consistent.

**Acceptance Scenarios**:

1. **Given** an accessible open or in-progress ticket is past its due date,
   **When** it is displayed or included in a dashboard count, **Then** it is
   identified as overdue.
2. **Given** an accessible open or in-progress ticket is before or exactly at
   its due date, **When** it is displayed, **Then** it is not identified as
   overdue.
3. **Given** a ticket has been closed, **When** overdue status is evaluated,
   **Then** it is counted as closed and is neither overdue nor within SLA.

### User Story 3 - Review Permission-Scoped SLA Statistics (Priority: P1)

An employee or agent opens the dashboard and reviews counts that describe the
tickets they are permitted to see.

**Why this priority**: Dashboard statistics must reflect the existing
authorization model and must not expose another employee's data.

**Independent Test**: Create tickets for two employees and an agent, then verify
each caller receives counts only for tickets within their role scope.

**Acceptance Scenarios**:

1. **Given** an authenticated employee, **When** the dashboard loads, **Then**
   every SLA count includes only that employee's tickets.
2. **Given** an authenticated agent, **When** the dashboard loads, **Then**
   every SLA count includes all accessible tickets.
3. **Given** no accessible tickets exist, **When** the dashboard loads,
   **Then** every ticket and SLA count is zero and no empty-result error is
   shown.

### User Story 4 - Maintain Accurate SLA Data After Ticket Changes (Priority: P2)

An employee or agent creates or changes a ticket and receives consistently
calculated SLA information.

**Why this priority**: Priority, status, reopen, and closure changes can alter
the deadline or overdue state.

**Independent Test**: Change a ticket's priority and status and verify the
deadline and overdue state follow the approved policy.

**Acceptance Scenarios**:

1. **Given** an accessible ticket is created with a valid priority, **When**
   ticket creation succeeds, **Then** the resulting ticket has an SLA due date
   consistent with the approved priority policy.
2. **Given** an accessible ticket's priority is changed, **When** the change is
   saved, **Then** `due_at` is recalculated and persisted using the new priority
   and the priority-change time.
3. **Given** a closed ticket is reopened, **When** the status becomes `open` or
   `in_progress`, **Then** it retains its existing `due_at`.

## SLA Policy - Approved by Self-Review

**Approval status**: APPROVED  
**Reviewer**: Project Owner (Self-review)  
**Approval date**: 2026-12-02

The following values and behavior are the user's proposed project policy.
They have been approved by the project owner. Do not replace these approved
values without a subsequent approval.

The approval covers the priority durations, working calendar and start
boundaries, `due_at` storage and API serialization, legacy timestamp
interpretation, priority-change calculation, overdue comparison, and
closed/reopened behavior recorded below. The reviewer explicitly accepts
interpreting timezone-naive SQLite timestamps as `Asia/Kolkata` local time for
backfill, despite the existing model's UTC default. Dashboard and authorization
requirements remain unchanged.

| Priority | Approved duration | Status |
|----------|-------------------|--------|
| `urgent` | 1 business hour | Approved |
| `high` | 4 business hours | Approved |
| `medium` | 1 business day | Approved |
| `low` | 3 business days | Approved |

### Approved working calendar

- Working days: Monday through Friday.
- Working hours: 9:00 AM to 5:00 PM.
- Timezone: `Asia/Kolkata`.
- One business day is 8 working hours.
- Weekends are excluded from SLA time.
- Public holidays are not excluded in this version.
- A ticket created during working hours starts its SLA immediately.
- A ticket created outside working hours starts its SLA at 9:00 AM on the next
  working day. The working interval includes 9:00 AM and excludes 5:00 PM.
- Business-time accrual for a priority-change calculation starts from the
  priority-change time and advances only during the stated working hours; if
  the change occurs outside those hours, accrual resumes at the next working
  interval.

### Approved lifecycle and storage

- Persist each ticket's SLA due date as `due_at` in the existing database and
  expose it as `due_at` in ticket API responses.
- Serialize `due_at` as an ISO 8601 timestamp that includes timezone
  information.
- Interpret existing timezone-naive SQLite timestamps as local
  `Asia/Kolkata` time for the migration backfill.
- Calculate overdue status dynamically at evaluation time; do not persist an
  overdue boolean.
- A priority change recalculates and persists the due date from the priority
  change time, using the new priority's approved duration.
- A ticket is overdue only when the evaluation time is strictly later than its
  `due_at`; equality remains within SLA.
- A closed ticket is counted as closed, but is neither overdue nor within SLA.
- Reopening retains the stored due date; if that deadline has passed, an open
  or in-progress ticket is overdue under the approved strict-after comparison.
- Backfill existing tickets during the migration using each ticket's existing
  creation timestamp, interpreted using the approved legacy timestamp rule, and
  stored priority.

### Proposed dashboard contract

- Method and path: `GET /dashboard/sla-summary`.
- Response contains exactly these fields:
  `total_tickets`, `open_tickets`, `closed_tickets`, `overdue_tickets`, and
  `within_sla_tickets`.
- `total_tickets`: all tickets visible to the authenticated user.
- `open_tickets`: tickets whose status is not `closed` (`open` or
  `in_progress`).
- `closed_tickets`: tickets whose status is `closed`.
- `overdue_tickets`: open tickets whose SLA due date is earlier than the
  evaluation time.
- `within_sla_tickets`: open tickets whose SLA due date is equal to or later
  than the evaluation time.
- Employee counts are restricted to tickets owned by that employee. Agent
  counts include all tickets.
- Dashboard counts cover the complete permitted ticket set, not a paginated
  subset. No priority groups or additional fields are part of this proposal.

## Functional Requirements

### A. SLA Due-Date Calculation

- **FR-001**: The system MUST use the existing ticket `priority` values:
  `low`, `medium`, `high`, and `urgent`.
- **FR-002**: The system MUST calculate or retrieve a due date for every
  newly created ticket whose priority is valid.
- **FR-003**: Ticket creation and priority-change behavior MUST use the approved
  duration associated with the priority.
- **FR-004**: The calculation MUST honor the approved calendar/business-hour
  policy, including weekend, holiday, and timezone rules.
- **FR-004a**: The policy recorded above was approved by Project Owner
  (Self-review) on 2026-12-02. Implementation MUST follow the recorded values;
  no additional calendar defaults may be inferred.
- **FR-005**: Every due date MUST be timezone-aware and MUST be serialized in
  API responses as an ISO 8601 timestamp with timezone information.
- **FR-006**: The system MUST reject a supplied priority that is not one of
  `low`, `medium`, `high`, or `urgent`. It MUST NOT silently select a duration
  or mark the ticket overdue solely because the priority was invalid.
- **FR-007**: A missing priority follows existing create/update behavior:
  ticket creation has the existing `medium` default, while omitted fields in a
  ticket update are unchanged.
- **FR-008**: The approved contract selects a persisted due date named `due_at`
  in the database and ticket API response, recalculated on priority change and
  backfilled for existing tickets. It MUST be serialized as an ISO 8601
  timestamp with timezone information. These contract choices are approved.
- **FR-009**: The approved migration policy backfills due dates for existing
  tickets from their existing creation timestamps and stored priorities, including
  closed tickets. Existing timezone-naive SQLite timestamps are interpreted as
  `Asia/Kolkata` local time for backfill.

### B. Overdue Detection

- **FR-010**: A ticket becomes overdue only when the evaluation time is
  strictly later than its approved `due_at`, according to the approved timezone
  and clock policy.
- **FR-011**: If the due date is exactly equal to the current evaluation time,
  the ticket MUST not be overdue.
- **FR-012**: A ticket remains within SLA while the evaluation time is before
  or equal to the due date.
- **FR-013**: Under the approved policy, closed tickets are excluded from
  overdue and within-SLA counts and are counted in `closed_tickets`. Their
  stored due date is retained.
- **FR-014**: Under the approved policy, reopening retains the stored due date.
  If an open or in-progress ticket's retained due date is earlier than the
  evaluation time, it is overdue.
- **FR-015**: The backend is the source of truth for overdue classification.
  The frontend MUST display the API-provided state and MUST NOT independently
  calculate overdue status from local time.
- **FR-016**: The system MUST expose overdue state in a way that does not expose
  tickets outside the authenticated caller's scope.

### C. Dashboard SLA Counts

- **FR-017**: The protected `GET /dashboard/sla-summary` endpoint MUST return
  total accessible tickets and the other count fields defined below.
- **FR-018**: The dashboard MUST show tickets currently within SLA.
- **FR-019**: The dashboard MUST show currently overdue accessible tickets.
- **FR-020**: The proposed dashboard response MUST contain exactly these five
  fields and no priority groups: `total_tickets`, `open_tickets`,
  `closed_tickets`, `overdue_tickets`, and `within_sla_tickets`.
- **FR-021**: Under the proposal, `open_tickets` and `closed_tickets` partition
  total tickets. `overdue_tickets` and `within_sla_tickets` are subsets of
  `open_tickets` and are mutually exclusive when the due date is present.
- **FR-022**: Closed tickets are included in `total_tickets` and
  `closed_tickets`, and excluded from `overdue_tickets` and
  `within_sla_tickets`.
- **FR-023**: Employee dashboard counts MUST include only tickets owned by that
  employee.
- **FR-024**: Agent dashboard counts MUST include all tickets visible to agents.
- **FR-025**: A dashboard request for a caller with no accessible tickets MUST
  return successful zero counts.
- **FR-026**: Dashboard counts MUST describe the complete permitted result set,
  not only the current page.

### D. Frontend Requirements

- **FR-027**: Ticket list cards MUST display the ticket due date when SLA data
  is available.
- **FR-028**: Ticket detail views MUST display the due date and a clearly
  understandable overdue indicator.
- **FR-029**: Overdue and within-SLA visual indicators MUST use text plus visual
  styling, not color alone.
- **FR-030**: The frontend MUST preserve loading, empty, success, and API error
  states.
- **FR-031**: Missing SLA data MUST be distinguishable from a ticket that is
  within SLA.
- **FR-032**: Existing status and priority controls MUST remain usable and must
  not weaken backend validation.
- **FR-033**: Due dates MUST be presented in a timezone-aware, understandable
  format, and the displayed timezone interpretation MUST be stated.

### E. Backend Requirements

- **FR-034**: The feature MUST extend the existing ticket and user model and
  API structure. It MUST NOT create a parallel ticket model or API system.
- **FR-035**: Database changes, if needed, MUST use the existing SQLAlchemy and
  migration process.
- **FR-036**: API responses MUST continue to expose explicit safe fields and
  MUST NOT expose password hashes or authentication credentials.
- **FR-037**: Protected ticket and dashboard operations MUST require valid
  authentication.
- **FR-038**: Ticket and dashboard operations MUST enforce existing employee
  ownership and agent-wide visibility.
- **FR-039**: Invalid or missing priority values MUST follow existing request
  validation rules and MUST not produce an implicit or incorrect SLA duration.
- **FR-040**: The existing create, list, detail, update, and delete ticket routes
  MUST preserve their role and ownership behavior while SLA fields are added.

## SLA State Definitions

The following SLA state definitions were approved by Project Owner
(Self-review) on 2026-12-02:

- **Within SLA**: An open or in-progress ticket has an evaluation time earlier
  than or equal to its persisted due date.
- **Overdue**: An open or in-progress ticket has an evaluation time later than
  its persisted due date.
- **Closed**: The ticket status is `closed`; it is excluded from overdue and
  within-SLA counts and included in the closed count.
- **Missing SLA**: The ticket lacks a valid due date or priority cannot be
  mapped by the approved policy.
- **Invalid Priority**: The ticket has a priority outside `low`, `medium`,
  `high`, or `urgent`, and the record is rejected or treated as missing SLA
  according to existing validation rules.

## Access Control and Authorization

- **AC-001**: A missing or invalid authentication credential MUST fail before
  due-date or dashboard data is returned.
- **AC-002**: An employee MUST receive only tickets and dashboard counts owned
  by that employee.
- **AC-003**: An employee attempting to access another employee's ticket detail
  MUST receive the existing access-denied or not-found behavior and MUST receive
  no SLA or due-date data for that ticket.
- **AC-004**: An employee's dashboard MUST not include any count contributed by
  another employee's ticket.
- **AC-005**: An agent MUST receive all tickets for list and dashboard views,
  subject only to existing filters.
- **AC-006**: An agent MUST be able to access an employee-owned ticket through
  ticket detail and comment operations under the existing permission model.
- **AC-007**: Authentication and role checks MUST use the database-backed
  authenticated user and existing roles, not client-supplied role or ownership
  fields.

## Acceptance Criteria

The scenarios below test the approved SLA policy and retain the dashboard and
authorization requirements. Implementation and verification remain pending.

### 1. Due-Date Calculation for Every Existing Priority

1. **[APPROVED]** **Given** an accessible ticket is created with `urgent`,
   **When** creation succeeds, **Then** its due date uses 1 business hour.
2. **[APPROVED]** **Given** an accessible ticket is created with `high`,
   **When** creation succeeds, **Then** its due date uses 4 business hours.
3. **[APPROVED]** **Given** an accessible ticket is created with `medium`,
   **When** creation succeeds, **Then** its due date uses 1 business day.
4. **[APPROVED]** **Given** an accessible ticket is created with `low`,
   **When** creation succeeds, **Then** its due date uses 3 business days.
5. **[APPROVED]** **Given** a ticket's priority is changed, **When** the update
   is saved, **Then** its `due_at` is recalculated and persisted from the
   priority-change time using the new priority's approved duration.

For these due-date scenarios, the resulting deadline is persisted as `due_at`
and exposed in ticket API responses as an ISO 8601 timestamp with timezone
information. Migration backfill uses each existing ticket's creation timestamp
and stored priority; timezone-naive SQLite timestamps are interpreted as local
`Asia/Kolkata` time for this backfill.

### 2. Weekend Exclusion

6. **[APPROVED]** **Given** weekends are excluded and the calculated SLA
   clock reaches a weekend, **When** the deadline is determined, **Then**
   weekend time is not counted and accrual resumes at 9:00 AM on the next
   working day.
7. **[APPROVED]** **Given** a ticket is created during a weekend,
   **When** a due date is calculated, **Then** the SLA starts at 9:00 AM on the
   following Monday.

### 3. Working-Hour Boundaries

8. **[APPROVED]** **Given** a ticket is created during working hours, including
   at 9:00 AM but before 5:00 PM, **When** the due date is calculated, **Then**
   the SLA starts immediately and only the remaining working time that day is
   counted.
9. **[APPROVED]** **Given** a ticket is created before 9:00 AM, at or after
   5:00 PM, or on a non-working day, **When** the due date is calculated,
   **Then** the SLA starts at 9:00 AM on the next working day.
10. **[APPROVED]** **Given** a public holiday falls on a Monday-Friday,
    **When** the due date is calculated, **Then** that weekday's 9:00 AM-5:00
    PM time is counted because public holidays are not excluded in this version.

### 4. Overdue Detection

11. **Given** an active ticket's due date is earlier than the controlled current
    time, **When** overdue status is evaluated, **Then** it is overdue.
12. **Given** an active ticket's due date is later than the controlled current
    time, **When** overdue status is evaluated, **Then** it is within SLA.
13. **Given** an active ticket's due date equals the controlled current time,
    **When** overdue status is evaluated, **Then** it is within SLA, not overdue.
14. **Given** an active ticket becomes overdue by a few minutes, **When** status
    is evaluated, **Then** it is overdue as soon as the evaluation time is later
    than the due date.
15. **Given** API and frontend evaluate the same ticket and current instant,
    **When** both render their state, **Then** overdue classification is equal.

### 5. Closed Ticket Behavior

16. **[APPROVED]** **Given** a ticket is closed before its due date,
    **When** counts are evaluated, **Then** it is included in total and closed
    counts and excluded from overdue and within-SLA counts.
17. **[APPROVED]** **Given** a ticket is closed after its due date,
    **When** counts are evaluated, **Then** it is still excluded from overdue
    and within-SLA counts and included in the closed count.
18. **[APPROVED]** **Given** a ticket remains closed after its due date,
    **When** overdue status is evaluated, **Then** it is not counted as overdue
    and its stored due date remains unchanged.

### 6. Reopened Ticket Behavior

19. **[APPROVED]** **Given** a closed ticket is reopened, **When** its status
    becomes `open` or `in_progress`, **Then** it retains the persisted due date.
20. **[APPROVED]** **Given** a reopened ticket's retained due date has passed,
    **When** list, detail, and dashboard views evaluate it, **Then** all use the
    backend overdue state consistently.

### 7. Dashboard Counts

21. **Given** an accessible set of tickets, **When** dashboard counts are loaded,
    **Then** the response contains exactly `total_tickets`, `open_tickets`,
    `closed_tickets`, `overdue_tickets`, and `within_sla_tickets` using the
    proposed definitions.
22. **Given** no accessible tickets exist, **When** dashboard counts are loaded,
    **Then** all displayed counts are zero.
23. **Given** the accessible result set spans more than one page, **When**
    dashboard counts are calculated, **Then** the counts include the complete
    permitted result set rather than only the current page.
24. **Given** an accessible ticket has a due date, **When** the overdue and
    within-SLA counts are calculated, **Then** it contributes to at most one of
    those two counts; `total_tickets` is not a mutually exclusive state.
25. **[APPROVED]** **Given** a ticket is closed, **When** dashboard counts are
    calculated, **Then** it contributes to `total_tickets` and
    `closed_tickets`, but not to `overdue_tickets` or `within_sla_tickets`.

### 8. Employee Access Restrictions

26. **Given** an employee owns a ticket, **When** the employee requests its
    due date or detail, **Then** the ticket and SLA information are returned.
27. **Given** an employee requests another employee's ticket, **When** the
    request is authenticated, **Then** the response denies access without
    disclosing the target ticket's SLA data.
28. **Given** an employee views the dashboard, **When** counts are calculated,
    **Then** no ticket owned by a different employee contributes to the counts.
29. **Given** an employee attempts to manipulate a client-supplied owner or
    role value, **When** the operation is submitted, **Then** ownership and role
    remain derived from the server-side authenticated user.

### 9. Agent Access

30. **Given** an agent requests ticket details, **When** a ticket is owned by
    either an employee or the agent, **Then** the SLA information is returned
    under the existing agent-wide access rule.
31. **Given** an agent views dashboard counts, **When** dashboard data is
    calculated, **Then** all accessible tickets contribute regardless of owner.
32. **Given** an agent accesses comments or ticket operations, **When**
    authorization is checked, **Then** the existing agent-wide rule is preserved.

### 10. Invalid or Missing Priority

33. **Given** a create or update request contains a priority outside `low`,
    `medium`, `high`, or `urgent`, **When** validation occurs, **Then** the
    request is rejected and no due date is inferred.
34. **Given** a ticket create request omits priority, **When** creation succeeds,
    **Then** the existing default of `medium` is used and the approved medium
    SLA policy is applied.
35. **Given** a ticket update omits priority, **When** the update is saved,
    **Then** the existing priority and its due-date behavior remain unchanged.
36. **Given** a stored record has a priority no longer mappable to the approved
    SLA policy, **When** it is viewed or counted, **Then** it is identified as
    missing or invalid SLA data and is not assigned an arbitrary duration.

## Edge Cases

- Ticket created near the end of working hours.
- Ticket created during a weekend.
- Ticket due date exactly equal to the current evaluation time.
- Ticket overdue by a few minutes.
- Ticket closed before its due date.
- Ticket closed after its due date.
- Ticket reopened after closure.
- Priority omitted during create and update.
- Priority contains an unsupported or invalid value.
- Browser and server timezone interpretations differ.
- Existing timezone-naive SQLite timestamps use the approved
  `Asia/Kolkata` local-time interpretation.
- API `due_at` serialization must include timezone information in ISO 8601
  format.
- An active ticket has no valid due date.
- A ticket is closed and reopened on the same calendar day.
- A weekday public holiday, which is not excluded from SLA working time.
- Dashboard has no accessible tickets.
- Employee attempts to access another employee's ticket.
- Agent requests a ticket owned by an employee.
- A dashboard request is made while accessible tickets span multiple pages.

## Validation Rules and Error Scenarios

- Priority is optional on create and defaults to `medium`, matching existing
  application behavior.
- Priority is optional on update and may not be set to null through existing
  update behavior.
- Unsupported priority values MUST be rejected rather than silently ignored.
- Missing authentication is handled by the existing HTTP 401 behavior.
- Authenticated employees lacking permission receive the existing HTTP 403 or
  not-found behavior for inaccessible ticket IDs.
- Invalid due-date or timezone input MUST not result in an overdue classification
  of an unknown value.
- API array and dashboard responses MUST remain safe and role-scoped.
- SLA calculations must not leak sensitive data or return a target ticket merely
  to report a count or validation error.

## Key Entities

- **Ticket**: A support request with an existing ID, title, description, status,
  priority, owner, and creation time. The proposal adds a persisted `due_at`
  field; overdue remains dynamically calculated and is not stored.
- **User**: An authenticated employee or agent whose identity and database role
  determine ticket and dashboard visibility.
- **SLA Policy**: The approved mapping between existing priority values and
  duration or working-time rules, approved by Project Owner (Self-review) on
  2026-12-02.
- **SLA State**: The ticket's within-SLA, overdue, closed, missing-SLA, or
  invalid-priority state as defined by the approved policy.

## Non-Functional Requirements

- **NFR-001**: SLA calculations MUST be deterministic for a fixed ticket creation
  time, policy, timezone, and controlled current time.
- **NFR-002**: API and frontend due-date and overdue behavior MUST agree for the
  same controlled instant.
- **NFR-003**: Dashboard calculations MUST complete within the existing
  application's normal request latency and must not require a full per-ticket
  browser calculation for permission data.
- **NFR-004**: Every timezone conversion and duration calculation MUST preserve
  timezone-aware values.
- **NFR-005**: SLA policy values SHOULD be centralized or easily discoverable
  instead of duplicated across ticket creation, dashboard, and frontend code.
- **NFR-006**: Closed, reopened, and priority-change behavior MUST be documented
  and tested according to the approved policy.
- **NFR-007**: Dashboard counts MUST not be duplicated inconsistently across
  frontend and API implementations.
- **NFR-008**: Unauthorized users MUST receive no ticket detail or dashboard
  SLA count outside their permitted scope.
- **NFR-009**: Controlled date/time fixtures MUST support unit, API, and E2E
  tests without waiting for real time to pass.
- **NFR-010**: Overdue and due-date logic MUST remain readable and maintainable
  in the existing application structure.

## Testing Requirements

### Unit Tests

- Unit test due-date calculation for `low`, `medium`, `high`, and `urgent`.
- Unit test the approved business-hours behavior, Monday-Friday working days,
  weekend exclusion, and non-excluded weekday public holidays.
- Unit test working-hour boundaries, timezone handling, and exact due-time
  equality; verify creation starts at the next working day boundary when
  outside working hours and priority-change accrual resumes in the next working
  interval when needed.
- Unit test overdue by past, future, and exact due-time.
- Unit test closed, reopened, and priority-change behavior according to policy.
- Unit test missing, null, and invalid priority behavior.

### API Tests

- Verify ticket create and update responses contain the approved SLA fields.
- Verify list and detail responses expose consistent due dates and overdue state.
- Verify `GET /dashboard/sla-summary` returns exactly the five proposed fields
  and correct total, open, closed, overdue, and within-SLA counts.
- Verify employee restriction for own ticket detail and dashboard counts.
- Verify agent access across owners.
- Verify employee access denied for another employee's ticket.
- Verify invalid priority is rejected; missing create priority uses `medium`.
- Verify missing or invalid authentication receives existing HTTP 401 behavior.

### Frontend Tests

- Verify due dates render for each existing priority.
- Verify overdue text and styling are understandable and not color-only.
- Verify loading, empty, and API error states.
- Verify dashboard totals update consistently after create, update, closure, and
  reopen workflows.
- Mock API responses and controlled date/time values for deterministic tests.

### Playwright End-to-End Test

At least one Playwright workflow MUST cover:

1. Sign in as an employee.
2. Create a ticket with a controlled priority.
3. View the ticket and verify the due date.
4. Verify the overdue or within-SLA indicator under controlled date/time data.
5. Verify dashboard SLA counts reflect the ticket.
6. Sign out and sign in as an agent.
7. Verify agent-wide SLA visibility and dashboard count behavior.

### Test Determinism

- Use controlled dates and times rather than waiting for real deadlines.
- Use fixed timezone fixtures.
- Test exact boundary behavior with no real-time delays.
- Verify that a weekday public holiday is counted as a normal working day; no
  holiday calendar is used in this proposal.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In 100% of accepted test scenarios, the due date for `low`,
  `medium`, `high`, and `urgent` matches the peer-approved policy.
- **SC-002**: In 100% of authorization tests, employees see only their own
  tickets and counts while agents see all permitted tickets.
- **SC-003**: In all controlled boundary tests, API and frontend overdue states
  are equal.
- **SC-004**: For a role-scoped test set, `total_tickets` equals
  `open_tickets + closed_tickets`; with a due date for each open ticket,
  `open_tickets` equals `overdue_tickets + within_sla_tickets`, with no ticket
  in both SLA-state counts.
- **SC-005**: Invalid and missing priority behavior is handled consistently in
  100% of API and unit tests.
- **SC-006**: At least one complete Playwright workflow demonstrates create,
  display, overdue classification, dashboard count, employee scope, and agent
  visibility.

## Assumptions

- Existing statuses remain `open`, `in_progress`, and `closed`.
- Existing priorities remain `low`, `medium`, `high`, and `urgent`.
- Existing employee and agent roles remain unchanged.
- Existing ticket ownership and authorization rules remain unchanged.
- Existing ticket create behavior defaults priority to `medium`.
- Dashboard counts are permission-scoped and do not expose inaccessible tickets.
- Dates are represented in a timezone-aware form and the approved timezone policy
  determines business-hours calculations.
- The recorded SLA durations, calendar, lifecycle behavior, timestamp
  interpretation, and `due_at` storage/API contract were approved by Project
  Owner (Self-review) on 2026-12-02. Implementation remains pending.

## Out of Scope

- Assigning or changing employee and agent roles.
- Replacing JWT authentication.
- Creating a replacement ticket model or second dashboard implementation.
- Changing the recorded proposal without explicit user input.
- Real-time push notifications or email alerts.
- SLA pause, billing, escalation, compensation, or penalty workflows.
- Public holiday maintenance administration unless a later specification is
  approved.

## Project Integration

The implementation should reuse these existing locations:

- Ticket storage and fields: `ticket-api/models.py`, `Ticket`
- Pydantic create/read/update validation: `ticket-api/schemas.py`,
  `TicketCreate`, `TicketUpdate`, and `TicketRead`
- Ticket routes and access checks: `ticket-api/main.py`, `_get_accessible_ticket`,
  `create_ticket`, `get_tickets`, `get_ticket`, `update_ticket`, and
  `delete_ticket`
- Authentication and role checks: `ticket-api/auth.py`, `get_current_user`,
  and `require_role`
- Database migrations: `ticket-api/alembic/versions`
- API testing: `ticket-api/tests/test_tickets.py`,
  `ticket-api/tests/test_auth.py`, and `ticket-api/tests/conftest.py`
- Frontend ticket and shared types:
  `ticket-frontend/src/types/ticket.ts`
- API calls: `ticket-frontend/src/services/ticketApi.ts`
- Dashboard: `ticket-frontend/src/App.tsx`
- Ticket list and due-date indicators:
  `ticket-frontend/src/components/TicketList.tsx`,
  `ticket-frontend/src/components/TicketCard.tsx`
- Ticket details:
  `ticket-frontend/src/components/TicketDetails.tsx`
- Status and priority presentation:
  `ticket-frontend/src/components/StatusBadge.tsx`,
  `ticket-frontend/src/components/TicketFilters.tsx`
- Frontend styling: `ticket-frontend/src/App.css`

No implementation file, migration, API, or component has been changed by this
specification.
