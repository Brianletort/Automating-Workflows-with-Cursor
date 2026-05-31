# Workflow template: add-summary-endpoint (refactored from fragile)

Result of Module 4, Clip 3: the fragile prompt
"Refactor the task service to be cleaner. Add tests. Make sure
everything still works." reshaped into the reliable-workflow template.

## Inputs

- **Inputs:** none -- behavior is fixed.
- **Context to reference:** `@architecture`, `@api-contract`,
  `@testing-checklist`, project rule `automation.mdc`,
  glob-matched rule `testing.mdc`.

## Goal

Add a `GET /tasks/summary` endpoint that returns totals, completed
counts, open counts, in_progress counts, and counts by priority.

## Scope

- Files allowed to read: `app/routes/tasks.py`, `app/services/tasks.py`,
  `app/models/task.py`, `app/store/memory.py`, `tests/conftest.py`.
- Files allowed to edit: `app/services/tasks.py`, `app/routes/tasks.py`,
  `tests/test_tasks_summary.py` (new file).
- Files explicitly out of scope: everything else.

## Constraints

- Define the new route BEFORE `/tasks/{task_id}` so FastAPI does not
  parse "summary" as a UUID.
- `summarize()` returns a plain dict; do not introduce a new Pydantic
  model in this run.
- `by_priority` includes all three priority levels even when count is 0.
- Banner-comment style for new files.

## Commands

1. `pytest -q` -- all green, including the new three summary tests.
2. `curl http://localhost:8000/tasks/summary` -- returns the documented
   payload shape.

## Expected output

- Three files changed (one added).
- `pytest -q` reports the new tests passing.
- One-paragraph summary at the end naming each changed file.

## Review point

After the plan, wait for explicit approval before editing.
