"""Source interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import JobPosting


class JobSource(ABC):
    """A place to find roles. Implementations must not raise on missing config."""

    name: str = "base"

    @abstractmethod
    def fetch(self, criteria: dict) -> list[JobPosting]:
        """Return postings relevant to the search criteria."""
        raise NotImplementedError
