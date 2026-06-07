"""Core data structures shared across the toolkit."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Any, Optional


@dataclass
class JobPosting:
    """A single role surfaced by a source.

    `source` identifies where it came from (e.g. "aggregator", "exec_search").
    `comp_min`/`comp_max` are best-effort USD total-comp estimates; many executive
    postings hide comp, so these are often None.
    """

    title: str
    company: str
    location: str = ""
    url: str = ""
    description: str = ""
    source: str = ""
    comp_min: Optional[int] = None
    comp_max: Optional[int] = None
    posted: str = ""
    notes: str = ""

    def slug(self) -> str:
        """Filesystem-safe identifier, e.g. 'acme-chief-data-officer'."""
        raw = f"{self.company}-{self.title}".lower()
        out = []
        for ch in raw:
            if ch.isalnum():
                out.append(ch)
            elif ch in " -_/":
                out.append("-")
        slug = "".join(out)
        while "--" in slug:
            slug = slug.replace("--", "-")
        return slug.strip("-")[:80] or "role"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class MatchResult:
    """The scorer's verdict on a posting."""

    posting: JobPosting
    score: int
    reasons: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        d = self.posting.to_dict()
        d["score"] = self.score
        d["reasons"] = self.reasons
        d["flags"] = self.flags
        return d


@dataclass
class ApplicationPackage:
    """Everything assembled for one role, ready for the candidate to review."""

    match: MatchResult
    resume_markdown: str
    resume_html: str
    cover_letter: str
    autofill_fields: dict[str, str]
    apply_url: str
    prepared_on: str = field(default_factory=lambda: date.today().isoformat())
