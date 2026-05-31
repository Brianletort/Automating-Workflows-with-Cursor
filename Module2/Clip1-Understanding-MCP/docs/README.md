# WorkflowOps docs

The filesystem MCP server in Module 2, Clip 1 is pointed at this folder.
Its job is to give Cursor read-only access to the team's project docs
without exposing the rest of the repo.

## What lives here

- `architecture.md` -- the layered shape of the app (also lives in the
  Architecture Notepad)
- `api-contract.md` -- the public HTTP surface (also lives in the API
  Contract Notepad)
- `runbook-incident.md` -- what to do when the service goes red

These are the **source-of-truth** copies the MCP serves. The Notepad
copies are deliberate duplicates so individual chats can reference them
with `@` even when MCP is not configured.
