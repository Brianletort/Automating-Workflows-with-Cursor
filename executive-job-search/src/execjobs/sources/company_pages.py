"""Company-career-page source.

Emits a lead per curated target company so you check their executive openings
directly. Optionally, if BROWSE_COMPANY_PAGES=1 and 'requests' is available, it
does a light GET on each careers page to confirm reachability (it does not parse
listings — career-site markup is too varied to scrape reliably).
"""

from __future__ import annotations

import os

from ..config import load_target_companies
from ..models import JobPosting
from .base import JobSource

try:
    import requests
except ImportError:
    requests = None  # type: ignore[assignment]


class CompanyPagesSource(JobSource):
    name = "company_pages"

    def fetch(self, criteria: dict) -> list[JobPosting]:
        browse = os.getenv("BROWSE_COMPANY_PAGES") == "1" and requests is not None
        titles = ", ".join(criteria.get("target_titles", [])[:4])
        postings: list[JobPosting] = []
        for company in load_target_companies():
            reach = ""
            if browse:
                try:
                    r = requests.get(company["careers"], timeout=10)
                    reach = f" (careers page HTTP {r.status_code})"
                except Exception:  # noqa: BLE001
                    reach = " (careers page unreachable now)"
            postings.append(
                JobPosting(
                    title=f"Check executive openings — {titles}",
                    company=company["name"],
                    location="See careers page",
                    url=company["careers"],
                    description=f"{company.get('why','')}{reach}",
                    source=self.name,
                    notes="LEAD: target-company careers page to monitor.",
                )
            )
        return postings
