# Module 1, Clip 2: Using Agent mode for multi-step development tasks

Starts from the baseline WorkflowOps Demo App with no extra mutations applied.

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
- `reference/` -- recovery + expected-output reference state

