# Reference: expected plan output (Module 1, Clip 1)

Cursor's exact wording will vary every run. This file captures the shape
of the plan we expect, so you can compare it against what Cursor produces.
The prompt (`prompts/inspect-and-plan.md`) locks the implementation
contract, so Cursor's plan should hit each of these points without
proposing a Pydantic model or touching a fourth file.

## Files to change (exactly three)

1. `app/services/tasks.py` -- add a method named exactly `summarize()` on
   `TaskService` that returns totals, completed, open, in_progress, and
   counts by priority. Plain Python dict; no new Pydantic model.
2. `app/routes/tasks.py` -- add `GET /tasks/summary` declared BEFORE the
   `GET /tasks/{task_id}` route so FastAPI does not try to parse "summary"
   as a UUID. Do not pass `response_model=` on the decorator.
3. `tests/test_tasks_summary.py` -- new file with three tests:
   - `test_summary_is_all_zero_on_empty_store`
   - `test_summary_counts_created_tasks`
   - `test_summary_matches_seed_total`

## Files explicitly out of scope

`app/models/task.py`, `app/models/__init__.py`, `app/store/memory.py`,
`tests/conftest.py`, and any other file. If the plan touches any of
these, reject it and re-prompt.

## Response shape (exact keys)

```json
{
  "total": 12,
  "completed": 3,
  "open": 5,
  "in_progress": 4,
  "by_priority": { "high": 4, "medium": 5, "low": 3 }
}
```

All three priority keys (`high`, `medium`, `low`) are always present even
when the count is zero, so consumers can render a stable table without
defensive checks.

## Risks the plan should call out

1. **Route order.** `/tasks/{task_id}` already exists. If `/summary` is
   declared after it, FastAPI tries to parse the literal string "summary"
   as a UUID and returns 422. The new route must be declared above it.
2. **Response model decision (locked).** We are intentionally returning a
   dict, not a `TaskSummary` Pydantic model. This keeps the endpoint
   flexible for the rest of the course; a typed model can land later if
   we decide we need one. If the plan proposes adding a Pydantic model,
   that is out of contract and should be rejected.

## Next step

Wait for "approve" before editing any files.
