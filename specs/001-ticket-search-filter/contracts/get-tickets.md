# Ticket List Search Contract

## Purpose

Extend the existing authenticated ticket listing with optional title keyword
search and status filtering. Keep current priority filtering, pagination,
response fields, and authentication requirements.

## Request

The existing ticket-list operation accepts these query parameters:

| Parameter | Optional | Validation and behavior |
|---|---:|---|
| `keyword` | Yes | Trim whitespace. A blank value means no keyword filter. Match the literal keyword as a case-insensitive substring of the ticket title. A trimmed value longer than 100 characters is invalid. |
| `status` | Yes | Must be `open`, `in_progress`, or `closed`; filters by exact status. |
| `priority` | Yes | Existing priority filter remains unchanged. |
| `skip` | Yes | Existing non-negative pagination offset remains unchanged. |
| `limit` | Yes | Existing pagination limit remains unchanged. |

When multiple filters are supplied, a returned ticket must satisfy every supplied
filter. Existing defaults apply when pagination values are omitted.

## Authentication and Authorization

- A valid bearer token is required.
- Employees may receive only tickets they own.
- Agents may receive all tickets matching the filters.
- The role-scoped ticket set is filtered and paginated without exposing tickets
  outside the caller's permitted scope.

## Response

Successful requests return the existing list of ticket representations with
unchanged fields. No matches return an empty list.

## Errors

| Condition | HTTP status | Behavior |
|---|---:|---|
| Missing, invalid, or expired credentials | 401 | Reject the request without search results. |
| Unsupported status | 422 | Return the existing request-validation error format. |
| Trimmed keyword exceeds 100 characters | 422 | Return the existing request-validation error format. |
