# Prompt: Add /tasks/summary with Agent mode

Drive Cursor through a full inspect-plan-change-validate-summarize loop in
a single Agent session.

## Goal

Add a `GET /tasks/summary` endpoint to the WorkflowOps Demo App that returns
totals, completed counts, open counts, in_progress counts, and counts by
priority.

## Scope (the ONLY files this run may change)

1. `app/services/tasks.py`
2. `app/routes/tasks.py`
3. `tests/test_tasks_summary.py` (NEW file)

Do **not** touch any other files. Do not change `app/models/task.py`,
`app/models/__init__.py`, `app/store/memory.py`, `tests/conftest.py`, or
anything else.

## Implementation contract (non-negotiable)

- The new method on `TaskService` MUST be named exactly `summarize()`.
  Not `summarize_tasks`, not `get_summary`, not `task_summary`.
- The endpoint MUST return a plain Python `dict`. Do NOT introduce a new
  Pydantic model (no `TaskSummary` / `TaskStatusSummary` / etc.). We are
  intentionally keeping the contract flexible at this stage; a typed
  model can land later if we decide we need one.
- The new route MUST be declared BEFORE the existing `GET /tasks/{task_id}`
  route so FastAPI matches the literal `summary` path segment first
  instead of trying to parse "summary" as a UUID.
- The response dict MUST have exactly these keys at the top level:
  `total`, `completed`, `open`, `in_progress`, `by_priority`.
- `by_priority` MUST be a nested dict with keys `high`, `medium`, `low` --
  all three present even when the count is zero, so the client can render
  a stable table without defensive checks.
- The route handler may type-hint its return as `dict` or
  `dict[str, Any]`; do NOT use a `response_model=` argument on the route
  decorator.
- New files MUST use the existing banner-comment style: numbered steps,
  one concept per step, `####` banner lines around each step.

## Tests to add (exactly these three, in this order)

In the new file `tests/test_tasks_summary.py`, add:

1. `test_summary_is_all_zero_on_empty_store` -- GET against an empty store,
   asserts all top-level counts are 0 and `by_priority` is `{"high": 0,
   "medium": 0, "low": 0}`.
2. `test_summary_counts_created_tasks` -- POST three tasks with mixed
   status and priority, GET the summary, assert each count.
3. `test_summary_matches_seed_total` -- use the `seeded_client` fixture
   from `tests/conftest.py`, GET both `/tasks` and `/tasks/summary`,
   assert the summary `total` matches the listing length AND
   `completed + open + in_progress == total` AND
   `sum(by_priority.values()) == total`.

Reuse the `client` and `seeded_client` fixtures from `tests/conftest.py`.
Do NOT build a new `TestClient` in the test file.

## Validation commands to run before the summary

1. `pytest -q` -- must exit 0 with 11 tests passing.
2. (Optional) `curl http://localhost:8000/tasks/summary` -- returns the
   documented payload shape.

## Success criteria

- `pytest -q` is green with 11 tests passing.
- Files changed are exactly the three listed in Scope, no more, no fewer.

## Review point

After the plan, wait for me to type "approve" before editing.
After the tests pass, stop and summarize changed files.
