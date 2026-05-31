# Notepad: Testing checklist

Paste into Cursor's Notepads UI as `testing-checklist`. Reference with
`@testing-checklist` whenever you ask Cursor to add or review tests.

## Before merging any endpoint change

- [ ] Black-box test for the happy path (returns 2xx with the expected
      body).
- [ ] Test for the validation failure path (4xx where appropriate -- 422
      for bad payloads, 404 for missing ids).
- [ ] If the endpoint reads state, include both an empty-store case and a
      seeded-store case.
- [ ] Test names describe behavior, not endpoints
      (`test_summary_counts_created_tasks`, not `test_summary_endpoint`).
- [ ] Status codes referenced via `fastapi.status`, never integer
      literals.
- [ ] No new top-level imports of `TestClient` -- use the `client` or
      `seeded_client` fixture from `tests/conftest.py`.
- [ ] Test file opens with a banner comment that names the file and the
      slice of behavior it covers.

## Before merging any refactor

- [ ] Full `pytest -q` still green.
- [ ] No test was deleted to make a refactor pass. If behavior really
      changed, add new tests covering the new behavior in the same
      commit.

## Before merging a new model field

- [ ] Round-trip test that POSTs the new field and asserts it survives
      a subsequent GET.
- [ ] Verify Swagger UI at `/docs` shows the new field.
