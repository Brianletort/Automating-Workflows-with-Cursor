# Scorecard template

Use one of these per completed Cursor workflow. Stored under
`automation/scorecards/` with a name like `YYYY-MM-<slug>.md`.

## Identifier

- **Date:** `<YYYY-MM-DD>`
- **Workflow template used:** `<path under automation/templates/>`
- **Task in one sentence:** `<what was the goal>`

## Effort

| Metric | Baseline (hand-coded) | AI-assisted (Cursor) |
| --- | --- | --- |
| Minutes from start to merged PR | `<minutes>` | `<minutes>` |
| Files changed | `<n>` | `<n>` |
| Review minutes | `<minutes>` | `<minutes>` |

`<one-line note: how the baseline was estimated -- prior PR, gut feel, etc.>`

## Outcome

- **`pytest -q`:** `<all green | n failed>`
- **`python scripts/validate_project.py`:** `<OK | FAIL>`
- **Manual review needed:** `<short note: yes / no / what>`
- **Defects found post-merge:** `<count, link to issue if any>`

## Notes

`<2-3 sentences -- what worked, what slowed the workflow down, what
would change next time. This is the field future-you reads when
deciding whether to rerun this template.>`
