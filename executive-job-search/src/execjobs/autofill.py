"""Build review-ready application drafts.

By design this prepares and pre-fills — it does NOT submit. For each role it writes
a folder under output/applications/<slug>/ containing:

    resume.md          tailored resume
    cover_letter.txt   tailored cover letter
    autofill.json      common application fields, pre-filled from the profile
    APPLY.md           the apply URL + a checklist for the human to finish & submit

This keeps you ToS-compliant and in control: open APPLY.md, click the link, paste
the pre-filled fields, review, and submit yourself.
"""

from __future__ import annotations

import json
from pathlib import Path

from .config import OUTPUT_DIR
from .models import ApplicationPackage, MatchResult
from .tailoring import render_cover_letter, render_resume, render_resume_html


_HONORIFICS = {"dr", "dr.", "mr", "mr.", "mrs", "mrs.", "ms", "ms.", "prof", "prof."}


def _split_name(name: str) -> tuple[str, str]:
    """Best-effort first/last from a full name with honorifics and suffixes.

    "Dr. D. Brian Letort, Ph.D." -> ("Brian", "Letort"): drops the honorific and the
    comma-suffix, then prefers the first non-initial token as the given name.
    """
    base = name.split(",")[0].strip()  # drop ", Ph.D." style suffixes
    tokens = [t for t in base.split() if t.lower() not in _HONORIFICS]
    if not tokens:
        return "", ""
    last = tokens[-1] if len(tokens) > 1 else ""
    non_initials = [t for t in tokens[:-1] or tokens
                    if not (len(t) <= 2 and t.endswith("."))]
    first = non_initials[0] if non_initials else tokens[0]
    return first, last


def build_autofill_fields(profile: dict, job) -> dict[str, str]:
    """Standard application fields most ATS forms ask for."""
    c = profile.get("contact", {})
    name = profile.get("name", "")
    first, last = _split_name(name)
    return {
        "full_name": name,
        "first_name": first,
        "last_name": last,
        "email": c.get("email", ""),
        "phone": c.get("phone", ""),
        "location": c.get("location", ""),
        "linkedin": c.get("linkedin", ""),
        "website": c.get("website", ""),
        "current_title": profile.get("current_title", ""),
        "current_company": profile.get("current_company", ""),
        "years_experience": str(profile.get("years_experience", "")),
        "role_applying_for": job.title,
        "target_company": job.company,
        "work_authorization": "US — authorized to work",
        "highest_education": (profile.get("education") or [""])[0],
    }


def build_package(match: MatchResult, profile: dict, use_llm: bool = False) -> ApplicationPackage:
    job = match.posting
    cover_letter = render_cover_letter(profile, job)
    if use_llm:
        try:
            from . import llm
            cover_letter = llm.polish_cover_letter(profile, job, cover_letter)
        except Exception as exc:  # noqa: BLE001 — never let polish failure block prep
            print(f"    (llm) polish skipped for {job.company}: {exc}")
    return ApplicationPackage(
        match=match,
        resume_markdown=render_resume(profile, job),
        resume_html=render_resume_html(profile, job),
        cover_letter=cover_letter,
        autofill_fields=build_autofill_fields(profile, job),
        apply_url=job.url,
    )


def _apply_checklist(pkg: ApplicationPackage) -> str:
    job = pkg.match.posting
    flags = "\n".join(f"- ⚠️ {f}" for f in pkg.match.flags) or "- (none)"
    fields = "\n".join(f"- **{k}**: {v}" for k, v in pkg.autofill_fields.items())
    return f"""# Apply — {job.title} @ {job.company}

**Match score:** {pkg.match.score}/100
**Source:** {job.source}
**Prepared:** {pkg.prepared_on}

## 1. Open the application
{job.url or '(no direct URL — find via the source above)'}

## 2. Things to verify before submitting
{flags}

## 3. Pre-filled fields (paste into the form)
{fields}

## 4. Attach
- `resume.html` — tailored resume (open in a browser, print to PDF to upload)
- `resume.md` — same resume in Markdown
- `cover_letter.txt` — tailored cover letter

## 5. Submit
Either submit manually, or let the tool do it:
- Review (fills the form, screenshots, stops before submit):
  `execjobs submit --role {job.slug()}`
- Live (actually clicks submit):
  `execjobs submit --role {job.slug()} --live`
"""


def write_package(pkg: ApplicationPackage, out_dir: Path | None = None) -> Path:
    base = (out_dir or OUTPUT_DIR) / "applications" / pkg.match.posting.slug()
    base.mkdir(parents=True, exist_ok=True)
    (base / "resume.md").write_text(pkg.resume_markdown, encoding="utf-8")
    (base / "resume.html").write_text(pkg.resume_html, encoding="utf-8")
    (base / "cover_letter.txt").write_text(pkg.cover_letter, encoding="utf-8")
    (base / "autofill.json").write_text(
        json.dumps(pkg.autofill_fields, indent=2), encoding="utf-8"
    )
    (base / "APPLY.md").write_text(_apply_checklist(pkg), encoding="utf-8")
    return base
