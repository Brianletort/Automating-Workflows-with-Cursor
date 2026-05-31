# Workflow template: triage-bug

Use this template when the goal is to take a reported bug from a vague
description to a reproducible failing test plus a known fix scope.

## Inputs

- **Reported symptom:** `<exact wording from the reporter>`
- **Environment / version:** `<git sha or release tag if known>`
- **Files to read:** all of `app/` plus `tests/`
- **Files allowed to edit (this run):** none -- triage only

## Goal

Produce three artifacts, no edits:

1. A reproduction recipe (commands plus expected vs actual output).
2. A failing pytest case demonstrating the bug, written but **not
   committed**.
3. A scoped follow-up template (`add-endpoint`, `write-tests`, or a
   new one) that the fix would use.

## Constraints

- No code edits in this run.
- The proposed failing test stays in the Agent output -- do not write it
  to disk yet.
- Identify the smallest file set the fix would touch.

## Commands

1. Reproduce locally if possible (`pytest -q -k <closest existing test>`).
2. No other commands.

## Expected output

A short triage report with the three artifacts above and a one-line
suggested next workflow template.

## Review point

End here. Wait for me to choose whether to schedule the follow-up
template run.
