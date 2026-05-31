# Prompt: Add a created_at filter helper

Paste this into the Agent panel during Module 3, Clip 2, Scene 4.
The point of this prompt is to show how `@architecture` (the Notepad)
constrains where new code lands.

## Goal

Add a helper that filters tasks by a `created_at` cutoff. Given a list
of tasks and a `datetime`, return only the tasks created on or after
that timestamp.

## Scope

- `app/services/tasks.py` -- add a small, private helper, for example
  `_filter_by_created_after(tasks, cutoff)`. Per `@architecture`, this
  belongs in the service layer, not in the route, not in the store.

Out of scope:

- No new endpoint.
- No new tests.
- No change to the route file, the store, or any model.

## Validation

- `pytest -q` must still pass (existing tests only).

## Stop condition

After the helper is added, stop. Do not add an endpoint, do not add
tests, do not touch any other file. End with the one-paragraph summary
that `automation.mdc` requires.
