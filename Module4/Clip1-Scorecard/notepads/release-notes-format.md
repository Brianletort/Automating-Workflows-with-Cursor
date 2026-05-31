# Notepad: Release notes format

Paste into Cursor's Notepads UI as `release-notes-format`. Reference with
`@release-notes-format` when asking Cursor to draft notes for a tagged
release.

## Format

```
# v<MAJOR>.<MINOR>.<PATCH> -- <YYYY-MM-DD>

## Highlights

- One sentence per user-visible change. Lead with the verb.

## New

- `<feat>` description of the new behavior. Link the workflow template
  used to deliver it.

## Fixed

- `<fix>` description of the bug and the user-visible symptom.

## Changed

- `<refactor>` or `<chore>` items only when they meaningfully alter
  behavior or operating procedure.

## Validation

- `pytest -q` -- N passed
- `python scripts/validate_project.py` -- OK

## Migration notes

- Only when required. Omit the section if nothing migrates.
```

## Rules

- Use sentence case for headings.
- Group changes by audience (highlights for everyone, then new / fixed /
  changed for the engineering audience).
- Every bullet starts with a verb (`Added`, `Fixed`, `Removed`).
- Reference the commit type prefix in parentheses where helpful: `(feat)`,
  `(fix)`.
- Include the validation block so the audit trail is right in the
  release notes.
