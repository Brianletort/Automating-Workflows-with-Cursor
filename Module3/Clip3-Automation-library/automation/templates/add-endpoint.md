# Workflow template: add-endpoint

Use this template to drive Cursor through adding a new endpoint end to
end: inspect, plan, edit, test, validate, summarize.

## Inputs (fill these in before running)

- **HTTP method:** `<GET | POST | PATCH | DELETE>`
- **Path:** `<e.g. /tasks/recent>`
- **Purpose, one sentence:** `<what does this endpoint do>`
- **Files allowed to edit:** `app/services/tasks.py`, `app/routes/tasks.py`,
  `tests/test_<slug>.py`
- **Context to reference:** `@architecture`, `@api-contract`,
  `@testing-checklist`

## Goal

Add `<METHOD> <PATH>` to the WorkflowOps Demo App.

## Constraints

- Define the new route in the correct order so dynamic segments do not
  shadow literal paths.
- Update only the files in `Files allowed to edit`.
- Follow the banner-comment style for new files.

## Commands

1. `pytest -q`
2. Hit the new endpoint with `curl` or browse `/docs` for sanity.

## Expected output

- All tests green.
- Route returns the documented payload.
- Agent ends with the standard one-paragraph summary
  (task / files changed / tests / follow-ups).

## Review point

After the plan, wait for explicit approval before editing.
