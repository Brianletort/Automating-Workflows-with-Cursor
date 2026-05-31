# API contract

Source-of-truth API contract. The filesystem MCP server in Module 2
exposes this file read-only to Cursor.

## Endpoints

| Method | Path | Body | Response |
| --- | --- | --- | --- |
| GET | `/healthz` | -- | `{"status": "ok"}` |
| GET | `/tasks` | -- | `Task[]` |
| GET | `/tasks/summary` | -- | `Summary` |
| GET | `/tasks/{id}` | -- | `Task` (404 if missing) |
| POST | `/tasks` | `TaskCreate` | `Task` (201) |
| PATCH | `/tasks/{id}` | `TaskUpdate` | `Task` |
| DELETE | `/tasks/{id}` | -- | 204 |

## Task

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

## Conventions

- All ids are UUID v4.
- Timestamps are UTC, ISO-8601, ending in `Z`.
- Enums are lowercase strings.
