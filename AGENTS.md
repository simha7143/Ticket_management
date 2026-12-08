# Ticket Management Repository

## Project overview
- Full-stack ticket system: React/TypeScript frontend and FastAPI/Python backend.
- The applications are separate processes. The browser calls the API over HTTP.
- Preserve the existing architecture: do not replace, duplicate, or merge these applications.

## Architecture map
- `ticket-frontend/`: Vite React application.
- `ticket-frontend/src/main.tsx`: React entry point; renders `App.tsx`.
- `ticket-frontend/src/App.tsx`: authentication/view state and top-level navigation.
- `ticket-frontend/src/components/`: React UI components.
- `ticket-frontend/src/services/ticketApi.ts`: Fetch API calls, base URL, bearer token, errors.
- `ticket-frontend/src/types/ticket.ts`: shared frontend data types.
- `ticket-frontend/vite.config.ts`: Vite React configuration.
- `ticket-api/main.py`: FastAPI app, CORS, routes, and exception handlers.
- `ticket-api/auth.py`: password lookup, JWT creation/validation, current-user dependency, role dependency.
- `ticket-api/security.py`: Argon2 password hashing and verification.
- `ticket-api/database.py`: SQLite SQLAlchemy engine and `get_db()` session dependency.
- `ticket-api/models.py`: SQLAlchemy `User`, `Ticket`, and `Comment` models.
- `ticket-api/schemas.py`: Pydantic request and response schemas.
- `ticket-api/alembic/`: Alembic migration environment and revisions.
- `ticket-api/tests/`: pytest integration and authorization tests.
- `docs/architecture.md`: architecture documentation; verify it against source.
- `specs/`: feature planning artifacts, not runtime implementation authority.

## Relationship and authorization
- Frontend base URL: `VITE_API_BASE_URL`, or `http://127.0.0.1:8000`; see `ticket-frontend/src/services/ticketApi.ts`.
- `ticketApi.ts` uses `fetch`, JSON bodies, and `Authorization: Bearer <token>`.
- Login is `POST /token`; registration is `POST /register`; current profile is `GET /users/me`.
- Ticket and comment routes are implemented in `ticket-api/main.py`.
- `ticket-api/auth.py` uses HS256 bearer JWTs and database-backed users/roles.
- Employees may access only tickets owned by `current_user.id`; agents may access all tickets.
- Ticket/comment server-side access is checked by `_get_accessible_ticket()` in `ticket-api/main.py`.
- Never trust client-supplied ownership or role fields. Never expose passwords or password hashes.
- Never log, return, commit, or document JWT secrets or plaintext credentials.

## Database
- SQLite: `ticket-api/ticket.db`, configured by `DATABASE_URL = "sqlite:///./ticket.db"` in `ticket-api/database.py`.
- SQLAlchemy session factory and `get_db()` are in `ticket-api/database.py`.
- Entity definitions are in `ticket-api/models.py`; migrations are in `ticket-api/alembic/`.

## Run commands
- Backend setup/run: `cd ticket-api`, `uv sync`, `uv run uvicorn main:app --reload`.
- Backend migrations: `cd ticket-api`, `uv run alembic upgrade head`.
- Frontend setup/run: `cd ticket-frontend`, `npm install`, `npm run dev`.
- Frontend build: `cd ticket-frontend`, `npm run build`.

## Test and lint commands
- Backend: `cd ticket-api`, `uv run pytest -v`.
- Backend security scans: `uv run bandit -c pyproject.toml -r . -x .venv,venv,alembic/versions` and `uv run pip-audit`.
- Frontend test: `cd ticket-frontend`, `npm run test -- --run`.
- Frontend lint: `cd ticket-frontend`, `npm run lint`.

## Coding conventions
- Frontend: React 19 functional components, `.ts/.tsx`, shared types, components in `src/components/`, API calls in `src/services/`, accessible semantic HTML, and loading/empty/error states.
- Backend: FastAPI dependencies, Pydantic validation, SQLAlchemy sessions, explicit response models, and Alembic for schema changes.
- Use `get_db()` for database access and `get_current_user` or `require_role()` for protected operations.
- Add focused pytest coverage for backend behavior. Frontend Vitest/RTL sources are currently unknown because no Vitest config or test source files are present.
