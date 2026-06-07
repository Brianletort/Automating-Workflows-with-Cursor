"""End-to-end orchestration: gather → score → prepare → track."""

from __future__ import annotations

from .autofill import build_package, write_package
from .config import OUTPUT_DIR, load_criteria, load_profile
from .models import MatchResult
from .scoring import shortlist
from .sources import gather
from . import tracker


def run(
    sources: list[str],
    profile_path: str | None = None,
    criteria_path: str | None = None,
    prepare: bool = True,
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
            pkg = build_package(m, profile)
            dest = write_package(pkg)
            print(f"  prepared [{m.score:>3}] {m.posting.title} @ {m.posting.company}")
            print(f"           -> {dest}")
        tracker.upsert(matches)
        print(f"\nTracker updated: {OUTPUT_DIR / 'tracker.md'}")

    return matches
