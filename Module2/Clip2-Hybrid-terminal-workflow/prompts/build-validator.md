# Prompt: Build validate_project.py

Drive Cursor to generate a small validation script we will run in the
integrated terminal during Module 2, Clip 2.

## Goal

Generate `workflowops-demo-app/scripts/validate_project.py` that checks
the WorkflowOps Demo App is healthy and prints a clear OK/FAIL summary
the agent can read.

## Scope

- Write a single new file at `workflowops-demo-app/scripts/validate_project.py`.
- Do not modify any existing files.
- Do not run the script. Do not fix anything it would catch.

## Behavior

The script must perform these checks, in order, and print a one-line
verdict per check:

1. **Files exist** -- `app/main.py`, `app/routes/tasks.py`,
   `app/services/tasks.py`, `data/seed_tasks.json`, `tests/test_tasks_api.py`.
2. **README sections present** -- the project `README.md` must contain
   each of these section headings: `## Quick start`, `## Run the tests`,
   `## Layout`, `## Endpoints`.
3. **pytest** -- run `python -m pytest -q` and capture exit code.

At the end, print one of:

- `OK - all checks passed` (exit 0)
- `FAIL - <count> check(s) failed` (exit 1)

## Constraints

- Pure standard library plus `subprocess` for pytest. No new dependencies.
- Cross-platform paths via `pathlib`.
- Banner-comment style with numbered steps so the script is easy to talk
  through line by line.

## Success criteria

- Running `python scripts/validate_project.py` from inside
  `workflowops-demo-app/` produces a verdict line and exits 0 when
  everything is in order.
- When a check fails, the script prints which check failed and exits 1.

## Stop condition

Stop as soon as the script file has been written. Do not execute it,
do not modify `README.md`, and do not edit any application code. Run the validator in the terminal yourself and drive the fix-and-rerun loop.
