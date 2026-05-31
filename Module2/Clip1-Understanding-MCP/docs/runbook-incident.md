# Runbook: incident response

If the WorkflowOps Demo App goes red.

## Triage

1. Hit `/healthz`. If it does not return 200, the process is dead -- jump
   to **Restart** below.
2. If `/healthz` is green but `/tasks` errors, the route layer is up but
   the service or store is failing. Capture stderr.

## Restart

```powershell
# kill any stale uvicorn
Get-Process python | Where-Object { $_.MainWindowTitle -eq "" } | ForEach-Object {
    if (Get-NetTCPConnection -OwningProcess $_.Id -LocalPort 8000 -ErrorAction SilentlyContinue) {
        Stop-Process -Id $_.Id -Force
    }
}
uvicorn app.main:app --reload --port 8000
```

## Validate

```powershell
python scripts/validate_project.py
```

The verdict line must read `OK - all checks passed`.

## Communicate

Post in the team channel using this template:

> **Status:** investigating | resolved
> **Symptom:** `<short description>`
> **Impact:** `<who saw what>`
> **Next check:** `<HH:MM>`
> **Owner:** `<name>`

## Post-incident

Open a triage workflow using `automation/templates/triage-bug.md` with
the reproduction recipe. Do not close the incident channel until the
follow-up template has been scheduled.
