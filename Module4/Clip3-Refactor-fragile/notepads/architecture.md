# Notepad: Architecture overview

Source of truth for "where things live" in the WorkflowOps Demo App.
Paste this into Cursor's Notepads UI as `architecture` so it can be
referenced with `@architecture` from any chat or Agent session.

## Shape

```
HTTP request
     |
     v
app/routes/tasks.py     (only HTTP concerns: parse, validate, return)
     |
     v
app/services/tasks.py   (business logic; no HTTP, no I/O details)
     |
     v
app/store/memory.py     (in-memory dict; swap-in target for SQL later)
```

## Rules of the road

- **Routes never call the store directly.** They depend on
  `TaskService` (built per-request via `get_task_service`).
- **Services never touch HTTP types.** They take and return models from
  `app/models/`, never `Request` or `Response`.
- **The store is the only stateful component.** Tests swap it out via
  `app.dependency_overrides[get_store]` in `tests/conftest.py`.
- **Lifespan handles seeding.** `app/main.py` defines a `lifespan` async
  context manager that calls `get_store().seed_from_file()` at startup.

## File guide

| File | What it owns |
| --- | --- |
| `app/main.py` | FastAPI app, lifespan handler, /healthz |
| `app/routes/tasks.py` | All /tasks/* endpoints |
| `app/services/tasks.py` | Task CRUD, summarize(), priority filter |
| `app/models/task.py` | `Task`, `TaskCreate`, `TaskUpdate`, enums |
| `app/store/memory.py` | `MemoryTaskStore`, `get_store()` dependency |
| `data/seed_tasks.json` | ~12 sample tasks loaded on startup |
| `tests/conftest.py` | `client` and `seeded_client` fixtures |
| `tests/test_tasks_api.py` | Black-box tests over the public API |
