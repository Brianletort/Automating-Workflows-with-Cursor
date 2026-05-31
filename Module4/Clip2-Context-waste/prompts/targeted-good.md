# Prompt: targeted (same intent, much tighter)

Used in Module 4, Clip 2 as the "after" prompt for the context-waste
comparison. Same intent as `broad-bad.md` but uses explicit file
references plus the team's `architecture` Notepad. The automation rule
fires automatically because of its glob.

---

Add a single-line `created_at` filter helper to the task service that
returns tasks created on or after a given ISO date.

Files in scope: `@app/services/tasks.py`, `@app/routes/tasks.py`,
`@tests/test_tasks_api.py`.

Use the conventions in `@architecture` (Notepad).

Plan first. After approval, edit only the three files above, add one
test, run `pytest -q`, and summarize changed files.
