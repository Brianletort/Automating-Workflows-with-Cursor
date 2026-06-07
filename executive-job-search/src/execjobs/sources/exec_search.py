"""Executive-search-firm source.

Most $600k+ C-suite roles flow through retained search, not public boards. Rather
than pretend to scrape every firm's site, this source emits one high-value *lead*
per firm: register / submit your profile to the recruiters who own these searches.

These are leads, not live postings, so they carry low comp=None and are tagged in
notes — the scorer treats them as senior, on-title, unknown-comp prospects.
"""

from __future__ import annotations

from ..config import load_exec_firms
from ..models import JobPosting
from .base import JobSource


class ExecSearchSource(JobSource):
    name = "exec_search"

    def fetch(self, criteria: dict) -> list[JobPosting]:
        titles = ", ".join(criteria.get("target_titles", [])[:4])
        postings: list[JobPosting] = []
        for firm in load_exec_firms():
            postings.append(
                JobPosting(
                    title=f"Executive search — {titles}",
                    company=firm["name"],
                    location="Confidential / various",
                    url=firm.get("careers_search") or firm.get("url", ""),
                    description=(
                        f"Retained executive search firm. Focus: {firm.get('focus','')}. "
                        f"Register your profile and target {titles} searches. "
                        "Most senior AI/data leadership roles are filled here before "
                        "they ever reach public boards."
                    ),
                    source=self.name,
                    notes="LEAD: register with recruiter; not a single live posting.",
                )
            )
        return postings
