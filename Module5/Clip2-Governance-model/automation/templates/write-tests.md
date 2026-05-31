# Workflow template: write-tests

Use this template when the goal is to add or strengthen tests for an
existing behavior. The `@testing-checklist` Notepad is the bar.

## Inputs

- **Behavior under test:** `<one-sentence description>`
- **Files to read:** `<list>`
- **Files allowed to edit:** `tests/<test_file>.py` (only)
- **Context to reference:** `@architecture`, `@testing-checklist`,
  `@api-contract`

## Goal

Cover `<behavior under test>` with tests that satisfy every item in the
testing checklist.

## Constraints

- Only edit the test file listed.
- Reuse the `client` or `seeded_client` fixture from
  `tests/conftest.py`.
- No new dependencies.

## Commands

1. `pytest -q -k <slug>`
2. `pytest -q` to confirm full-suite green.

## Expected output

- New tests cover both happy path and at least one failure path.
- Naming follows the testing-checklist conventions.
- One-paragraph summary at the end.

## Review point

After the plan, approve before writing the tests.
