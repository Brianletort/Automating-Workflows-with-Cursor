"""Scoring a posting against the search criteria and candidate profile.

Score is 0–100, built from weighted components:

    title match        40   substring match against target_titles
    comp               20   meets/clears the total-comp floor (or unknown)
    keyword overlap    25   profile skills + boost keywords found in the description
    seniority          10   C-suite / EVP / SVP / Head signals in the title
    location            5   acceptable geography (or remote/unknown)

Excluded titles short-circuit to a score of 0 with an explanatory flag.
"""

from __future__ import annotations

from .models import JobPosting, MatchResult

W_TITLE = 40
W_COMP = 20
W_KEYWORD = 25
W_SENIORITY = 10
W_LOCATION = 5

_SENIORITY_SIGNALS = ("chief", "evp", "svp", "executive vice president", "head of", "president")


def _contains_any(haystack: str, needles: list[str]) -> list[str]:
    low = haystack.lower()
    return [n for n in needles if n.lower() in low]


def score_posting(posting: JobPosting, criteria: dict, profile: dict) -> MatchResult:
    title = posting.title or ""
    title_low = title.lower()
    desc = posting.description or ""
    reasons: list[str] = []
    flags: list[str] = []

    # Hard exclusions on title (e.g. "Manager", "Engineer").
    for bad in criteria.get("exclude_titles", []):
        if bad.lower() in title_low:
            return MatchResult(posting, 0, reasons, [f"Excluded title contains '{bad}'"])

    score = 0.0

    # --- Title match -------------------------------------------------------
    matched_titles = _contains_any(title, criteria.get("target_titles", []))
    if matched_titles:
        score += W_TITLE
        reasons.append(f"Title matches target: {matched_titles[0]}")
    else:
        flags.append("Title does not match any target title")

    # --- Compensation ------------------------------------------------------
    floor = criteria.get("min_total_comp")
    if floor:
        top = posting.comp_max or posting.comp_min
        if top is None:
            score += W_COMP * 0.5  # unknown comp: neutral-positive, common for exec roles
            flags.append("Comp not disclosed — verify against floor")
        elif top >= floor:
            score += W_COMP
            reasons.append(f"Comp clears ${floor:,} floor (top ~${top:,})")
        else:
            reasons.append(f"Comp likely below ${floor:,} floor (top ~${top:,})")
            flags.append("Below comp floor")

    # --- Keyword / skill overlap ------------------------------------------
    skills = profile.get("skills", [])
    boosts = criteria.get("boost_keywords", [])
    hay = f"{title} {desc}"
    hits = set(_contains_any(hay, skills)) | set(_contains_any(hay, boosts))
    if boosts or skills:
        # Saturate at 6 distinct hits for full credit.
        kw_score = min(len(hits), 6) / 6 * W_KEYWORD
        score += kw_score
        if hits:
            reasons.append(f"Matched {len(hits)} skill/keyword signals: {', '.join(sorted(hits)[:6])}")

    # --- Seniority ---------------------------------------------------------
    if any(sig in title_low for sig in _SENIORITY_SIGNALS):
        score += W_SENIORITY
        reasons.append("C-suite / senior-executive title signal")
    else:
        flags.append("Title lacks clear C-suite signal")

    # --- Location ----------------------------------------------------------
    locs = criteria.get("locations", [])
    loc = posting.location or ""
    if not loc or _contains_any(loc, locs) or "remote" in loc.lower():
        score += W_LOCATION
    else:
        flags.append(f"Location '{loc}' outside target geography")

    return MatchResult(posting, int(round(score)), reasons, flags)


def shortlist(
    postings: list[JobPosting], criteria: dict, profile: dict
) -> list[MatchResult]:
    """Score every posting, keep those at/above min_score, sort best-first."""
    min_score = criteria.get("min_score", 0)
    results = [score_posting(p, criteria, profile) for p in postings]
    kept = [r for r in results if r.score >= min_score]
    kept.sort(key=lambda r: r.score, reverse=True)
    return kept
