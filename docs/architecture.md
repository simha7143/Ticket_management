# Architecture

## Overview

This repository contains two cooperating applications:

- `ticket-frontend/`: React 19, TypeScript, Vite, and CSS browser client.
- `ticket-api/`: FastAPI Python API using Pydantic, SQLAlchemy, SQLite, and
  Alembic.

The applications are not a monolith. The frontend calls the backend over HTTP
using the Fetch API. The backend persists ticket-management data in SQLite.

## Frontend Structure

The frontend entry point is `ticket-frontend/src/main.tsx`, which creates the
React root and renders `ticket-frontend/src/App.tsx` with
`React.StrictMode`.

Important directories and modules:

- `src/App.tsx` manages authentication state, active view state, summary
  tickets, refresh state, and top-level navigation.
- `src/components/` contains reusable React components:
  `AuthForm`, `TicketList`, `TicketFilters`, `TicketForm`,
  `TicketDetails`, `TicketCard`, `CommentSection`, `StatusBadge`,
  `Loading`, and `ErrorMessage`.
- `src/services/ticketApi.ts` centralizes API URLs, bearer-token state,
  request execution, error parsing, and endpoint calls.
- `src/types/ticket.ts` defines `User`, `Ticket`, `Comment`, status/priority
  unions, payload types, filter parameters, and API error types.
- `src/App.css` and `src/index.css` contain application styling.

The source contains `.tsx` and `.ts` files. No `.jsx` or `.js` application
source files were found. Vite is configured in
`ticket-frontend/vite.config.ts` with `@vitejs/plugin-react`.

The frontend package currently includes React, ReactDOM, Vite, TypeScript,
Oxlint, Vitest, jsdom, and React Testing Library. Vitest configuration and
frontend test source files were not found during inspection.

## Backend Structure

`ticket-api/main.py` creates the FastAPI application and declares route
handlers and custom 401/403/404/422-style JSON error handling. CORS allows
`http://localhost:5173` and `http://127.0.0.1:5173`.

Key modules:

- `database.py`: creates the SQLAlchemy engine for `sqlite:///./ticket.db`,
  enables foreign keys on SQLite connections, creates `SessionLocal`, and
  exposes `get_db()` as a FastAPI dependency.
- `models.py`: defines SQLAlchemy `User`, `Ticket`, and `Comment` entities,
  fields, constraints, relationships, and foreign keys.
- `schemas.py`: defines Pydantic create/update/read and authentication
  payload/response schemas.
- `auth.py`: validates users and JWTs and provides
  `get_current_user()` and `require_role()`.
- `security.py`: provides Argon2 password hashing and verification through
  `pwdlib.PasswordHash.recommended()`.
- `crud.py`: exists, but no helpers are implemented in the inspected file.
- `alembic/`: contains schema migrations for users, tickets, comments, password
  hashes, and roles.
- `tests/conftest.py`: creates an isolated in-memory SQLite test database and
  overrides `get_db()`.

The main API model classes are:

- `User`: ID, name, email, optional legacy/Argon2 password hash, and role
  (`employee` or `agent`).
- `Ticket`: ID, title, nullable description, status, priority, owner
  `user_id`, and creation timestamp.
- `Comment`: ID, content, ticket ID, comment author `user_id`, and creation
  timestamp.

## API Communication

The frontend defaults to `http://127.0.0.1:8000` and may override it with
`VITE_API_BASE_URL`.

Verified routes include:

- `POST /register`: register an employee account.
- `POST /token`: authenticate with the OAuth2 password form and receive a
  bearer token.
- `GET /users/me`: retrieve the safe authenticated-user response.
- `GET /users` and `POST /users`: agent-only user operations.
- `GET /tickets`: retrieve the role-visible ticket list.
- `POST /tickets`: create a ticket owned by the authenticated user.
- `GET/PATCH/DELETE /tickets/{ticket_id}`: retrieve, update, or delete an
  accessible ticket.
- `GET/POST /tickets/{ticket_id}/comments`: retrieve or create comments on an
  accessible ticket.

`ticketApi.ts` sends JSON bodies and bearer tokens with `fetch`. Login uses
form-encoded `username` and `password` fields.

The actual current `GET /tickets` implementation supports `status`, `priority`,
`skip`, and `limit`. Ticket-title keyword search is described in feature
planning documents under `specs/001-ticket-search-filter/`, but it was not
present in the inspected backend/frontend implementation.

## Database and Migration Layer

The runtime database is `ticket-api/ticket.db`; the production database URL is
configured directly in `database.py`. Foreign-key enforcement is enabled with
SQLite PRAGMA settings.

Alembic migrations under `ticket-api/alembic/versions/` record the current
schema evolution. Database writes and reads use SQLAlchemy sessions rather than
raw SQL in application routes.

## Authentication and Authorization Flow

1. A user registers through `POST /register` or an existing account logs in
   through `POST /token`.
2. `auth.py` verifies the password against the stored Argon2 hash and creates
   a signed JWT containing `sub`, `iat`, and `exp`. The role is not copied into
   the JWT.
3. Protected routes use `get_current_user`, which validates the bearer token
   and loads the current `User` from the database.
4. Agent-only user routes use `require_role("agent")`, whose role check reads
   the database-backed user role.
5. Ticket-list queries add `Ticket.user_id == current_user.id` for employees.
   Agents receive all matching tickets.
6. Ticket and comment operations use `_get_accessible_ticket()` to verify
   existence and employee ownership or agent-wide access.

New registrations receive the `employee` role. No public role-promotion route
exists; an agent role is assigned through the existing local role-management
scripts or database process.

## Important Request and Data Flow

### Authentication

`AuthForm.tsx` calls `authenticateUser()` or `registerUser()` in
`ticketApi.ts`. The service stores the returned bearer token in memory and
loads `/users/me`. `App.tsx` receives the user and stores it for view rendering;
sign-out clears the token and application state.

### Ticket List

`TicketList.tsx` owns status and priority filter state. On filter or refresh
changes, it calls `getTickets()` with the selected values and pagination
parameters. `ticketApi.ts` builds `URLSearchParams` and adds the bearer header
through the shared `requestJson()` helper.

The backend applies its role restriction, status/priority filters, and
pagination in `main.py`. It returns explicit `TicketRead` response objects.
The frontend maps results to `TicketCard.tsx` components and reports loading,
error, and empty states.

### Ticket Details and Updates

`TicketDetails.tsx` loads `GET /tickets/{ticket_id}` and allows an accessible
user to update status through `PATCH /tickets/{ticket_id}`.
`CommentSection.tsx` loads and creates comments through the comment endpoints.
The backend derives comment and ticket ownership from the authenticated user
and checks the ticket through `_get_accessible_ticket()`.

### Error Handling

FastAPI custom exception handlers provide structured JSON error fields:
`type`, `title`, `status`, and `detail`. Request-validation input values are
removed before validation errors are returned.

The frontend parses both string and array `detail` bodies and converts fetch
network, HTTP, and invalid-JSON failures into `ApiRequestError`.

## Security and Unknown Areas

- Verified password storage uses Argon2 through `pwdlib`.
- Verified JWT signing configuration reads `JWT_SECRET_KEY` and requires at
  least 32 characters.
- Verified response schemas do not include password hashes.
- Docker deployment configuration was not found. Deployment, hosting, reverse
  proxy configuration, and production database hosting are unknown.
- A frontend `.env.example` is referenced by the frontend README, but the file
  was not present in the inspected repository structure.
- Current frontend test source and Vitest configuration are unknown/not present.
