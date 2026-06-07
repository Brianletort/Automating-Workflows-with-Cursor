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
execjobs run --llm                        # same, but LLM-polish the cover letters
execjobs apply --min-score 80             # prepare + auto-fill + submit (review mode)
execjobs apply --role <slug> --live       # actually submit one role
execjobs submit --role <slug>             # submit a single already-prepared role
execjobs track                            # print the tracker
execjobs status --company "Baystate Health" \
                --title "Chief Data & Artificial Intelligence Officer (CDAIO)" \
                --set applied              # advance a role's status
```

Sources: `seed`, `aggregator`, `exec_search`, `company_pages`.

---

## The submission workflow (`apply` / `submit`)

The `apply` command runs the whole thing end to end: build the tailored package, then
drive a real browser (Playwright) to open the application page, fill every field it
can match from `autofill.json`, attach the resume, and submit.

```bash
pip install -e ".[submit]"
playwright install chromium      # one-time browser download

# REVIEW MODE (default): fills the form + screenshots, stops before the final click.
execjobs apply --min-score 80

# LIVE: actually clicks submit. Prompts for confirmation (skip with --yes).
execjobs apply --min-score 80 --live
execjobs apply --role baystate-health-chief-data-artificial-intelligence-officer-cdaio --live
```

**Two modes, on purpose:**

| Mode | What it does |
| --- | --- |
| Review (default) | Fills the form, uploads the resume, saves `submission_preview.png`, then stops. You look and click submit yourself. |
| `--live` | Everything above **plus** clicks submit and saves `submission_confirmation.png`. |

Every attempt is logged to `output/applications/<role>/submission_log.json`, and live
submissions auto-advance the role to `applied` in the tracker.

**Only real postings are auto-submitted.** Recruiter and company-page entries are
*leads* (register / monitor manually), so `apply` skips them.

### Logins, sessions, and Terms of Service

- The submitter does **not** script logins or solve CAPTCHAs, and it deliberately
  avoids LinkedIn "Easy Apply" — automating LinkedIn violates its ToS and risks an
  account ban. Point `apply` at the employer's own ATS page (Greenhouse, Lever,
  Workday, iCIMS…).
- To reuse a logged-in browser session, set `PLAYWRIGHT_USER_DATA_DIR` to a Chrome
  profile directory; the submitter launches a persistent context from it.
- Run headed (default) to watch and intervene; set `EXECJOBS_HEADLESS=1` for batch.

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

## LLM-polished cover letters (optional)

By default cover letters are generated by a deterministic, offline template. Add
`--llm` to rewrite each one with Claude (warmer, more tailored prose) while keeping
every fact from your profile:

```bash
pip install -e ".[llm]"
export ANTHROPIC_API_KEY=sk-ant-...
execjobs run --llm
```

It uses the latest Claude model and is strictly additive — if the key or SDK is
missing, or a call fails, it silently falls back to the template, so the pipeline
never breaks.

---

## A note on automated submission

The tool *can* submit for you (`apply --live`), but the **default is a review gate**:
it fills and screenshots, then stops before the final click. Each of these is a
C-suite application sent under your name — auto-clicking on a mis-mapped field or a
half-loaded page is not reversible, so the one-keystroke review is worth keeping until
you trust the mapping for a given site. Flip to `--live` whenever you're ready.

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
├── src/execjobs/   models, config, scoring, tailoring, autofill, submit, tracker, sources/, cli
├── tests/          pytest suite
└── output/         generated drafts + tracker (git-ignored)
```
