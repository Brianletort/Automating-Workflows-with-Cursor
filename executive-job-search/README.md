# Executive Job-Search Toolkit (`execjobs`)

A small, self-contained pipeline that finds senior leadership roles matching a
candidate profile, **scores** them, **tailors** a resume + cover letter to each one,
and prepares **review-ready application drafts** — then tracks the whole pipeline.

Built for executive search (Chief Data Officer, Chief AI Officer, CTO, Chief
Enterprise Architect, etc.) with a configurable total-comp floor.

> **It prepares, it does not auto-submit.** For each role it pre-fills the common
> application fields and hands you an `APPLY.md` with the link and a checklist. You
> review and click submit. That keeps you in control and compliant with job-board
> Terms of Service (which prohibit automated submission and bot logins).

---

## How it works

```
sources ─▶ score ─▶ tailor ─▶ prepare drafts ─▶ track
```

| Stage | What happens |
| --- | --- |
| **Sources** | Gather roles/leads from: an aggregator API (JSearch/Google-for-Jobs), curated company career pages, executive-search firms, and a seed list of real postings. Each source degrades gracefully if a key is missing. |
| **Score** | Each posting is scored 0–100 on title match, comp vs. the floor, skill/keyword overlap, seniority signal, and location. Below-altitude titles (Manager, Engineer…) are excluded. |
| **Tailor** | A resume is rendered with bullets **re-ranked by relevance to that role**, plus a tailored cover letter. Deterministic and offline — no LLM required. |
| **Prepare** | Writes `output/applications/<role>/` with `resume.md`, `cover_letter.txt`, `autofill.json`, and `APPLY.md`. |
| **Track** | Upserts every role into `output/tracker.md` / `tracker.json`, preserving statuses you set as you apply and interview. |

---

## Quick start

```bash
cd executive-job-search
python3 -m venv .venv && source .venv/bin/activate
pip install -e .            # installs deps + the `execjobs` command

execjobs run               # full pipeline with default sources
```

Outputs land in `output/` (git-ignored). Open `output/tracker.md` for the ranked
list and `output/applications/<role>/APPLY.md` to finish each application.

### Commands

```bash
execjobs run                              # gather → score → prepare → track
execjobs run --sources seed exec_search   # choose sources
execjobs run --no-prepare                 # score only, write no drafts
execjobs search -v                        # print scored table + reasons/flags
execjobs track                            # print the tracker
execjobs status --company "Baystate Health" \
                --title "Chief Data & Artificial Intelligence Officer (CDAIO)" \
                --set applied              # advance a role's status
```

Sources: `seed`, `aggregator`, `exec_search`, `company_pages`.

---

## Configuration

Everything is plain YAML — no code changes needed to retarget the search.

| File | Purpose |
| --- | --- |
| `config/profile.yaml` | Your resume as structured data (parsed from `BLetort_Resume.docx`). Experience bullets are tagged so tailoring can re-rank them per role. |
| `config/search_criteria.yaml` | Target titles, `min_total_comp`, boost keywords, locations, `min_score`. |
| `data/seed_jobs.yaml` | Real postings captured from research, so the tool produces a shortlist with **zero API keys**. |
| `data/exec_search_firms.yaml` | Retained-search firms to register with (where most $600k+ roles flow). |
| `data/target_companies.yaml` | Companies to monitor directly. |

### Enabling the live aggregator API

The richest source is the aggregator. Copy `.env.example` to `.env` and add a
[JSearch (RapidAPI)](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch) key:

```
JSEARCH_API_KEY=your_key_here
```

Then `execjobs run` will pull live postings across Indeed/LinkedIn/ZipRecruiter/
company pages via Google for Jobs, on top of the seed + lead sources. Without a key,
the aggregator simply prints a note and is skipped.

---

## Why not fully automate the submit?

Auto-submitting applications requires storing your login credentials, violates the
Terms of Service of LinkedIn and most job boards (which forbid bots), and fires
irreversible applications under your name with no human review. The tool deliberately
stops at a pre-filled, ready-to-submit draft. The `autofill.json` + `APPLY.md` make
the manual step a copy-paste-and-confirm, not a retype.

---

## Tests

```bash
pip install -e ".[dev]"
pytest
```

Covers scoring (exclusions, comp floor, ranking), tailoring (re-ranking,
personalization), autofill (name parsing), draft generation, and the tracker's
status-preserving upsert.

---

## Layout

```
executive-job-search/
├── config/         profile.yaml, search_criteria.yaml
├── data/           seed_jobs.yaml, exec_search_firms.yaml, target_companies.yaml
├── src/execjobs/   models, config, scoring, tailoring, autofill, tracker, sources/, cli
├── tests/          pytest suite
└── output/         generated drafts + tracker (git-ignored)
```
