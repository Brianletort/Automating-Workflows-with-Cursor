# Prompt: Inspect and plan the /tasks/summary endpoint

Use this prompt to drive a **read-only** Cursor Agent run that produces a
written plan and makes no edits. The point is to show the inspect-plan-change-
validate-summarize loop with the safety rail of stopping after step two.

## Scope

- Read these files: `@app/routes/tasks.py`, `@app/services/tasks.py`,
  `@app/models/task.py`.
- Confirm where a new `GET /tasks/summary` endpoint would live.

## Constraints

- **Do not edit any files in this session.**
- Do not run any commands.
- Plan only.

## Implementation contract (the plan MUST respect these choices)

- The new method on `TaskService` MUST be named exactly `summarize()`.
  Do not name it `summarize_tasks`, `get_summary`, `task_summary`, or anything else.
- The endpoint MUST return a plain Python `dict`. Do NOT introduce a new
  Pydantic model (no `TaskSummary` / `TaskStatusSummary` / etc.). We are
  keeping the contract flexible at this stage; a typed model can land later
  if we ever need it.
- The plan MUST change exactly three files, no more, no fewer:
  1. `app/services/tasks.py` -- add the `summarize()` method.
  2. `app/routes/tasks.py` -- add `GET /tasks/summary` declared BEFORE
     `GET /tasks/{task_id}` so FastAPI matches the literal "summary"
     segment before the UUID path parameter.
  3. `tests/test_tasks_summary.py` (NEW file) -- three tests:
     empty-store-returns-zeros, counts-reflect-created-tasks, and
     seeded-summary-matches-list-length.
- Do NOT propose changes to `app/models/task.py`, `app/models/__init__.py`,
  `app/store/memory.py`, `tests/conftest.py`, or any other file.

## Success criteria

A plan that contains:

1. The three-file list above, with one sentence per file describing what to add.
2. The shape of the JSON response with these exact keys:
   `total`, `completed`, `open`, `in_progress`, and a nested `by_priority`
   dict with keys `high`, `medium`, `low` (all three priority keys always
   present even when the count is zero).
3. The three tests above, named by behavior.
4. Two risks called out: route ordering, and the explicit decision to return
   a dict instead of a Pydantic model.

## Review point

Stop after the plan. Wait for me to type "approve" before going further.
