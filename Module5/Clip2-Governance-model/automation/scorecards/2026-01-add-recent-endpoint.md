# Scorecard: add /tasks/recent endpoint

## Identifier

- **Date:** 2026-01-14
- **Workflow template used:** `automation/templates/add-endpoint.md`
- **Task in one sentence:** Add `GET /tasks/recent?days=N` returning
  tasks created in the last N days.

## Effort

| Metric | Baseline (hand-coded) | AI-assisted (Cursor) |
| --- | --- | --- |
| Minutes from start to merged PR | 45 | 18 |
| Files changed | 3 | 3 |
| Review minutes | 10 | 12 |

Baseline estimated from the prior priority-filter PR (similar shape and
test surface).

## Outcome

- **`pytest -q`:** all green, 19 passed
- **`python scripts/validate_project.py`:** OK
- **Manual review needed:** yes -- reviewer asked for one extra test
  covering `days=0`
- **Defects found post-merge:** 0

## Notes

Plan-mode produced the right scope on the first try. The agent put the
route in the wrong order on its first edit (caught by the route-order
test, fixed in one follow-up). Reviewer caught a missing edge case;
added in 4 minutes. Net win was the test-writing time -- the agent wrote
both happy and failure paths from the testing checklist Notepad with no
hand-holding.
