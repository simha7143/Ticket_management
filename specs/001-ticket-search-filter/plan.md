# Implementation Plan: Ticket Search and Filtering

**Branch**: `001-ticket-search-filter` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-ticket-search-filter/spec.md`

## Summary

Extend the existing ticket listing experience with title keyword search and the
existing status filter while preserving priority filtering, pagination, and
authentication. Add the optional keyword to the existing authenticated ticket
listing request, apply title and status filters together inside the current
role-scoped SQLAlchemy query, and expose the keyword through the existing React
filter controls and API client. No database schema or migration changes are
required.

## Technical Context

**Language/Version**: Python 3.14+; TypeScript 7 / React 19

**Primary Dependencies**: FastAPI, SQLAlchemy, Pydantic, pytest, httpx; React,
Vite, TypeScript. Add Vitest, jsdom, and React Testing Library for focused
frontend component and API-client tests because the frontend currently has no
test runner.

**Storage**: Existing SQLite database accessed through SQLAlchemy; no schema
change or migration is planned.

**Testing**: pytest and FastAPI TestClient using the existing isolated in-memory
SQLite test database; Vitest and React Testing Library for frontend unit tests;
TypeScript/Vite production build and Oxlint.

**Target Platform**: Existing browser-based React frontend and FastAPI service.

**Project Type**: Existing full-stack web application; extend `ticket-api/` and
`ticket-frontend/`.

**Performance Goals**: Meet SC-006: at least 95% of searches return within two
seconds for datasets up to 10,000 tickets.

**Constraints**: Preserve employee-only-own-ticket and agent-all-ticket
visibility. Apply authorization scope and filters before pagination. Keep
existing response fields and filters. Trim keyword input, treat blank input as
omitted, reject trimmed keywords longer than 100 characters, and return 422 for
invalid status or excessive keyword length.

**Scale/Scope**: One optional title keyword and one optional status filter on the
existing ticket list; no new persisted entities or endpoints.

## Constitution Check

| Principle | Result | Design evidence |
|---|---|---|
| Preserve the existing React, FastAPI, and SQLAlchemy architecture | PASS | Extend the existing ticket list, route, and query; no replacement application. |
| Validate request data and preserve persistence practices | PASS | Validate optional query parameters and status values; no schema or database changes. |
| Enforce authentication, authorization, and ticket ownership | PASS | Keep current authentication dependency and apply employee ownership scope before filters and pagination; agents retain all-ticket access. |
| Protect credentials and sensitive information | PASS | Reuse existing safe response shape; search adds no sensitive response fields. |
| Test and maintain every change | PASS | Add backend positive/negative authorization integration tests and focused frontend tests; document request behavior. |

No constitutional exception is required.

## Project Structure

### Documentation (this feature)

```text
specs/001-ticket-search-filter/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── get-tickets.md
└── tasks.md
```

### Source Code (repository root)

```text
ticket-api/
├── main.py
├── schemas.py
└── tests/
    ├── test_tickets.py
    └── test_auth.py

ticket-frontend/
├── package.json
├── vitest.config.ts
└── src/
    ├── components/
    │   ├── TicketFilters.tsx
    │   ├── TicketFilters.test.tsx
    │   ├── TicketFiltersStatus.test.tsx
    │   └── TicketList.tsx
    ├── services/
    │   ├── ticketApi.ts
    │   └── ticketApi.test.ts
    └── types/
        └── ticket.ts
```

**Structure Decision**: Keep the current separate `ticket-api/` and
`ticket-frontend/` projects. Backend behavior belongs in the existing FastAPI
ticket-list handler and its existing API test files. Frontend behavior belongs
in the existing filter component, list component, ticket API service, and
ticket parameter types. Frontend unit tests live beside their corresponding
source modules.

## Complexity Tracking

No constitutional violations identified.
