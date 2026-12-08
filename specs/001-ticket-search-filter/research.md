# Research: Ticket Search and Filtering

## Decision: Extend the existing ticket-list request

- **Decision**: Add title keyword search to the existing authenticated ticket
  listing behavior rather than introducing a separate listing workflow.
- **Rationale**: The current API already supports status, priority, and
  pagination in its ticket list; the frontend already loads results through the
  same list service.
- **Alternatives considered**: A separate search endpoint was rejected because
  it would duplicate ticket-list behavior and complicate keeping filters and
  authorization consistent.

## Decision: Use a trimmed, case-insensitive title substring

- **Decision**: Treat the keyword as a literal substring of the ticket title,
  ignoring capitalization. Trim leading and trailing whitespace; treat a
  whitespace-only value as omitted; reject trimmed values longer than 100
  characters.
- **Rationale**: This follows the feature specification's matching and input
  validation rules and allows ordinary partial-title lookup.
- **Alternatives considered**: Exact title matching and searching descriptions
  or comments were excluded by the specification.

## Decision: Keep status and keyword filters conjunctive

- **Decision**: When both a keyword and status are present, results must satisfy
  both filters. Preserve the existing status values, priority filtering, and
  pagination.
- **Rationale**: The specification requires combined filters to return only
  tickets matching both while keeping current list behavior.
- **Alternatives considered**: Treating the filters as alternatives would return
  unrelated results and contradict the acceptance scenarios.

## Decision: Apply authorization scope before filtering and pagination

- **Decision**: Keep the existing authenticated-user restriction for employees
  and agent-wide visibility, and ensure the scope constrains every search result
  before pagination.
- **Rationale**: Search must not become a way to discover tickets owned by other
  employees. The existing ticket-list route already scopes the query by role.
- **Alternatives considered**: Filtering returned records after retrieval was
  rejected because it could leak information and produce incorrect pages.

## Decision: Do not change the database schema

- **Decision**: Use the existing ticket title and status fields; do not add a
  table, persisted search field, or migration for this feature.
- **Rationale**: Search and filtering need no new stored data, and the existing
  SQLAlchemy query can apply both filters.
- **Alternatives considered**: Adding a search index or denormalized search
  field is unnecessary for the specified scope and test volume.

## Decision: Add focused frontend unit tests with Vitest

- **Decision**: Use Vitest with jsdom and React Testing Library for UI and API
  service tests; use the existing pytest and FastAPI TestClient setup for backend
  and authorization tests.
- **Rationale**: The backend already has an integration test harness, while the
  frontend package currently defines no test runner. These test tools support
  isolated tests of the new filter UI and request parameters.
- **Alternatives considered**: Manual-only UI checks were rejected because the
  change introduces user-facing controls and request construction that should
  be regression-tested.
