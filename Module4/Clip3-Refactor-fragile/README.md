# Module 4, Clip 3: Refactoring fragile workflows into reliable patterns

Starting state: baseline + with_summary + with_summary_and_priority.

## Quick start

```powershell
cd workflowops-demo-app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Then browse `http://localhost:8000/docs`.

## Run the tests

```powershell
cd workflowops-demo-app
pytest
```

## What this clip ships

- `workflowops-demo-app/` -- runnable app at the correct state for this clip
- `.env.local` -- non-secret demo defaults (PORT and SKIP_SEED only)
- `prompts/` -- scoped prompts to paste into Cursor as you follow along
- `.cursor/rules/` -- project-level rules (.mdc)
- `notepads/` -- source markdown for the Cursor Notepads paste-in step
- `automation/` -- team automation library: templates, runbooks, scorecards

