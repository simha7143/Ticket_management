# Ticket Management API

A RESTful Ticket Management API built with **FastAPI**, **SQLAlchemy**, **SQLite**, **Alembic**, and **Pydantic** for managing users, support tickets, and comments.

## Technology Stack

- **Python** 3.14+
- **FastAPI** — Web framework and OpenAPI schema generation
- **SQLAlchemy** — ORM and database session management
- **SQLite** — Relational database (`ticket.db`) with foreign-key enforcement (`PRAGMA foreign_keys=ON`)
- **Alembic** — Database schema migrations
- **Pydantic** — Request/response validation and serialization (`email-validator` included)
- **pytest** & **httpx** — Integration testing

- **JWT** bearer authentication with PyJWT, Argon2 password hashing, and database-backed roles

## Project Structure

```text
ticket-api/
├── alembic/
│   ├── versions/
│   │   └── e2006e2a6293_create_users_tickets_comments.py
│   └── env.py
├── tests/
│   ├── conftest.py
│   ├── test_comments.py
│   ├── test_tickets.py
│   └── test_users.py
├── API_SPECIFICATION.md
├── alembic.ini
├── database.py
├── main.py
├── models.py
├── openapi.json
├── pyproject.toml
├── README.md
├── requirements.txt
├── schemas.py
├── summarization.py
└── seed.py
```

## Installation

### Option 1: Using `uv` (recommended)

```bash
cd ticket-api
uv sync
```

### Option 2: Using `pip` and a virtual environment

```bash
cd ticket-api
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
```

## Environment Setup & Database Configuration

- The application uses SQLite by default (`sqlite:///./ticket.db`); the API's
  SQLAlchemy engine accepts a `DATABASE_URL` process-environment override.
- JWT authentication reads `JWT_SECRET_KEY` from the environment or `.env` file. Copy `.env.example` to `.env` and set a random secret of at least 32 characters. Generate one with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. The `.env` file is ignored by Git.
- The `POST /summarize` endpoint uses the OpenAI chat completions API. Configure `LLM_API_KEY` in the environment or `.env`; `OPENAI_MODEL` is optional and defaults to `gpt-4o-mini`. Without an API key, the endpoint responds with HTTP 503 rather than returning a placeholder summary.
- SQLite `PRAGMA foreign_keys=ON` is enabled on every connection in `database.py`.

### Text Summarization

Send non-empty text to `POST /summarize`:

```json
{"text": "Text to summarize."}
```

Successful requests return:

```json
{"summary": "A concise summary of the text."}
```

The service calls the configured OpenAI model from `summarization.py`; provider
failures return HTTP 502 and missing configuration returns HTTP 503. Tests mock
the route's imported service function and do not call the external API.

## Alembic Migrations

Apply all migrations to create or update the SQLite tables (`users`, `tickets`, `comments`):

```bash
uv run alembic upgrade head
```

Check current migration status:

```bash
uv run alembic current
```

Register an account, then promote a trusted account to agent from the project directory:

```bash
uv run python make_agent.py agent@example.com
```

There is no public role-promotion endpoint. New registrations receive the `employee` role. The former `make_admin.py` filename remains as a compatibility alias and also assigns the `agent` role.
For an existing legacy account whose `hashed_password` is empty, set its password locally with `uv run python set_legacy_password.py user@example.com`; the password is prompted without echo and only its Argon2 hash is stored.

## Seed Data

Populate the database with synthetic sample data (5 users, 12 tickets across all statuses/priorities, and 12 comments). The script is idempotent and safe to run multiple times:

```bash
uv run python seed.py
```

## Running the FastAPI Server

Start the development server with auto-reload:

```bash
uv run uvicorn main:app --reload
```

- **Base URL:** `http://127.0.0.1:8000`
- **Swagger UI Documentation:** `http://127.0.0.1:8000/docs`
- **ReDoc Documentation:** `http://127.0.0.1:8000/redoc`
- **Live OpenAPI JSON Endpoint:** `http://127.0.0.1:8000/openapi.json`
- **Exported OpenAPI JSON File:** [`openapi.json`](./openapi.json)

To re-export `openapi.json`:

```bash
uv run python -c "import json; from main import app; open('openapi.json', 'w', encoding='utf-8').write(json.dumps(app.openapi(), indent=2))"
```

## Running Integration Tests

The test suite uses an isolated in-memory SQLite database (`sqlite:///:memory:`) and does not modify `ticket.db`.

```bash
uv run pytest -v
```

### Expected Test Results

Running `uv run pytest -v` executes the integration and authorization tests in `tests/`.

## Isolated Browser-Test Account

Start the browser-test API from `ticket-api/`:

```bash
uv run python run_e2e.py
```

The script pins the API to the ignored `ticket-api/e2e-test.db` SQLite file,
prompts for a dedicated employee name/email and password, and stores only an
Argon2 hash using the application's existing password helper. The password is
entered without display and is never written to source or printed. The script
generates a temporary JWT signing key and binds the API to `127.0.0.1`; it does
not use the development `ticket.db` or production credentials. Use the
entered test identity in the frontend login form while this API is running.

## Security Scan

Run Bandit against the project Python files, including tests and migrations:

```bash
uv run bandit -c pyproject.toml -r . -x .venv,venv,alembic/versions
uv run pip-audit
```

The configuration excludes local virtual-environment/cache files and treats pytest assertions as test checks.
