<!--
Sync Impact Report
Version change: unversioned scaffold -> 1.0.0 (initial constitution)
Modified principles: none (initial adoption)
Added sections: Core Principles; Application and Data Constraints; Delivery and Compliance
Removed sections: none
Follow-up TODO: Confirm the original ratification date.
-->

# Ticket Management Application Constitution

## Core Principles

### I. Preserve the Existing Architecture
All work MUST extend the existing React frontend and FastAPI backend rather than
creating a replacement application or introducing a competing architecture.
Backend API development MUST use FastAPI. Database operations MUST use SQLAlchemy
with the existing database and established project patterns. This keeps changes
compatible with the application and its users.

### II. Validate API Data and Keep Persistence Consistent
Every incoming API payload and parameter MUST be validated with appropriate
schemas and constraints before application logic or persistence uses it. Database
reads and writes MUST use SQLAlchemy and follow existing transaction and migration
practices. API responses MUST use explicit schemas that expose only intended
fields.

### III. Enforce Authentication, Authorization, and Ticket Ownership
Every protected endpoint MUST authenticate the caller and enforce the required
authorization. Employees MUST access only tickets they own; agents MAY access all
tickets. Authorization MUST be checked for every operation involving a client-
supplied ticket ID, including ticket and comment operations. The server MUST
derive ticket ownership from the authenticated identity and MUST NOT trust a
client-supplied owner or ticket ID as proof of permission.

### IV. Protect Credentials and Sensitive Information
Passwords MUST be stored using Argon2 or bcrypt and MUST never be stored or
returned in plaintext. JWT signing secrets MUST come from environment variables
or a secure secret store, never source code. Passwords, tokens, secrets, and
sensitive user information MUST NOT appear in logs or API responses. Security
failures MUST fail closed without disclosing sensitive data.

### V. Test and Maintain Every Change
New functionality MUST include focused tests. Authorization changes MUST include
positive and negative tests for permitted and denied access, including employee
ownership and agent access where applicable. Code MUST follow readable,
maintainable project conventions, and important changes MUST be documented.

## Application and Data Constraints

- The frontend is React; backend APIs are FastAPI; database access uses SQLAlchemy.
- Work MUST preserve and reuse the existing application and database rather than
  creating a parallel system.
- Request validation and response serialization MUST use schemas appropriate to
  the endpoint.
- Ticket ownership MUST be assigned and verified on the server from the
  authenticated user. Ticket identifiers supplied by clients MUST be treated as
  untrusted input.

## Delivery and Compliance

- Changes MUST include tests covering introduced behavior and relevant failure
  paths; authorization tests MUST cover both allow and deny outcomes.
- Before completion, contributors MUST run the narrowest relevant tests and
  checks, and MUST report any required checks that could not be run.
- Important API, data, security, or behavior changes MUST be documented.
- Reviews MUST verify compliance with this constitution, especially architecture
  preservation, schema validation, authorization, privacy, and test coverage.

## Governance

This constitution governs project implementation and takes precedence over
conflicting local practices. Amendments MUST be reviewed and documented in this
file. Each amendment MUST update the last-amended date and version, and MUST
preserve the existing application architecture unless an explicitly approved
amendment changes that requirement.

Versioning follows semantic versioning: MAJOR for backward-incompatible
governance changes, MINOR for added or materially expanded principles or
requirements, and PATCH for non-semantic clarifications and corrections.
Contributors and reviewers MUST check proposed work against these principles
during planning, implementation, and review; deviations require an explicit,
documented amendment before the work proceeds.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): Confirm the original adoption date. | **Last Amended**: 2026-11-30
