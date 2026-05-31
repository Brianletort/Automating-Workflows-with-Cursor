# Workflow template: add-endpoint (filled for /tasks/recent)

Paste this whole file into the Agent panel during Module 3, Clip 3,
Scene 3. It is `automation/templates/add-endpoint.md` with the four
inputs filled in.

## Inputs

- **HTTP method:** `GET`
- **Path:** `/tasks/recent`
- **Purpose, one sentence:** Return tasks created in the last `days`
  days (default 7) so the dashboard can show a recent-activity panel.
- **Files allowed to edit:** `app/services/tasks.py`,
  `app/routes/tasks.py`, `tests/test_tasks_recent.py`
- **Context to reference:** `@architecture`, `@api-contract`,
  `@testing-checklist`

## Goal

Add `GET /tasks/recent?days=N` to the WorkflowOps Demo App. The endpoint
returns every task whose `created_at` is within the last `days` days,
where `days` is an integer query parameter (default `7`, minimum `1`).
Invalid values (zero, negative, non-integer) should return HTTP 422.

## Constraints

- Define `/tasks/recent` BEFORE `/{task_id}` in `app/routes/tasks.py`
  so the literal path is matched first. Mirror the existing
  `/tasks/summary` registration as the precedent.
- Update only the files in `Files allowed to edit`.
- Follow the banner-comment numbered-step style used elsewhere in the
  codebase for the new file.

## Commands

1. `pytest -q`
2. `curl "http://localhost:8000/tasks/recent?days=7"` for sanity.

## Expected output

- All tests green.
- `GET /tasks/recent?days=N` returns the documented payload.
- Agent ends with the standard one-paragraph summary
  (task, files changed, tests, follow-ups).

## Review point

After the plan, wait for explicit approval before editing.
