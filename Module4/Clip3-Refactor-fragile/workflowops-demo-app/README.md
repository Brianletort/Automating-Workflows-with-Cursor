# WorkflowOps Demo App

A tiny task-management service used as the on-screen target for every demo
in *Automating Workflows with Cursor*. It is intentionally small enough to
talk through line by line in a single clip, but structured the same way a
real codebase is: separate routes, services, models, and store layers.

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Then browse to `http://localhost:8000/docs` for the auto-generated Swagger
UI, or `http://localhost:8000/healthz` for a liveness probe.

## Run the tests

```powershell
pytest
```

All tests live under `tests/` and use FastAPI's `TestClient` against a
per-test in-memory store, so the suite finishes in well under a second.

## Layout

```
app/
  main.py         FastAPI entry point; mounts routers and seeds the store
  routes/tasks.py public /tasks endpoints
  services/tasks.py thin business-logic layer
  models/task.py  Pydantic Task model + Priority and Status enums
  store/memory.py in-memory task store seeded from data/seed_tasks.json
tests/
  test_tasks_api.py black-box tests over the public API
data/
  seed_tasks.json  ~12 realistic sample tasks
```

## Endpoints

Baseline:

- `GET /healthz`
- `GET /tasks`
- `GET /tasks/{id}`
- `POST /tasks`
- `PATCH /tasks/{id}`
- `DELETE /tasks/{id}`

Endpoints added during later clips:

- `GET /tasks/summary` (added live in Module 1, Clip 2)
- `GET /tasks?priority=high|medium|low` filter (added live in Module 2, Clip 3)

## Environment

The demos do not need any external API keys. See `.env.example` for the
optional `PORT` and `SKIP_SEED` knobs. The `.env.local` file at the project
root is for Cursor's own configuration, not for the app.
