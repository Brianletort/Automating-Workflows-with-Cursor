# PR-style summary (the same task, run through the full stack)

The result the Module 5, Clip 2 demo converges on. Same goal as the
risky example, run through rules + notepads + templates + validation +
governance guide.

---

## Title

`feat(tasks): bulk-clear DELETE /tasks?status=done`

## Summary

Added a bulk-delete endpoint that removes every task at the given
status. Used by the dashboard to clear completed work in one call.
Followed `automation/templates/add-endpoint.md` with `@architecture` and
`@api-contract` as context, plus the `testing.mdc` rule for the new
test file.

## Files changed

- `app/services/tasks.py` (feature) -- added `delete_by_status(status)`.
- `app/routes/tasks.py` (feature) -- added `DELETE /tasks?status=done`
  route ordered after the `/tasks/summary` and `/{id}` routes.
- `tests/test_tasks_bulk_delete.py` (tests) -- happy path, empty result,
  invalid status (422).

## Validation

- `pytest -q` -- 24 passed
- `python scripts/validate_project.py` -- OK - all checks passed

## Review notes

- Route order matters; the new `DELETE /tasks` does NOT collide with
  `DELETE /tasks/{task_id}` because the bulk route requires the
  `?status=` query parameter to be present.
- We deliberately did not add a confirmation token; the dashboard owns
  the confirm-before-call interaction.

## Follow-ups

None.
