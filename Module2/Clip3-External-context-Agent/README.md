# Module 2, Clip 3: Using external context in an Agent workflow

Starting state: baseline + with_summary.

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
- `.issues/` -- structured issue file used as workflow input
- `reference/` -- recovery + expected-output reference state

