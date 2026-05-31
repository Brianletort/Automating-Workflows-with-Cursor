# Workflow template: generate-docs

Use this template when the goal is to refresh documentation that has
drifted from the code.

## Inputs

- **What changed:** `<one-line summary of the code change>`
- **Files to read:** `<source files involved>`
- **Files allowed to edit:** `README.md`, `docs/*.md`,
  `app/main.py` (description field only)
- **Context to reference:** `@architecture`, `@api-contract`,
  `@release-notes-format`

## Goal

Bring docs back in sync with the current behavior.

## Constraints

- No code changes outside the `description=` argument of `FastAPI(...)`.
- Update the API contract Notepad if the public surface changed.
- Use sentence case for new headings; keep existing headings as-is.

## Commands

1. `python scripts/validate_project.py` -- confirms README sections still
   pass the contract checker.
2. Visit `/docs` to confirm the FastAPI description renders cleanly.

## Expected output

- README, docs/*, and the API description reflect the current behavior.
- No example payloads are stale.
- One-paragraph summary listing changed files.

## Review point

After the plan, approve before editing the doc files.
