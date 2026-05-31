# Controls checklist

Mapping from "what went wrong in the risky PR summary" to "which control
would have caught it." Used in Module 5, Clip 1 to walk the example out
loud, and as a reference for the governance guide in Clip 2.

## Risks observed in `examples/risky-pr-summary.md`

| Risk | Where it shows up in the summary | Control that catches it |
| --- | --- | --- |
| Vague scope | Title is `fix stuff`; summary is two unhelpful sentences | Workflow template (`automation/templates/*`) requires a one-sentence goal |
| Unrelated file changes | 11 files touched for a task that should touch 3 | Rule `automation.mdc` forces a plan-before-edit gate with a named file list |
| Missing test execution | No `pytest` line in Validation | Rule `automation.mdc` requires `pytest -q` and a summary of results |
| No validation summary | Validation section reads "(none captured)" | Workflow template makes the Validation block required |
| Banned files touched | `.env.example` appears in the file list | Rule `automation.mdc` bans edits to `.env*` and `.cursor/rules/*` |
| Sensitive context exposure | Whole repo searched via implicit `@codebase` | Targeted prompt + glob-matched rules + Notepad references (see M4/C2) |
| No reviewer note | Notes section is "Looks good" | `prepare-pr.md` template requires a Review notes block |

## How each control lives in the project

- **Rules** -- `.cursor/rules/automation.mdc`, `.cursor/rules/testing.mdc`,
  `.cursor/rules/commits.mdc`
- **Notepads** -- `notepads/architecture.md`, `notepads/api-contract.md`,
  `notepads/testing-checklist.md`, `notepads/release-notes-format.md`
- **Templates** -- `automation/templates/*.md`
- **Validation** -- `scripts/validate_project.py`
- **Governance guide** -- `CURSOR_AUTOMATION_GUIDE.md`

## What the same task should look like with the controls applied

See `examples/clean-pr-summary.md` for the same workflow run through the
full stack: scoped goal, three files changed, `pytest` line, validation
verdict, reviewer note.
