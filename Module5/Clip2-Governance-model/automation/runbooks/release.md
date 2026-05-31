# Runbook: release

The recurring steps to cut a release of the WorkflowOps Demo App. This
runbook is what an Agent run (or a human) should follow. Each step has a
single, observable success condition.

## Pre-flight

1. On `main`, working tree clean (`git status --porcelain` empty).
2. `python -m pytest -q` -- green.
3. `python scripts/validate_project.py` -- prints `OK - all checks passed`.

## Cut

1. Bump `version` in `pyproject.toml` and `app/__init__.py`.
2. Update the API description in `app/main.py` if user-visible behavior
   changed.
3. Use the `generate-docs` template to refresh README and any drifted
   `docs/*.md`.

## Release notes

1. Use the `@release-notes-format` Notepad as the structure.
2. Save the draft to `docs/release-notes/v<MAJOR>.<MINOR>.<PATCH>.md`.

## Tag and ship

1. Commit using the `@commits` rule format
   (`chore(release): v<MAJOR>.<MINOR>.<PATCH>`).
2. Tag the commit (`git tag v<MAJOR>.<MINOR>.<PATCH>`).
3. Push the branch and the tag.

## Post-flight

1. Confirm the tag appears in the remote.
2. Confirm CI is green on the tagged commit.
3. Close any structured issues fixed in this release.
