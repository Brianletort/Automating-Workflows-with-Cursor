"""Seed source — real postings/leads captured from research, stored in YAML.

This guarantees the pipeline produces a meaningful shortlist with no API keys or
network. Refresh data/seed_jobs.yaml as roles change.
"""

from __future__ import annotations

import yaml

from ..config import DATA_DIR
from ..models import JobPosting
from .base import JobSource


class SeedSource(JobSource):
    name = "seed"

    def fetch(self, criteria: dict) -> list[JobPosting]:
        path = DATA_DIR / "seed_jobs.yaml"
        if not path.exists():
            return []
        with open(path, "r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        postings: list[JobPosting] = []
        for j in data.get("jobs", []):
            postings.append(
                JobPosting(
                    title=j.get("title", ""),
                    company=j.get("company", ""),
                    location=j.get("location", ""),
                    url=j.get("url", ""),
                    description=j.get("description", ""),
                    source=self.name,
                    comp_min=j.get("comp_min"),
                    comp_max=j.get("comp_max"),
                    posted=str(j.get("posted", "")),
                    notes=j.get("notes", ""),
                )
            )
        return postings
