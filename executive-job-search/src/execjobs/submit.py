"""Automated application submission.

This drives a real browser (Playwright) to open a role's application page, fill it
from the prepared `autofill.json`, attach the resume, and submit.

SAFETY MODEL
------------
By default `submit()` runs in REVIEW mode: it fills every field it can match and
takes a screenshot, then **stops before the final submit click** so you can eyeball
it. Pass `live=True` (CLI: `--live`) to actually click submit with no pause.

Why a gate by default: each of these is a C-suite application sent under your name.
Auto-clicking submit on the wrong field, the wrong role, or a half-loaded form is
not reversible. The gate costs you one keystroke and prevents that.

LOGIN / ToS
-----------
We do not script logins or solve CAPTCHAs, and we do not touch LinkedIn "Easy Apply"
(its ToS forbids automation and bans accounts). Point this at the employer's own ATS
apply page (Greenhouse, Lever, Workday, iCIMS, etc.). To reuse a logged-in session,
set PLAYWRIGHT_USER_DATA_DIR to a browser profile dir; the submitter launches a
persistent context from it.

The browser parts are isolated behind `Submitter`, so the matching/gating logic is
unit-tested with a fake driver and no browser required.
"""

from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

# Ordered (key, keyword-fragments) — first fragment found in a field's label/name/id
# wins. Order matters: "first name" must be checked before bare "name".
FIELD_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("first_name", ("first name", "firstname", "given name", "given")),
    ("last_name", ("last name", "lastname", "surname", "family name")),
    ("full_name", ("full name", "your name", "fullname", "name")),
    ("email", ("email", "e-mail")),
    ("phone", ("phone", "mobile", "telephone", "cell")),
    ("linkedin", ("linkedin",)),
    ("website", ("website", "portfolio", "personal site", "url")),
    ("current_company", ("current company", "current employer", "employer", "company")),
    ("current_title", ("current title", "job title", "current role", "title")),
    ("years_experience", ("years of experience", "years experience", "experience")),
    ("work_authorization", ("work authorization", "authorized to work",
                            "sponsorship", "visa")),
    ("highest_education", ("education", "degree", "school", "university")),
    ("location", ("location", "city", "address")),
]


def match_field(identifier: str) -> str | None:
    """Map a form field's label/name/id to an autofill key, or None if no match."""
    norm = "".join(c if c.isalnum() else " " for c in (identifier or "").lower())
    norm = " ".join(norm.split())
    for key, fragments in FIELD_RULES:
        for frag in fragments:
            if frag in norm:
                return key
    return None


@dataclass
class SubmissionResult:
    slug: str
    apply_url: str
    status: str  # "filled" | "submitted" | "skipped" | "error"
    filled_fields: dict[str, str] = field(default_factory=dict)
    unmatched_fields: list[str] = field(default_factory=list)
    message: str = ""
    screenshot: str = ""
    live: bool = False
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> dict:
        return asdict(self)


def _load_package(pkg_dir: Path) -> tuple[dict, str]:
    """Return (autofill_fields, apply_url) for a prepared application folder."""
    fields = json.loads((pkg_dir / "autofill.json").read_text(encoding="utf-8"))
    apply_url = ""
    apply_md = pkg_dir / "APPLY.md"
    if apply_md.exists():
        capture = False
        for line in apply_md.read_text(encoding="utf-8").splitlines():
            if line.startswith("## 1."):
                capture = True
                continue
            if capture and line.strip():
                apply_url = line.strip()
                break
    return fields, apply_url


def _resume_path(pkg_dir: Path) -> Path | None:
    """Prefer a real upload format if the user dropped one in; else the HTML export."""
    for name in ("resume.pdf", "resume.docx", "resume.html"):
        p = pkg_dir / name
        if p.exists():
            return p
    return None


class Submitter(ABC):
    """Submits one prepared application folder."""

    @abstractmethod
    def submit(self, pkg_dir: Path, live: bool = False) -> SubmissionResult: ...


class PlaywrightSubmitter(Submitter):
    """Real browser automation. Requires the `submit` extra + `playwright install`."""

    def __init__(self, headless: bool | None = None):
        # Headed by default so you can watch/intervene; headless for batch/live.
        self.headless = headless if headless is not None else (os.getenv("EXECJOBS_HEADLESS") == "1")

    def submit(self, pkg_dir: Path, live: bool = False) -> SubmissionResult:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return SubmissionResult(
                slug=pkg_dir.name, apply_url="", status="error",
                message="Playwright not installed. Run: pip install -e \".[submit]\" "
                        "&& playwright install chromium",
            )

        fields, apply_url = _load_package(pkg_dir)
        if not apply_url or apply_url.startswith("("):
            return SubmissionResult(
                slug=pkg_dir.name, apply_url=apply_url, status="skipped",
                message="No direct apply URL for this role (it's a lead, not a posting).",
            )

        resume = _resume_path(pkg_dir)
        result = SubmissionResult(slug=pkg_dir.name, apply_url=apply_url, status="filled", live=live)
        user_data = os.getenv("PLAYWRIGHT_USER_DATA_DIR")

        with sync_playwright() as pw:
            if user_data:
                ctx = pw.chromium.launch_persistent_context(user_data, headless=self.headless)
                page = ctx.pages[0] if ctx.pages else ctx.new_page()
                browser = None
            else:
                browser = pw.chromium.launch(headless=self.headless)
                ctx = browser.new_context()
                page = ctx.new_page()
            try:
                page.goto(apply_url, wait_until="domcontentloaded", timeout=45000)
                self._fill_form(page, fields, resume, result)
                shot = pkg_dir / "submission_preview.png"
                page.screenshot(path=str(shot), full_page=True)
                result.screenshot = str(shot)

                if live:
                    if self._click_submit(page):
                        page.wait_for_timeout(3000)
                        page.screenshot(path=str(pkg_dir / "submission_confirmation.png"), full_page=True)
                        result.status = "submitted"
                        result.message = "Submit clicked. Verify the confirmation screenshot."
                    else:
                        result.status = "filled"
                        result.message = "Form filled, but no submit button was confidently identified."
                else:
                    result.message = ("REVIEW MODE: form filled, not submitted. "
                                      "Re-run with --live to submit.")
            except Exception as exc:  # noqa: BLE001
                result.status = "error"
                result.message = f"{type(exc).__name__}: {exc}"
            finally:
                ctx.close()
                if browser:
                    browser.close()

        _write_log(pkg_dir, result)
        return result

    @staticmethod
    def _fill_form(page, fields: dict, resume: Path | None, result: SubmissionResult) -> None:
        inputs = page.query_selector_all("input, textarea, select")
        for el in inputs:
            itype = (el.get_attribute("type") or "").lower()
            if itype in ("hidden", "checkbox", "radio", "button", "submit"):
                if itype == "file" and resume:
                    try:
                        el.set_input_files(str(resume)); result.filled_fields["__resume__"] = resume.name
                    except Exception:  # noqa: BLE001
                        pass
                continue
            if itype == "file" and resume:
                try:
                    el.set_input_files(str(resume)); result.filled_fields["__resume__"] = resume.name
                except Exception:  # noqa: BLE001
                    pass
                continue
            ident = " ".join(filter(None, [
                el.get_attribute("name"), el.get_attribute("id"),
                el.get_attribute("aria-label"), el.get_attribute("placeholder"),
            ]))
            key = match_field(ident)
            if key and fields.get(key):
                try:
                    el.fill(fields[key]); result.filled_fields[key] = fields[key]
                except Exception:  # noqa: BLE001
                    result.unmatched_fields.append(ident or "<unnamed>")
            elif ident:
                result.unmatched_fields.append(ident)

    @staticmethod
    def _click_submit(page) -> bool:
        for sel in ("button[type=submit]", "input[type=submit]",
                    "button:has-text('Submit')", "button:has-text('Apply')",
                    "button:has-text('Send application')"):
            try:
                btn = page.query_selector(sel)
                if btn:
                    btn.click()
                    return True
            except Exception:  # noqa: BLE001
                continue
        return False


def _write_log(pkg_dir: Path, result: SubmissionResult) -> None:
    log = pkg_dir / "submission_log.json"
    history = []
    if log.exists():
        try:
            history = json.loads(log.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            history = []
    history.append(result.to_dict())
    log.write_text(json.dumps(history, indent=2), encoding="utf-8")
