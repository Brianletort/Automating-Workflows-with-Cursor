"""End-to-end orchestration: gather → score → prepare → track."""

from __future__ import annotations

from pathlib import Path

from .autofill import build_package, write_package
from .config import OUTPUT_DIR, load_criteria, load_profile
from .models import MatchResult
from .scoring import shortlist
from .sources import gather
from .submit import PlaywrightSubmitter, SubmissionResult, Submitter
from . import tracker

# Sources that represent a single, real, submittable posting (vs. a recruiter/company
# lead you register with manually).
SUBMITTABLE_SOURCES = {"seed", "aggregator"}


def is_submittable(match: MatchResult) -> bool:
    p = match.posting
    return p.source in SUBMITTABLE_SOURCES and p.url.startswith("http")


def run(
    sources: list[str],
    profile_path: str | None = None,
    criteria_path: str | None = None,
    prepare: bool = True,
    use_llm: bool = False,
) -> list[MatchResult]:
    profile = load_profile(profile_path)
    criteria = load_criteria(criteria_path)

    print(f"Gathering from sources: {', '.join(sources)}")
    postings = gather(sources, criteria)
    print(f"Collected {len(postings)} raw postings/leads.\n")

    matches = shortlist(postings, criteria, profile)
    print(f"Shortlisted {len(matches)} roles at/above min_score "
          f"({criteria.get('min_score')}).\n")

    if prepare:
        for m in matches:
            pkg = build_package(m, profile, use_llm=use_llm)
            dest = write_package(pkg)
            print(f"  prepared [{m.score:>3}] {m.posting.title} @ {m.posting.company}")
            print(f"           -> {dest}")
        tracker.upsert(matches)
        print(f"\nTracker updated: {OUTPUT_DIR / 'tracker.md'}")

    return matches


def apply(
    sources: list[str],
    slugs: list[str] | None = None,
    min_score: int | None = None,
    live: bool = False,
    submitter: Submitter | None = None,
    profile_path: str | None = None,
    criteria_path: str | None = None,
    use_llm: bool = False,
) -> list[SubmissionResult]:
    """The end-to-end 'apply for me' workflow: prepare packages, then submit.

    Selects which roles to submit by `slugs` (exact slug match) or `min_score`
    (every submittable role at/above that score). Without either, submits every
    submittable role on the shortlist. `live=False` fills + screenshots but stops
    before the final submit click.
    """
    profile = load_profile(profile_path)
    criteria = load_criteria(criteria_path)
    submitter = submitter or PlaywrightSubmitter()

    matches = shortlist(gather(sources, criteria), criteria, profile)

    # Prepare packages for everything so resumes/cover letters are fresh on disk.
    prepared: dict[str, MatchResult] = {}
    for m in matches:
        write_package(build_package(m, profile, use_llm=use_llm))
        prepared[m.posting.slug()] = m
    tracker.upsert(matches)

    # Decide the submission set.
    if slugs:
        targets = [prepared[s] for s in slugs if s in prepared]
        missing = [s for s in slugs if s not in prepared]
        for s in missing:
            print(f"  [skip] no prepared role with slug '{s}'")
    else:
        targets = [m for m in matches if is_submittable(m)]
        if min_score is not None:
            targets = [m for m in targets if m.score >= min_score]

    if not targets:
        print("No submittable roles selected. (Recruiter/company leads are not "
              "auto-submitted — apply to those manually.)")
        return []

    results: list[SubmissionResult] = []
    print(f"\nSubmitting {len(targets)} role(s) — mode: {'LIVE' if live else 'REVIEW (no final click)'}")
    for m in targets:
        if not is_submittable(m):
            print(f"  [skip] {m.posting.company}: lead, not a single posting — apply manually.")
            continue
        pkg_dir = OUTPUT_DIR / "applications" / m.posting.slug()
        res = submitter.submit(pkg_dir, live=live)
        results.append(res)
        print(f"  [{res.status}] {m.posting.title} @ {m.posting.company}: {res.message}")
        if res.status == "submitted":
            tracker.set_status(m.posting.company, m.posting.title, "applied")
    return results

