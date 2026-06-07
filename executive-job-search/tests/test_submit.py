from pathlib import Path

from execjobs import pipeline, tracker
from execjobs.submit import (
    Submitter,
    SubmissionResult,
    _load_package,
    match_field,
)


def test_match_field_priority_and_aliases():
    assert match_field("First Name") == "first_name"
    assert match_field("legal_last_name") == "last_name"
    assert match_field("Email Address") == "email"
    assert match_field("Mobile Phone") == "phone"
    assert match_field("LinkedIn Profile URL") == "linkedin"
    assert match_field("Current Employer") == "current_company"
    assert match_field("Are you authorized to work in the US?") == "work_authorization"
    assert match_field("Favorite color") is None
    # "first name" must win over the bare "name" rule.
    assert match_field("first name") == "first_name"


def test_load_package_reads_url_and_fields(tmp_path):
    (tmp_path / "autofill.json").write_text('{"email": "x@y.com"}', encoding="utf-8")
    (tmp_path / "APPLY.md").write_text(
        "# Apply\n\n## 1. Open the application\nhttps://jobs.example.com/apply\n\n"
        "## 2. Things\n- none\n",
        encoding="utf-8",
    )
    fields, url = _load_package(tmp_path)
    assert fields["email"] == "x@y.com"
    assert url == "https://jobs.example.com/apply"


class FakeSubmitter(Submitter):
    """Records what it was asked to do without touching a browser."""

    def __init__(self):
        self.calls: list[tuple[str, bool]] = []

    def submit(self, pkg_dir: Path, live: bool = False) -> SubmissionResult:
        self.calls.append((pkg_dir.name, live))
        return SubmissionResult(
            slug=pkg_dir.name,
            apply_url="https://example.com",
            status="submitted" if live else "filled",
            live=live,
            message="submitted" if live else "review",
        )


def test_apply_review_mode_does_not_mark_applied(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(tracker, "OUTPUT_DIR", tmp_path)
    fake = FakeSubmitter()
    results = pipeline.apply(sources=["seed"], min_score=70, live=False, submitter=fake)
    assert results and all(r.status == "filled" for r in results)
    # Review mode must not advance any tracker row to "applied".
    db = tracker.load(path=tmp_path)
    assert all(row["status"] != "applied" for row in db["rows"].values())


def test_apply_live_marks_applied(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(tracker, "OUTPUT_DIR", tmp_path)
    fake = FakeSubmitter()
    results = pipeline.apply(sources=["seed"], min_score=70, live=True, submitter=fake)
    assert results and all(r.live for r in results)
    db = tracker.load(path=tmp_path)
    assert any(row["status"] == "applied" for row in db["rows"].values())


def test_apply_skips_recruiter_leads(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(tracker, "OUTPUT_DIR", tmp_path)
    fake = FakeSubmitter()
    # exec_search produces leads (not submittable); none should be submitted.
    results = pipeline.apply(sources=["exec_search"], live=False, submitter=fake)
    assert results == []
    assert fake.calls == []
