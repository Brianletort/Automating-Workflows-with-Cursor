"""Aggregator-API source (JSearch on RapidAPI by default).

JSearch indexes Google for Jobs, which aggregates Indeed, LinkedIn, ZipRecruiter,
Glassdoor and company pages — the cleanest single API for broad coverage.

Set these env vars (see .env.example) to enable live results:
    JSEARCH_API_KEY     your RapidAPI key
    JSEARCH_API_HOST    defaults to jsearch.p.rapidapi.com

Without a key the source prints a note and returns nothing, so the pipeline still
runs from the other sources.
"""

from __future__ import annotations

import os

from ..models import JobPosting
from .base import JobSource

try:
    import requests
except ImportError:  # requests is optional until you enable this source
    requests = None  # type: ignore[assignment]


def _parse_comp(job: dict) -> tuple[int | None, int | None]:
    lo = job.get("job_min_salary")
    hi = job.get("job_max_salary")
    period = (job.get("job_salary_period") or "").upper()
    factor = {"HOUR": 2080, "WEEK": 52, "MONTH": 12, "YEAR": 1}.get(period, 1)
    lo = int(lo * factor) if lo else None
    hi = int(hi * factor) if hi else None
    return lo, hi


class AggregatorSource(JobSource):
    name = "aggregator"

    def fetch(self, criteria: dict) -> list[JobPosting]:
        api_key = os.getenv("JSEARCH_API_KEY")
        if not api_key:
            print("    (aggregator) JSEARCH_API_KEY not set — skipping live API. "
                  "See .env.example to enable.")
            return []
        if requests is None:
            print("    (aggregator) 'requests' not installed — run pip install -r requirements.txt")
            return []

        host = os.getenv("JSEARCH_API_HOST", "jsearch.p.rapidapi.com")
        headers = {"X-RapidAPI-Key": api_key, "X-RapidAPI-Host": host}
        postings: list[JobPosting] = []

        # One query per target title keeps results focused and within rate limits.
        for title in criteria.get("target_titles", []):
            try:
                resp = requests.get(
                    f"https://{host}/search",
                    headers=headers,
                    params={"query": f"{title} USA", "num_pages": "1"},
                    timeout=20,
                )
                resp.raise_for_status()
                data = resp.json().get("data", []) or []
            except Exception as exc:  # noqa: BLE001
                print(f"    (aggregator) '{title}' query failed: {exc}")
                continue

            for job in data:
                lo, hi = _parse_comp(job)
                loc = ", ".join(
                    p for p in (job.get("job_city"), job.get("job_state"),
                                job.get("job_country")) if p
                )
                postings.append(
                    JobPosting(
                        title=job.get("job_title", title),
                        company=job.get("employer_name", "Unknown"),
                        location=loc or ("Remote" if job.get("job_is_remote") else ""),
                        url=job.get("job_apply_link") or job.get("job_google_link", ""),
                        description=(job.get("job_description") or "")[:4000],
                        source=self.name,
                        comp_min=lo,
                        comp_max=hi,
                        posted=job.get("job_posted_at_datetime_utc", ""),
                    )
                )
        return postings
