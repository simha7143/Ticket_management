# Day 16 FS08 - Exploratory Test Charters

## Purpose

This document defines five exploratory test charters for the existing Ticket
Management application. It describes application features, manual execution
steps, expected behavior, evidence to capture, and defect-reporting guidance.

No exploratory test has been claimed as passed unless it is executed and the
observed result is recorded.

## Existing Application Features Inspected

- React and TypeScript frontend with authentication, ticket list, create-ticket,
  ticket-details, comments, SLA dashboard, and filtering views.
- FastAPI authentication using name or email and password at `POST /token`.
- JWT bearer authentication for protected routes.
- Employee and agent roles.
- Ticket creation at `POST /tickets`.
- Ticket retrieval at `GET /tickets` and `GET /tickets/{ticket_id}`.
- Ticket updates at `PATCH /tickets/{ticket_id}`.
- Ticket deletion at `DELETE /tickets/{ticket_id}`.
- Comment creation and retrieval under `/tickets/{ticket_id}/comments`.
- Ticket status values: `open`, `in_progress`, and `closed`.
- Ticket priority values: `low`, `medium`, `high`, and `urgent`.
- Status and priority filters in the frontend.
- No text-search control or search API parameter exists in the inspected
  frontend or backend contract.
- Playwright configuration starts the frontend on `http://127.0.0.1:5174`,
  uses Chromium, and accepts `E2E_USERNAME`, `E2E_PASSWORD`, `E2E_API_URL`,
  and `E2E_BASE_URL`.

---

## Charter EC-01: User Login and Authentication

- **Charter ID:** EC-01
- **Title:** User Login and Authentication
- **Testing objective:** Explore valid login, invalid credentials, empty
  fields, logout, and protected-page/API access.
- **Preconditions:**
  - The frontend and FastAPI backend are running.
  - A valid employee or agent test account exists.
  - Invalid credentials are known not to belong to any account.
- **Test scenarios:**
  1. Sign in with the valid account name or email and password.
  2. Sign in with a valid name/email and an incorrect password.
  3. Sign in with an unknown name/email.
  4. Submit the login form with empty required fields.
  5. Sign out after a successful login.
  6. Refresh or directly access the application after logout.
- **Expected results:**
  - Valid credentials show the authenticated ticket interface.
  - Invalid credentials are rejected with a visible error and no authenticated
    session.
  - Empty fields are not submitted; the required-field behavior is clear.
  - Sign out removes the authenticated state and returns the login view.
  - Protected UI actions and API routes reject unauthenticated access.
- **Actual results:** Pending. Exploratory execution has not been recorded.
- **Pass/Fail status:** Pending.
- **Defects identified:** None claimed until execution.

### Manual execution

1. Open `http://127.0.0.1:5174` or the configured `E2E_BASE_URL`.
2. In **Name or email**, enter a valid account name or email.
3. Enter the password and select **Sign in**.
4. Repeat using an incorrect password and an unknown account.
5. Repeat with both fields empty and with one required field empty.
6. Select **Sign out**.
7. Refresh the page and attempt a ticket action after logout.

### Evidence to capture

- Valid login: authenticated header showing the signed-in name and role.
- Invalid login: error message visible in the authentication form.
- Empty fields: required-field or browser validation behavior.
- Logout: login form restored and sign-out control absent.
- Protected access: network/API response or UI state showing unauthorized or
  unauthenticated access.

### Report as a defect if

- Valid credentials fail or a credential is disclosed in an error or response.
- Invalid or empty credentials create an authenticated session.
- Logout leaves a usable authenticated session or allows protected data to remain
  accessible.
- Missing or invalid authentication results in an unexpected 200 response or
  unauthorized access.

---

## Charter EC-02: Ticket Creation and Validation

- **Charter ID:** EC-02
- **Title:** Ticket Creation and Validation
- **Testing objective:** Explore valid ticket creation, empty or missing fields,
  title limits, supported enums, and repeated submission behavior.
- **Preconditions:**
  - A valid employee account is authenticated.
  - The employee can open the Create Ticket view.
- **Test scenarios:**
  1. Submit the form with no title.
  2. Submit a title shorter than three characters.
  3. Submit a title longer than 200 characters.
  4. Create a ticket with a valid title, description, status, and priority.
  5. Create a ticket with no description.
  6. Double-submit or repeatedly activate the Create Ticket button.
- **Expected results:**
  - Empty and short titles produce visible validation feedback.
  - Titles over 200 characters are rejected.
  - Valid tickets are created and assigned to the authenticated employee.
  - A missing description is handled without a required-description error.
  - Repeated submission does not create unexpected duplicate tickets.
- **Actual results:** Pending. Exploratory execution has not been recorded.
- **Pass/Fail status:** Pending.
- **Defects identified:** None claimed until execution.

### Manual execution

1. Sign in and select **Create Ticket**.
2. Submit the empty form.
3. Enter one- or two-character titles and submit.
4. Enter more than 200 characters and submit.
5. Enter a valid title such as `QA creation validation test`.
6. Optionally leave description empty.
7. Choose supported status and priority values, then submit once.
8. If attempting repeat submission, activate the control once, wait for the
   request to finish, and note whether a second ticket appears.

### Evidence to capture

- Field validation message and invalid form state.
- Successful ticket card showing title, status, and priority.
- Network evidence for `POST /tickets` if available.
- Repeat-submission result from the ticket list.

### Report as a defect if

- Empty or invalid titles are accepted.
- A valid title outside the supported limits is accepted.
- A created ticket is assigned to the wrong user or no user.
- Repeated submission creates unintended duplicate records without an explicit
  duplicate-warning or idempotency behavior.
- Supported status or priority values are lost or changed incorrectly.

---

## Charter EC-03: Ticket Status and Priority Updates

- **Charter ID:** EC-03
- **Title:** Ticket Status and Priority Updates
- **Testing objective:** Verify status and priority changes, invalid values,
  persisted display, and unauthorized employee updates.
- **Preconditions:**
  - An employee account owns at least one test ticket.
  - A ticket owned by another employee is known for authorization testing.
  - An agent account exists if employee-versus-agent access is tested.
- **Test scenarios:**
  1. Change an owned ticket status from `open` to `in_progress`.
  2. Change the status from `in_progress` to `closed`.
  3. Change priority through the API or UI-supported update.
  4. Submit an unsupported status or priority value through the API.
  5. Attempt to update another employee's ticket.
  6. If an agent account is available, update an accessible ticket.
- **Expected results:**
  - Supported status changes persist and appear in details and list views.
  - Supported priority changes persist and update SLA due date when priority
    changes.
  - Unsupported enum values receive HTTP 422 validation.
  - An employee receives HTTP 403 or no access to another employee's ticket.
  - An agent can access tickets outside their ownership.
- **Actual results:** Pending. Exploratory execution has not been recorded.
- **Pass/Fail status:** Pending.
- **Defects identified:** None claimed until execution.

### Manual execution

1. Open an owned ticket from the ticket list.
2. In **Update Ticket Status**, choose `In Progress`, then **Save Status**.
3. Choose `Closed` and save again.
4. Change priority using an authenticated API client or available UI control.
5. For negative API testing, send unsupported status or priority values to
   `PATCH /tickets/{ticket_id}`.
6. Using the employee account, call or navigate to another employee's ticket
   ID.
7. If the agent account is available, repeat permitted update access.

### Evidence to capture

- Details view status badge before and after each update.
- Successful update success message.
- API status code and validation response for invalid enum values.
- HTTP 403 or UI denial for cross-owner employee access.
- Agent access result if the account is available.

### Report as a defect if

- A supported update is not persisted or displayed consistently.
- Invalid status or priority values are accepted.
- An employee updates or views another employee's ticket in violation of
  authorization.
- Agent access unexpectedly is restricted to owned tickets.
- A null status or priority is accepted by the update route.

---

## Charter EC-04: Ticket Comments

- **Charter ID:** EC-04
- **Title:** Ticket Comments
- **Testing objective:** Verify existing comment display, empty-comment
  validation, valid posting, invalid input, and comment authorization.
- **Preconditions:**
  - An accessible owned ticket is available.
  - The account can view the ticket details.
  - At least one existing comment is available where possible.
- **Test scenarios:**
  1. Open a ticket with existing comments and verify they are displayed.
  2. Submit an empty comment.
  3. Submit a valid comment.
  4. Submit whitespace-only comment content.
  5. Attempt comment access on another employee's ticket.
- **Expected results:**
  - Existing comments show author, content, and timestamp.
  - Empty and whitespace-only comments receive visible validation.
  - Valid comments are added and the comment count/content refreshes.
  - An employee cannot comment on or view comments for another employee's
    inaccessible ticket.
- **Actual results:** Pending. Exploratory execution has not been recorded.
- **Pass/Fail status:** Pending.
- **Defects identified:** None claimed until execution.

### Manual execution

1. Open an accessible ticket.
2. Review the **Comments** count and existing comment list.
3. Submit the comment form with no text.
4. Submit whitespace-only text.
5. Enter a clear test comment and select **Post Comment**.
6. Confirm the comment remains after the details view reloads.
7. If another employee's ticket is known, try opening it and posting a comment.

### Evidence to capture

- Existing comments list and comment count.
- Empty-comment validation message.
- Newly posted comment and updated count.
- Reloaded details view showing the comment.
- Cross-owner denial response or UI state.

### Report as a defect if

- Existing comments are not loaded or their author/timestamp is incorrect.
- Empty or whitespace-only comments are created.
- A valid comment is not added or does not remain after reload.
- An employee comments on or reads another employee's inaccessible ticket.
- Comment posting exposes credentials or sensitive server details.

---

## Charter EC-05: Ticket Filtering and Authorization

- **Charter ID:** EC-05
- **Title:** Ticket Filtering and Authorization
- **Testing objective:** Verify status and priority filters, combined filters,
  unavailable text search, employee ownership boundaries, and agent access.
- **Preconditions:**
  - Employee and agent test accounts exist.
  - Test data includes tickets for multiple statuses and priorities.
  - Tickets owned by at least two employee identities are available.
- **Test scenarios:**
  1. Select each status filter: All, Open, In Progress, Closed.
  2. Select each priority filter: All, Low, Medium, High, Urgent.
  3. Combine a status and priority filter.
  4. Reset filters and verify all accessible tickets return.
  5. Confirm no text-search control or search endpoint exists.
  6. Attempt to access another employee's ticket by ID.
  7. Compare employee and agent ticket-list/detail access.
- **Expected results:**
  - Each filter returns only matching accessible tickets.
  - Combined status and priority filters use both conditions.
  - Reset returns all tickets accessible to the current role.
  - Text search is reported as unsupported; it is not claimed as a defect.
  - Employee ticket lists and details are owner-scoped.
  - Agents see all tickets and can access agent-permitted ticket details.
- **Actual results:** Pending. Exploratory execution has not been recorded.
- **Pass/Fail status:** Pending.
- **Defects identified:** None claimed until execution.

### Manual execution

1. Sign in as an employee.
2. Use **Status** and choose each supported value.
3. Use **Priority** and choose each supported value.
4. Select a status and priority together.
5. Select **All Tickets** or the reset control.
6. Inspect whether a search field exists and do not test a nonexistent feature.
7. Sign in as a second employee or use a ticket ID owned by another employee,
   then attempt direct detail/comment access.
8. If available, sign in as an agent and compare visible ticket scope.

### Evidence to capture

- Screenshot of each filter state with matching cards.
- Screenshot of combined status and priority filters.
- Employee ticket list showing only owned tickets.
- Cross-owner denial response or error state.
- Agent ticket list or detail result.
- UI/API inspection evidence showing search is absent if reported as a
  limitation.

### Report as a defect if

- Filtering returns tickets with an incompatible status or priority.
- Reset leaves a filter applied.
- Employee sees another employee's ticket in list or details.
- Cross-owner employee access returns success instead of 403/no access.
- Agent access is unexpectedly employee-restricted.
- The UI adds invented search behavior that does not correspond to the API
  contract.

---

## Defect Recording Template

For each genuine defect found during manual execution:

- **Defect ID:**
- **Title:**
- **Module:**
- **Severity:** Critical / High / Medium / Low
- **Environment:**
- **Preconditions:**
- **Steps to reproduce:**
- **Expected result:**
- **Actual result:**
- **Evidence:** Screenshot path or network trace
- **Reproducibility:**
- **Status:** Open / Fixed / Retested

## Current Testing Limitations

- Browser test credentials were unavailable during prior QA activity, so
  browser execution status remains pending.
- Search is not supported and should not be reported as missing functionality
  unless a documented requirement explicitly asked for it.
- Priority updates require an available UI control or authenticated API client;
  the details page currently exposes status updates and priority is updateable
  through the existing ticket PATCH API.
- Creating agent test data may require local setup because public registration
  assigns the employee role.
