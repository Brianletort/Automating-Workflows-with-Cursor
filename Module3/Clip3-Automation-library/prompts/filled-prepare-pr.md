# Workflow template: prepare-pr (filled for the /tasks/recent run)

Paste this whole file into the Agent panel during Module 3, Clip 3,
Scene 4, right after the add-endpoint workflow finishes.

## Inputs

- **Workflow template used:** `automation/templates/add-endpoint.md`
- **Files changed in this run:** `app/services/tasks.py`,
  `app/routes/tasks.py`, `tests/test_tasks_recent.py`
- **Validation commands run:** `pytest -q`,
  `curl "http://localhost:8000/tasks/recent?days=7"`

## Goal

Produce a PR summary that contains:

1. **Title** -- Conventional Commits form, max 72 chars.
2. **Summary** -- two or three sentences describing what changed and
   why.
3. **Files changed** -- bullet list grouped by intent (feature, tests,
   docs).
4. **Validation** -- one bullet per command, with the result.
5. **Review notes** -- anything a reviewer should look at twice
   (route-order risk, etc.).
6. **Follow-ups** -- explicit `none` if there are none.

## Constraints

- Do not commit, push, or create a PR. Output only.
- Reference the workflow template used.
- Reference the `@commits` rule for title format.

## Expected output

A markdown block matching the structure above, suitable to paste into a
PR description.

## Review point

After the summary, stop. The human owns the merge.
