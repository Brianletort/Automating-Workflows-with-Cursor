"""Optional LLM polish for cover letters via the Claude API.

The deterministic template in `tailoring.py` always works offline. When an
ANTHROPIC_API_KEY is set and the `anthropic` SDK is installed, this module rewrites
that draft into warmer, more tailored prose with Claude — while preserving every
factual claim from the candidate's profile.

Everything degrades gracefully: if the key or SDK is missing, `polish_cover_letter`
raises `LLMUnavailable`, and callers fall back to the template. A `client` can be
injected for testing without network access.
"""

from __future__ import annotations

import os

from .models import JobPosting

# Per the Claude API skill: default to the latest, most capable model.
MODEL = "claude-opus-4-8"


class LLMUnavailable(RuntimeError):
    """Raised when LLM polishing can't run (no key, SDK not installed, etc.)."""


def is_available() -> bool:
    if not os.getenv("ANTHROPIC_API_KEY"):
        return False
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return True


def _build_messages(profile: dict, job: JobPosting, base_letter: str) -> tuple[str, list[dict]]:
    system = (
        "You are an expert executive career writer. You polish C-suite cover letters. "
        "Hard rules: use ONLY facts present in the provided candidate profile and draft "
        "— never invent employers, titles, metrics, dates, or credentials. Keep it to "
        "under 300 words, confident and specific, no clichés or filler, no em-dash "
        "overuse. Address it to the named company. Return ONLY the letter text."
    )
    skills = ", ".join(profile.get("skills", [])[:12])
    user = (
        f"Candidate: {profile.get('name','')}\n"
        f"Current role: {profile.get('current_title','')} at {profile.get('current_company','')}\n"
        f"Years experience: {profile.get('years_experience','')}\n"
        f"Summary: {profile.get('summary','').strip()}\n"
        f"Key skills: {skills}\n\n"
        f"Target role: {job.title}\n"
        f"Target company: {job.company}\n"
        f"Job description: {job.description.strip()[:1500]}\n\n"
        f"Deterministic draft to improve (keep all facts, improve the prose):\n"
        f"-----\n{base_letter}\n-----"
    )
    return system, [{"role": "user", "content": user}]


def polish_cover_letter(
    profile: dict, job: JobPosting, base_letter: str, client=None
) -> str:
    """Return an LLM-polished cover letter, or raise LLMUnavailable."""
    if client is None:
        if not is_available():
            raise LLMUnavailable(
                "Set ANTHROPIC_API_KEY and `pip install -e \".[llm]\"` to enable LLM polish."
            )
        import anthropic

        client = anthropic.Anthropic()

    system, messages = _build_messages(profile, job, base_letter)
    resp = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        system=system,
        messages=messages,
    )
    text = "".join(b.text for b in resp.content if getattr(b, "type", None) == "text").strip()
    if not text:
        raise LLMUnavailable("LLM returned no text.")
    return text + "\n"
