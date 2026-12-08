# Data Model: Ticket Search and Filtering

This feature does not introduce or persist new entities. It filters existing
ticket records.

## Ticket

An existing support ticket.

| Field | Existing definition | Feature use |
|---|---|---|
| `Ticket.title` | Required string, maximum 200 characters at persistence; ticket creation schema allows 3–200 characters | Case-insensitive substring match against an optional trimmed keyword. The query keyword is limited to 100 characters by the feature specification. |
| `Ticket.status` | Required value: `open`, `in_progress`, or `closed` | Optional exact-match filter; other supplied values are rejected. |
| `Ticket.user_id` | Required foreign key to the owning user | Restricts employee results to their own tickets; agent results are not owner-restricted. |

## User

An existing authenticated account.

| Field | Existing definition | Feature use |
|---|---|---|
| `User.id` | Existing user primary key | Identity used to scope employee ticket results. |
| `User.role` | `employee` or `agent` | Employees see only their own tickets; agents see all matching tickets. |

## Search Request Constraints

- `keyword` is optional. It is trimmed before matching; a blank value is
  equivalent to omission. A non-blank trimmed keyword may contain at most 100
  characters.
- `status` is optional and, when provided, must be one of `open`,
  `in_progress`, or `closed`.
- When both inputs are present, matching is conjunctive.
- Existing priority and pagination inputs remain unchanged.

## Persistence and Migration

No fields, relationships, or constraints are added or changed. No database
migration is required.
