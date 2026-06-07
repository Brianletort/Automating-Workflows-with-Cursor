"""Job sources. Each adapter returns a list of JobPosting.

Sources degrade gracefully: if an API key is missing or the network is unavailable,
a source returns an empty list (with a printed note) rather than raising, so the
pipeline always produces *some* output.
"""

from __future__ import annotations

from ..models import JobPosting
from .aggregator import AggregatorSource
from .company_pages import CompanyPagesSource
from .exec_search import ExecSearchSource
from .seed import SeedSource

ALL_SOURCES = {
    "aggregator": AggregatorSource,
    "exec_search": ExecSearchSource,
    "company_pages": CompanyPagesSource,
    "seed": SeedSource,
}


def gather(source_names: list[str], criteria: dict) -> list[JobPosting]:
    """Run the named sources and concatenate their postings."""
    postings: list[JobPosting] = []
    for name in source_names:
        cls = ALL_SOURCES.get(name)
        if cls is None:
            print(f"  [skip] unknown source '{name}'")
            continue
        try:
            found = cls().fetch(criteria)
            print(f"  [{name}] {len(found)} postings")
            postings.extend(found)
        except Exception as exc:  # noqa: BLE001 — sources must never crash the run
            print(f"  [{name}] error: {exc}")
    return postings
