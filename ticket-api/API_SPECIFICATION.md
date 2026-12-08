# Ticket Management API – OpenAPI Specification

## 1. Project Overview

The Ticket Management API is designed to manage users, support tickets and comments. It provides REST API endpoints for creating, retrieving, updating and deleting records.

**Technology:** FastAPI, SQLAlchemy, SQLite, Alembic, Pydantic.

## 2. Database Design

### 2.1 Users Table

| Field | Data Type | Required | Constraints |
|---|---|---|---|
| id | Integer | Auto-generated | Primary Key |
| name | String | Yes | Not Null |
| email | String | Yes | Unique, Not Null |
| hashed_password | String | No | Nullable for legacy users; Argon2 hash, never returned by the API |
| role | String | Yes | `employee` by default; `employee` or `agent` |

### 2.2 Tickets Table

| Field | Data Type | Required | Constraints |
|---|---|---|---|
| id | Integer | Auto-generated | Primary Key |
| title | String | Yes | Not Null |
| description | Text | No | Nullable |
| status | String | Yes | open, in_progress, closed |
| priority | String | Yes | low, medium, high, urgent |
| user_id | Integer | Yes | Foreign Key → users.id |
| created_at | DateTime | Auto-generated | Not Null |

### 2.3 Comments Table

| Field | Data Type | Required | Constraints |
|---|---|---|---|
| id | Integer | Auto-generated | Primary Key |
| content | Text | Yes | Not Null |
| ticket_id | Integer | Yes | Foreign Key → tickets.id |
| user_id | Integer | Yes | Foreign Key → users.id |
| created_at | DateTime | Auto-generated | Not Null |

## 3. Database Relationships

- One user can create multiple tickets.
- One ticket can contain multiple comments.
- One user can write multiple comments.
- Each ticket belongs to one user.
- Each comment belongs to one ticket and one user.

## 4. API Endpoints

| Method | Endpoint | Description | Success Status |
|---|---|---|---|
| POST | /register | Register a user with a password | 201 |
| POST | /token | Log in and issue a bearer token | 200 |
| GET | /users/me | Retrieve the authenticated user's safe profile | 200 |
| POST | /users | Create a user (agent only) | 201 |
| GET | /users | Retrieve all users (agent only) | 200 |
| GET | /admin/users | Retrieve all users (agent only, legacy route) | 200 |
| POST | /tickets | Create a ticket | 201 |
| GET | /tickets | Retrieve tickets with pagination and filters | 200 |
| GET | /tickets/{ticket_id} | Retrieve a ticket by ID | 200 |
| PATCH | /tickets/{ticket_id} | Partially update a ticket | 200 |
| DELETE | /tickets/{ticket_id} | Delete a ticket | 204 |
| POST | /tickets/{ticket_id}/comments | Add a comment | 201 |
| GET | /tickets/{ticket_id}/comments | Retrieve ticket comments | 200 |

## Authentication and Authorization

`POST /register` and `POST /token` are public. Login uses OAuth2 form fields `username` and `password`; the username is matched to the existing `User.name` field (email is also accepted). Access tokens are signed with `JWT_SECRET_KEY`, expire after 30 minutes, and contain `sub`, `iat` and `exp` claims. The key is loaded from the process environment or local `.env` file and must contain at least 32 characters.

All ticket and comment routes require a bearer token. Employees can view and change only tickets they own; agents can manage all tickets. Ticket and comment ownership always comes from the authenticated user. User-management routes require the `agent` role, which is read from the database. New accounts receive `employee`; promote a trusted account locally with `uv run python make_agent.py user@example.com` after registering it. The legacy `/admin/users` path and `make_admin.py` command remain as compatibility aliases, but both require or assign the `agent` role.

Legacy user rows without a password hash remain intact but cannot log in until an operator sets a password locally with `python set_legacy_password.py user@example.com`.

## 5. Request Body Specifications

### User Registration: POST /register

The existing User model uses `name` rather than `username`; `username` is also accepted as an input alias. The password is required and is stored only as an Argon2 hash.

| Field | Type | Required |
|---|---|---|
| name (or username) | String | Yes |
| email | Email | Yes |
| password | String | Yes |

Example:

    {
      "username": "Alex Kumar",
      "email": "alex@example.com",
      "password": "a-long-password"
    }

Duplicate names or email addresses return HTTP 409. Passwords must contain at least eight characters. The response contains only the user ID, name, email and application role; it never contains the password or password hash.

### 5.1 Create User – POST /users

| Field | Type | Required |
|---|---|---|
| name | String | Yes |
| email | String | Yes |

Example:

    {
      "name": "Alex Kumar",
      "email": "alex@example.com"
    }

### 5.2 Create Ticket – POST /tickets

| Field | Type | Required |
|---|---|---|
| title | String | Yes |
| description | String | No |
| status | String | No, defaults to open |
| priority | String | No, defaults to medium |

Example:

    {
      "title": "Login issue",
      "description": "Unable to log in",
      "status": "open",
      "priority": "high"
    }

### 5.3 Update Ticket – PATCH /tickets/{ticket_id}

All fields are optional. Only supplied fields are updated.

Example:

    {
      "status": "in_progress",
      "priority": "urgent"
    }

### 5.4 Create Comment – POST /tickets/{ticket_id}/comments

| Field | Type | Required |
|---|---|---|
| content | String | Yes |

Example:

    {
      "content": "We are investigating the issue."
    }

## 6. Response Specifications

Successful user creation and registration return the generated user ID, name, email and application role. Passwords and password hashes are never included.

Successful ticket creation returns its ID, title, description, status, priority, user ID and creation timestamp.

Successful comment creation returns its ID, content, ticket ID, user ID and creation timestamp.

A ticket deletion returns HTTP 204 No Content.

## 7. Pagination and Filtering

The GET /tickets endpoint supports the following query parameters:

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| skip | Integer | No | 0 | Number of records to skip |
| limit | Integer | No | 10 | Maximum number of records |
| status | String | No | None | Filter by ticket status |
| priority | String | No | None | Filter by ticket priority |

Example:

    GET /tickets?skip=0&limit=10

Example with filters:

    GET /tickets?status=open&priority=high&skip=0&limit=10

## 8. HTTP Status Codes

| Status Code | Meaning | Usage |
|---|---|---|
| 200 | OK | Successful retrieval or update |
| 201 | Created | Successful user, ticket or comment creation |
| 204 | No Content | Successful ticket deletion |
| 400 | Bad Request | Invalid operation or request |
| 401 | Unauthorized | Missing, invalid or expired access token or invalid login |
| 403 | Forbidden | Authenticated user lacks ownership or required role |
| 404 | Not Found | User, ticket or comment not found |
| 409 | Conflict | Duplicate user name or email |
| 422 | Unprocessable Entity | Request validation failure |
| 500 | Internal Server Error | Unexpected server-side failure |
| 503 | Service Unavailable | JWT signing secret is not configured |

## 9. Error Response Format

The API uses a consistent JSON error structure.

Example:

    {
      "type": "about:blank",
      "title": "Not Found",
      "status": 404,
      "detail": "Ticket with ID 100 was not found"
    }

## 10. Validation Rules

- User name and email are required; registration also requires a password.
- Email addresses must be unique.
- Registration names must not already exist.
- Ticket title is required.
- Ticket status must be open, in_progress or closed.
- Ticket priority must be low, medium, high or urgent.
- Ticket and comment ownership is assigned from the authenticated account; client-supplied user IDs are ignored.
- Comment content is required.
- Comment ticket_id and user_id must reference existing records.
- Pagination limit must be a positive integer and skip must be non-negative.

## 11. Testing Requirements

- Test user creation and retrieval.
- Test ticket creation, retrieval, update and deletion.
- Test comment creation and retrieval.
- Test pagination and filtering.
- Test invalid request data and missing records.
- Run integration tests using pytest and httpx against a separate test database.
- Verify registration password hashing, duplicate handling and response privacy.
- Verify token claims and expiry, unauthenticated rejection, ticket ownership and agent role checks.

## 12. Security

SQLAlchemy ORM queries and parameterized operations are used for database access. User-provided values must not be concatenated into raw SQL statements. Passwords are hashed with pwdlib's recommended Argon2 configuration. JWT signing secrets are not stored in source code, and responses never include passwords or password hashes. Validation errors do not echo submitted input values.

## 13. Expected Deliverables

- FastAPI source code.
- Database models and migration files.
- Synthetic seed data.
- Integration tests.
- README documentation.
- Exported OpenAPI JSON file.
