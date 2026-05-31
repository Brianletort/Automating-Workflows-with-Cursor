# Workflow template: prepare-pr (filled for the bulk-delete run)

Paste this whole file into the Agent panel during Module 5, Clip 2,
right after the bulk-delete add-endpoint workflow finishes. Stay in the
same Agent chat so the previous context is preserved.

## Inputs

- **Workflow template used:** `automation/templates/add-endpoint.md`
- **Files changed in this run:** `app/services/tasks.py`,
  `app/routes/tasks.py`, `tests/test_tasks_bulk_delete.py`
- **Validation commands run:** `pytest -q`,
  `python scripts/validate_project.py`

## Goal

Produce a PR summary that contains:

1. **Title** -- Conventional Commits form, max 72 chars.
2. **Summary** -- two or three sentences describing what changed and
   why, referencing `automation/templates/add-endpoint.md` and the
   Notepads used.
3. **Files changed** -- bullet list grouped by intent (feature, tests,
   docs).
4. **Validation** -- one bullet per command, with the result.
5. **Review notes** -- name the route-order risk between
   `DELETE /tasks?status=` and `DELETE /tasks/{task_id}` and any other
   reviewer-worthy detail.
6. **Follow-ups** -- explicit `none` if there are none.

## Constraints

- Do not commit, push, or create a PR. Output only.
- Reference the workflow template used.
- Reference the `@commits` rule for title format.

## Expected output

A markdown block matching the structure above, suitable to paste into a
PR description. Should resemble `examples/clean-pr-summary.md`.

## Review point

After the summary, stop. The human owns the merge.
