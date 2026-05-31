# Notepad: API contract

The public HTTP surface of the WorkflowOps Demo App. Paste this into
Cursor's Notepads UI as `api-contract` so it can be referenced with
`@api-contract`.

## Resources

### Task

```json
{
  "id": "uuid",
  "title": "string",
  "description": "string | null",
  "priority": "high | medium | low",
  "status": "open | in_progress | done",
  "created_at": "iso-8601 timestamp"
}
```

## Endpoints

| Method | Path | Body | Response | Notes |
| --- | --- | --- | --- | --- |
| GET | `/healthz` | -- | `{"status": "ok"}` | Liveness probe |
| GET | `/tasks` | -- | `Task[]` | Supports `?priority=high|medium|low` |
| GET | `/tasks/summary` | -- | `Summary` | Counts; see below |
| GET | `/tasks/{id}` | -- | `Task` | 404 if not found |
| POST | `/tasks` | `TaskCreate` | `Task` (201) | id, created_at server-assigned |
| PATCH | `/tasks/{id}` | `TaskUpdate` | `Task` | Only fields sent are updated |
| DELETE | `/tasks/{id}` | -- | -- (204) | 404 if not found |

## Summary response shape

```json
{
  "total": 12,
  "completed": 3,
  "open": 5,
  "in_progress": 4,
  "by_priority": { "high": 4, "medium": 5, "low": 3 }
}
```

`by_priority` always includes all three priority levels, even when the
count is zero. Clients can render a stable table without defensive
checks.

## Errors

- `404` -- task id not found
- `422` -- invalid payload (Pydantic) or invalid query value (e.g.
  `?priority=urgent`)

## Conventions

- All ids are UUID v4.
- Timestamps are UTC, ISO-8601, ending in `Z`.
- Enums are lowercase strings, never uppercase.
