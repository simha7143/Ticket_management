# Project-Wide Copilot Instructions

## Project and Architecture

- Work within the existing full-stack application: `ticket-frontend/` is a React
  and TypeScript frontend, and `ticket-api/` is a FastAPI backend using
  SQLAlchemy and SQLite.
- Preserve the existing architecture and conventions. Do not replace the
  frontend or backend, add a competing framework, duplicate an API or
  model/component, or introduce a second database.
- Reuse existing modules and patterns:
  - Frontend: `ticket-frontend/src/App.tsx`,
    `ticket-frontend/src/components/`, `ticket-frontend/src/services/`,
    and `ticket-frontend/src/types/`.
  - Backend: `ticket-api/main.py`, `ticket-api/auth.py`,
    `ticket-api/database.py`, `ticket-api/models.py`,
    `ticket-api/schemas.py`, and `ticket-api/crud.py` only if its existing
    helpers are relevant.
- Prefer small, focused changes. Update directly related tests and documentation
  when behavior changes.

## Backend Requirements

- Use FastAPI route dependencies and Pydantic schemas for request and response
  validation. Preserve the existing `/tickets`, `/users`, `/register`, `/token`,
  and comment routes unless a specification explicitly changes the API.
- Reuse `get_db()`, SQLAlchemy sessions, models in `ticket-api/models.py`, and
  authentication dependencies in `ticket-api/auth.py`.
- Database operations must use SQLAlchemy and existing transaction patterns.
  SQLite schema changes must use Alembic migrations rather than ad hoc database
  edits.
- Protected operations must authenticate the caller. Employees may access only
  tickets they own. Agents may access all tickets. Every client-supplied ticket
  ID used for ticket or comment operations must be authorization-checked on the
  server.
- Ticket ownership and user role must come from the authenticated user/database,
  not client request fields or JWT role claims.
- Return explicit Pydantic response models and never expose passwords or
  password hashes.

## Frontend Requirements

- Use React functional components, hooks, and TypeScript. The actual source uses
  `.tsx` and `.ts`; there are no `.jsx` or `.js` application sources.
- Keep reusable components under `ticket-frontend/src/components/`, types under
  `ticket-frontend/src/types/`, and HTTP calls under
  `ticket-frontend/src/services/`.
- Use semantic HTML, accessible labels, visible keyboard interactions, and
  loading, empty, success, and error states.
- Integrate with the existing FastAPI contract. Never invent endpoints or
  response fields.

## Security

- Passwords must use the existing Argon2 configuration in
  `ticket-api/security.py`; never log or return plaintext passwords or hashes.
- JWT signing secrets must come from `JWT_SECRET_KEY` through the environment
  or `.env`, as implemented in `ticket-api/auth.py`. Never add signing secrets
  to source code or documentation examples.
- Never disclose sensitive information in logs, API responses, validation
  responses, or frontend error states.
- Authentication and authorization failures must fail closed. Preserve 401
  responses for missing or invalid credentials and 403 responses for
  authenticated users lacking permission.

## Validation and Testing

- Validate every incoming payload and query parameter with appropriate Pydantic
  schemas or FastAPI parameter types before application logic or persistence.
- Add focused tests for every behavior change:
  - Backend: pytest/FastAPI `TestClient` tests with the existing isolated
    in-memory SQLite fixture in `ticket-api/tests/conftest.py`.
  - Frontend: Vitest and React Testing Library where component or API-client
    tests are applicable, using `npm run test -- --run`.
- Authorization changes require positive and negative tests for employee
  ownership and agent access.
- Run the narrowest relevant tests and lint/build checks. Report any check that
  cannot be run.
- Do not modify `ticket.db`, test database contents, or application data merely
  for validation.

