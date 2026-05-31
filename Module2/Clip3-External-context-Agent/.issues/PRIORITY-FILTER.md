# Issue: add ?priority= filter to GET /tasks

## Type

`feat`

## Summary

The dashboard needs to show only high-priority tasks without pulling the
whole list and filtering client-side. Add an optional `priority` query
parameter to `GET /tasks` so callers can ask for a single priority level.

## Acceptance criteria

- `GET /tasks` (no params) -- returns every task, same behavior as today.
- `GET /tasks?priority=high` -- returns only tasks with priority `high`.
- `GET /tasks?priority=medium` -- returns only tasks with priority `medium`.
- `GET /tasks?priority=low` -- returns only tasks with priority `low`.
- `GET /tasks?priority=urgent` -- responds with HTTP 422 (invalid value).

## Files in scope

- `app/routes/tasks.py` -- add the optional query parameter.
- `app/services/tasks.py` -- update `list_tasks` to accept an optional
  priority and filter in memory.
- `tests/test_tasks_priority.py` -- new file. Cover happy path, empty
  result, and invalid value.

Out of scope: changes to `app/store/memory.py` or `app/models/task.py`.

## Non-goals

- No new database, no new persistence story.
- No combined filtering (priority + status); that lands in a follow-up.

## Validation

- `pytest -q` -- green, including the new file.
- `curl "http://localhost:8000/tasks?priority=high"` -- returns only
  high-priority tasks.

## Workflow

This issue file is the prompt, the template, and the test plan in one.
Follow these steps in order:

1. Update `app/services/tasks.py` so `list_tasks` accepts an optional
   `priority` argument and filters in memory when it is provided.
2. Update `app/routes/tasks.py` so `GET /tasks` exposes `priority` as an
   optional query parameter typed as the existing `Priority` enum
   (FastAPI returns 422 automatically for invalid enum values).
3. Add `tests/test_tasks_priority.py` covering the four happy-path cases
   and the invalid-value case from the acceptance criteria.
4. Run `pytest -q` and confirm green before stopping.

Do not modify any file outside the three named above. Do not edit the
existing summary endpoint, models, or store.
