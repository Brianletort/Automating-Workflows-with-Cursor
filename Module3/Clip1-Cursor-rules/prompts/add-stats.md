# Prompt: Add GET /tasks/stats

Paste this into the Agent panel during Module 3, Clip 1, Scene 3.
The point of this prompt is to demonstrate the three `.cursor/rules/*.mdc`
files firing on a small, focused task -- not to add a lot of new
behavior.

## Goal

Add `GET /tasks/stats` to the WorkflowOps Demo App. It returns a JSON
object containing just the total count of tasks:

```json
{ "total": <int> }
```

## Scope

- `app/services/tasks.py` -- add a small `count()` method that returns
  the number of tasks in the store.
- `app/routes/tasks.py` -- add `GET /tasks/stats`. Register it BEFORE
  the `/{task_id}` route so the literal path is matched first. Mirror
  the existing `/tasks/summary` registration as the precedent.
- `tests/test_tasks_stats.py` -- new file. Cover the empty-store case
  and the seeded-store case. Reuse the `client` and `seeded_client`
  fixtures from `tests/conftest.py`. Do not build your own `TestClient`.

Out of scope: anything else. No new model, no change to the store, no
edits to `/tasks/summary` or the priority filter.

## Validation

- `pytest -q` must pass.
- End with the one-paragraph summary that `automation.mdc` requires
  (task, files changed, tests, follow-ups).

## Stop condition

After the summary, stop. Do not commit, do not push, do not edit any
file outside the three listed above.
