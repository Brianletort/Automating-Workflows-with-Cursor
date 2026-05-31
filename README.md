![Automating Workflows with Cursor](assets/hero-banner.png)

# Automating Workflows with Cursor

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

This is the hands-on companion repository for the **Automating Workflows with Cursor** video course. Every clip in the course has a matching folder here, pre-loaded at exactly the state shown on screen, so you can open it in [Cursor](https://cursor.com) and build along step by step.

You don't need any paid API keys. Cursor handles the AI calls through your own Cursor subscription. Everything in this repo runs locally with Python and a tiny FastAPI app.

---

## Contents

- [What you'll learn](#what-youll-learn)
- [The core automation loop](#the-core-automation-loop)
- [How this repo is organized](#how-this-repo-is-organized)
- [The WorkflowOps Demo App](#the-workflowops-demo-app)
- [Prerequisites](#prerequisites)
- [Quick start](#quick-start)
- [Course map](#course-map)
- [Cursor concepts, by module](#cursor-concepts-by-module)
- [Following along](#following-along)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## What you'll learn

By the end of the course you'll be able to:

- Drive multi-step development tasks with Cursor's **Agent mode** without losing control of the diff.
- Keep the Agent on task and **prevent drift and over-automation**.
- Extend Cursor with tools and live context using the **Model Context Protocol (MCP)**.
- Blend Cursor with the **terminal** for a fast, verifiable hybrid workflow.
- Encode team standards as **Cursor Rules**, reusable **Notepads**, and a shared **automation library**.
- **Measure** whether your automation is actually helping, and trim wasted context.
- **Refactor fragile prompts** into reliable, repeatable workflows.
- Put a lightweight **governance model** around AI-assisted work so a team can scale safely.

---

## The core automation loop

The whole course is built around one repeatable loop. Every reliable Cursor workflow, no matter how small, walks through these five phases:

```mermaid
flowchart LR
    Inspect["1. Inspect<br/>read the real files"] --> Plan["2. Plan<br/>agree on the change"]
    Plan --> Change["3. Change<br/>scoped edits only"]
    Change --> Validate["4. Validate<br/>run tests and checks"]
    Validate --> Summarize["5. Summarize<br/>task, files, tests, follow-ups"]
    Validate -->|"tests fail"| Change
```

A good prompt tells the Agent where to start, what it may touch, and where to stop. The clips show this loop getting progressively more powerful, from a single planning step in Module 1 to a full governed workflow in Module 5.

---

## How this repo is organized

```mermaid
flowchart TD
    Root["Automating-Workflows-with-Cursor"] --> M1["Module1 - Foundations"]
    Root --> M2["Module2 - Tools and context (MCP)"]
    Root --> M3["Module3 - Encoding team knowledge"]
    Root --> M4["Module4 - Measuring and improving"]
    Root --> M5["Module5 - Scaling and governance"]
    M1 --> Clip["ClipN-name/"]
    Clip --> App["workflowops-demo-app/  (runnable FastAPI app)"]
    Clip --> Prompts["prompts/  (paste into Cursor)"]
    Clip --> Ref["reference/  (expected output + recovery)"]
    Clip --> Extra[".cursor/rules, notepads, automation (later modules)"]
```

Each clip folder is self-contained. Open the clip folder for the video you're watching as its own Cursor workspace and you'll have exactly the files shown on screen.

**Anatomy of a clip folder:**

| Item | What it is |
| --- | --- |
| `workflowops-demo-app/` | The runnable app, pre-set to the starting state for that clip |
| `prompts/` | The exact prompts to paste into Cursor as you follow along |
| `reference/` | Expected output and a clean recovery state if you want to reset |
| `.cursor/rules/` | Project rules (`.mdc`) — appears from Module 3 onward |
| `notepads/` | Source markdown for Cursor Notepads — Module 3 onward |
| `automation/` | Team automation library (templates, runbooks, scorecards) — Module 3 onward |
| `.cursorignore` | Hides lesson notes from the Agent so it works only from real code |
| `.env.local` | Non-secret demo defaults (`PORT`, `SKIP_SEED`) |
| `README.md` | Per-clip quick start and notes |

---

## The WorkflowOps Demo App

Every clip operates on the same small project: **WorkflowOps**, a task-management API built with [FastAPI](https://fastapi.tiangolo.com/). It's deliberately tiny so the focus stays on the workflow, not the domain. It stores tasks in memory and exposes a handful of endpoints:

![WorkflowOps Demo App - Swagger UI](assets/demo-app-swagger.png)

```mermaid
flowchart LR
    Client["HTTP client / Swagger UI"] --> Routes["app/routes/tasks.py"]
    Routes --> Services["app/services/tasks.py"]
    Services --> Store["app/store/memory.py"]
    Store --> Seed["data/seed_tasks.json"]
```

As the course progresses, you'll grow this app — adding a summary endpoint, a priority field, documentation, and more — entirely through Cursor workflows.

---

## Prerequisites

- **Python 3.11+** (the demo was built and tested on 3.11–3.13)
- **[Cursor](https://cursor.com)** installed, signed in
- Basic comfort with a terminal (PowerShell, bash, or zsh)
- Git, to clone this repository

No external API keys are required.

---

## Quick start

Clone the repo and open the clip you're working on in Cursor:

```bash
git clone https://github.com/Brianletort/Automating-Workflows-with-Cursor.git
cd Automating-Workflows-with-Cursor
```

Then run that clip's app. On **Windows (PowerShell)**:

```powershell
cd Module1/Clip1-What-workflow-automation-means/workflowops-demo-app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

On **macOS / Linux**:

```bash
cd Module1/Clip1-What-workflow-automation-means/workflowops-demo-app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Then open the interactive API docs at **http://localhost:8000/docs**.

Run the tests for any clip from inside its `workflowops-demo-app/` folder:

```bash
pytest
```

---

## Course map

### Module 1 — Foundations of Agent-driven development
| Clip | Focus |
| --- | --- |
| 1. What workflow automation means in Cursor | The inspect → plan loop; letting the Agent plan without editing |
| 2. Using Agent mode for multi-step development tasks | Driving a real multi-file change end to end |
| 3. Preventing Agent drift and over-automation | Scoping prompts so the Agent stops where you want |

### Module 2 — Extending Cursor with tools and context (MCP)
| Clip | Focus |
| --- | --- |
| 1. Understanding MCP as Cursor's tooling layer | What MCP is and why it matters |
| 2. Building a hybrid Cursor and terminal workflow | Combining Agent edits with terminal validation |
| 3. Using external context in an Agent workflow | Bringing outside information into a task safely |

### Module 3 — Encoding team knowledge
| Clip | Focus |
| --- | --- |
| 1. Encoding team standards with Cursor rules | Project rules (`.mdc`) that shape Agent behavior |
| 2. Using Notepads for reusable workflow context | Reusable context you paste into sessions |
| 3. Building a project-level automation library | Templates, runbooks, and scorecards as shared assets |

### Module 4 — Measuring and improving workflows
| Clip | Focus |
| --- | --- |
| 1. Measuring whether Cursor automation is actually helping | Scorecards and honest evaluation |
| 2. Reducing context waste and session inefficiency | Targeted vs. broad prompts |
| 3. Refactoring fragile workflows into reliable patterns | Turning brittle prompts into dependable templates |

### Module 5 — Scaling and governance
| Clip | Focus |
| --- | --- |
| 1. Scaling Cursor without losing control | Auditing risky workflows; controls checklist |
| 2. Building a lightweight Cursor automation governance model | Approved use cases, review, and lifecycle management |

---

## Cursor concepts, by module

```mermaid
flowchart TD
    subgraph governance [Module 5 governance model]
        Rules[".cursor/rules/*.mdc"] --> Review["Same review as hand-written code"]
        Notepads["notepads/*.md"] --> Review
        Templates["automation/templates/*.md"] --> Review
        Scorecards["automation/scorecards/*.md"] --> Review
        Review --> Ship["Shipped change + PR summary"]
    end
```

- **Agent mode** (Module 1) — multi-step, plan-first editing you stay in control of.
- **MCP** (Module 2) — the protocol that lets Cursor talk to external tools and context.
- **Rules** (Module 3) — `.mdc` files that encode standards the Agent must follow.
- **Notepads** (Module 3) — reusable chunks of context (API contracts, checklists) you paste into sessions.
- **Automation library** (Modules 3–4) — versioned prompt templates, runbooks, and scorecards.
- **Governance** (Module 5) — a lightweight model for approving, reviewing, and retiring automation as a team.

---

## Following along

- Open the **specific clip folder** for the video you're watching as your Cursor workspace.
- Paste prompts from that clip's `prompts/` folder when the video does.
- If you want to start a clip over, the `reference/` folder shows the expected result and clean state.
- The `.cursorignore` in each clip keeps the Agent focused on application code rather than the lesson notes — that's intentional and worth noticing.

---

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `uvicorn: command not found` | Activate the virtual environment first, then `pip install -r requirements.txt` |
| Port 8000 already in use | Run with a different port: `uvicorn app.main:app --reload --port 8001` |
| `ModuleNotFoundError: app` | Make sure you're inside the `workflowops-demo-app/` folder when you run uvicorn/pytest |
| Tests can't find the app | Run `pytest` from inside `workflowops-demo-app/` |
| Want an empty task list | Set `SKIP_SEED=1` in the clip's `.env.local` |

---

## License

Released under the [MIT License](LICENSE). You're welcome to use these materials to follow the course and to learn.
