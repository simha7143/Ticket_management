---
applyTo: 'ticket-api/**/*.py'
---

# Backend Instructions

These instructions apply to Python files under `ticket-api/`.

## Existing Structure

- `ticket-api/main.py` contains the FastAPI app, CORS middleware, exception
  handlers, and REST route definitions.
- `ticket-api/database.py` creates the SQLAlchemy SQLite engine and provides
  `get_db()`, a `SessionLocal`, and foreign-key enforcement.
- `ticket-api/models.py` defines the SQLAlchemy `User`, `Ticket`, and `Comment`
  entities and their relationships.
- `ticket-api/schemas.py` defines Pydantic request and response models.
- `ticket-api/auth.py` contains password-user lookup, JWT creation/validation,
  `get_current_user`, and `require_role`.
- `ticket-api/security.py` owns the existing Argon2 password hash helper.
- `ticket-api/crud.py` currently contains no implemented CRUD helpers; do not
  assume it is an established active abstraction. Route changes should follow
  the existing patterns in `main.py` unless a design explicitly adds shared
  CRUD functions.
- `ticket-api/alembic/` contains migrations and `ticket-api/alembic.ini`
  configures Alembic.
- `ticket-api/tests/` contains pytest/FastAPI integration tests; shared fixtures
  are in `ticket-api/tests/conftest.py`.

## FastAPI and Pydantic

- Use the existing FastAPI application and dependency-injection patterns.
- Extend `main.py` routes surgically; do not create a parallel API application.
- Define request bodies with Pydantic models in `schemas.py` and use
  `response_model` on API responses.
- Use FastAPI `Literal` types or Pydantic constraints for enum-like values and
  numeric bounds.
- Existing ticket status values are `open`, `in_progress`, and `closed`.
  Existing priority values are `low`, `medium`, `high`, and `urgent`.
- Keep the existing custom HTTP and validation error handlers in `main.py`.
  Remove `input` values from validation errors as already implemented, and do
  not add secret or password values to error bodies.
- Preserve HTTP 401 for authentication failures, 403 for authorization failures,
  404 for inaccessible/missing resources as implemented, 422 for validation
  failures, and 204 for successful deletion.

## SQLAlchemy and Persistence

- Accept a `Session` dependency created through `get_db()` rather than creating
  ad hoc database sessions in route handlers.
- Build role-scoped queries before applying result filters and pagination.
  Employees must be filtered by `Ticket.user_id == current_user.id`; agents must
  not receive an owner restriction.
- Reuse existing SQLAlchemy models and relationships. Do not duplicate entities
  or add schema fields without a data-model update and an Alembic migration.
- Commit and refresh newly created or updated rows using existing patterns.
  Roll back transaction failures and surface stable HTTP errors instead of
  leaking database exceptions.
- Preserve foreign-key behavior and SQLite conventions. Do not edit
  `ticket.db` directly for application changes.

## Authentication and Authorization

- Use `get_current_user` for protected endpoints and `require_role("agent")`
  for agent-only user-management routes.
- Derive ownership and role from the database-backed authenticated `User`.
- Never trust a client-supplied `user_id`, owner, role, or ticket ID for
  authorization. Ticket creation must set `Ticket.user_id` from the
  authenticated user.
- For ticket and comment operations, check that the ticket exists and that the
  employee owns it or the caller is an agent. Reuse
  `_get_accessible_ticket()` rather than duplicating this logic.
- JWT secrets must come from `JWT_SECRET_KEY`; the existing implementation
  rejects secrets shorter than 32 characters and uses HS256 with 30-minute
  expiration.
- Passwords must use `ticket-api/security.py`'s `PasswordHash.recommended()`
  Argon2 configuration. Never return `hashed_password`.

## Testing

- Use pytest and FastAPI `TestClient` from `ticket-api/tests/conftest.py`.
- The test fixture uses an isolated in-memory SQLite database and overrides
  `get_db`; it does not modify `ticket.db`.
- Use the `login_as` fixture for realistic registered users and bearer tokens.
- Add focused tests beside existing modules:
  - Authentication and role behavior in `test_auth.py`.
  - Ticket behavior in `test_tickets.py`.
  - Comments in `test_comments.py`.
  - Registration and user behavior in the matching test modules.
- Test success paths and relevant failures, including missing/invalid/expired
  credentials, employee denial, agent access, invalid enums, pagination bounds,
  not-found resources, and sensitive response fields.
- Run from `ticket-api/`:

  ```powershell
  uv run pytest -q
  ```

- Use Bandit and `pip-audit` for security-oriented checks when dependencies or
  security-sensitive code change.

