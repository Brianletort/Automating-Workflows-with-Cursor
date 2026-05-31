# CURSOR_AUTOMATION_GUIDE.md

How this team uses Cursor on the WorkflowOps Demo App. Short, opinionated,
reviewable. Lives at the project root. Updated quarterly or whenever the
rules / Notepads / templates change shape.

## Approved use cases

Cursor's Agent is approved for the following workflows:

- **Add an endpoint** (`automation/templates/add-endpoint.md`)
- **Write or strengthen tests** (`automation/templates/write-tests.md`)
- **Refresh documentation** (`automation/templates/generate-docs.md`)
- **Triage a bug** (`automation/templates/triage-bug.md`)
- **Prepare a PR summary** (`automation/templates/prepare-pr.md`)

Any workflow not on this list either needs an approved template or
should be driven by hand.

## Restricted use cases

Do not use Cursor Agent for:

- Production-deploy actions (tagging releases, pushing to remotes,
  rotating tokens). Use the documented runbook instead.
- Any change to `.env*` files. The example file is the contract.
- Any change to `.cursor/rules/*.mdc` unless the task is explicitly to
  update a rule (in which case the diff goes through the same review
  process as code).
- Bulk codebase rewrites (`@codebase` plus "improve everything"). Always
  scope to a named file set.

## Required workflow steps

Every Cursor Agent session for an approved workflow must:

1. Plan before edits. (`automation.mdc` enforces this.)
2. Stay within the named file list.
3. Run `pytest -q` and report the result.
4. Produce a one-paragraph summary at the end (task / files / tests /
   follow-ups).
5. End with `automation/templates/prepare-pr.md` when the outcome is a
   PR.

## Review requirements

- Cursor-driven PRs follow the same review process as hand-written PRs.
  The reviewer reads the diff, not the summary.
- The PR description must include the workflow template used and the
  validation block.
- Risky changes (auth, data shape, deployment) require a second
  reviewer.

## Lifecycle management

| Asset | Lives at | Owner | Review cadence |
| --- | --- | --- | --- |
| Rules (`*.mdc`) | `.cursor/rules/` | Tech lead | Quarterly |
| Notepads | `notepads/*.md` (source) + Cursor profile (live) | Each owner per Notepad | Quarterly |
| Workflow templates | `automation/templates/` | Tech lead | Quarterly |
| Scorecards | `automation/scorecards/` | Author of the workflow | Per release |
| This guide | project root | Tech lead | Quarterly + on rule changes |

Deprecate any asset that no longer matches the codebase. Drift detection
runs as part of the quarterly review.

## How to propose a change

1. Open a PR against the asset (rule, Notepad, template, or this guide).
2. Include the trigger ("Q1 review", "rule fired the wrong way on PR
   #N", "new pattern emerged twice in scorecards").
3. Get one review.
4. Merge. Notify the team in the shared channel.
