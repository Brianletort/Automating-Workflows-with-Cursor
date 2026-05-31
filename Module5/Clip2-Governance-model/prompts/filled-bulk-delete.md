# Workflow template: add-endpoint (filled for DELETE /tasks?status=done)

Paste this whole file into the Agent panel during Module 5, Clip 2,
Scene 4. It is `automation/templates/add-endpoint.md` with the four
inputs filled in for the final demo task.

## Inputs

- **HTTP method:** `DELETE`
- **Path:** `/tasks` (with required `?status=` query parameter)
- **Purpose, one sentence:** Bulk-clear every task at the given status
  in one call -- used by the dashboard to wipe completed work without
  iterating client-side.
- **Files allowed to edit:** `app/services/tasks.py`,
  `app/routes/tasks.py`, `tests/test_tasks_bulk_delete.py`
- **Context to reference:** `@architecture`, `@api-contract`,
  `@testing-checklist`

## Goal

Add `DELETE /tasks?status=<status>` to the WorkflowOps Demo App. The
endpoint removes every task at the given `status` and returns a JSON
body:

```json
{ "deleted": <int> }
```

The `status` query parameter is required and typed as the existing
`Status` enum, so FastAPI returns 422 automatically for invalid values.

## Constraints

- Define the bulk-delete `DELETE /tasks` route in the correct order so
  it does not collide with the existing `DELETE /tasks/{task_id}`. The
  bulk route requires `?status=` to be present; the per-task route uses
  a path segment.
- Update only the files in `Files allowed to edit`. Do not touch the
  models, the store, the existing `/summary`, `/recent`, or priority
  filter code.
- Follow the banner-comment numbered-step style used elsewhere for the
  new test file.

## Commands

1. `pytest -q`
2. `python scripts/validate_project.py`

## Expected output

- All tests green.
- `python scripts/validate_project.py` prints `OK - all checks passed`.
- The endpoint returns `{"deleted": N}` for valid status, 422 for
  invalid.
- Agent ends with the one-paragraph summary required by
  `automation.mdc` (task / files changed / tests / follow-ups).

## Review point

After the plan, wait for explicit approval before editing.

## After the workflow

When the workflow finishes, paste `prompts/filled-prepare-pr-bulk.md`
into the same chat to produce the PR-style summary that ends the
course.
