# Workflow template: prepare-pr

Use this template at the end of a workflow to produce a clean PR-style
summary the team can review.

## Inputs

- **Workflow template used:** `<path to the template from this run>`
- **Files changed in this run:** `<comma list>`
- **Validation commands run:** `<list>`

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
