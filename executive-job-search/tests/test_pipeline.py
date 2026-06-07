import json

from execjobs import tracker
from execjobs.autofill import (
    _split_name,
    build_autofill_fields,
    build_package,
    write_package,
)
from execjobs.config import load_profile
from execjobs.models import JobPosting, MatchResult
from execjobs.scoring import score_posting
from execjobs.sources.seed import SeedSource


def test_seed_source_returns_postings():
    postings = SeedSource().fetch({"target_titles": ["Chief Data Officer"]})
    assert len(postings) >= 1
    assert all(p.source == "seed" for p in postings)


def test_split_name_handles_honorifics_and_suffixes():
    assert _split_name("Dr. D. Brian Letort, Ph.D.") == ("Brian", "Letort")
    assert _split_name("Jane Smith") == ("Jane", "Smith")
    assert _split_name("Madonna") == ("Madonna", "")


def test_autofill_fields_populated():
    profile = load_profile()
    job = JobPosting(title="Chief AI Officer", company="Acme")
    fields = build_autofill_fields(profile, job)
    assert fields["email"]
    assert fields["role_applying_for"] == "Chief AI Officer"
    assert fields["target_company"] == "Acme"


def test_write_package_creates_artifacts(tmp_path):
    profile = load_profile()
    job = JobPosting(title="Chief Data Officer", company="Acme Corp",
                     description="data governance", comp_max=700000)
    match = score_posting(job, {"target_titles": ["Chief Data Officer"],
                                "min_total_comp": 600000}, profile)
    pkg = build_package(match, profile)
    dest = write_package(pkg, out_dir=tmp_path)
    assert (dest / "resume.md").exists()
    assert (dest / "cover_letter.txt").exists()
    assert (dest / "APPLY.md").exists()
    fields = json.loads((dest / "autofill.json").read_text())
    assert fields["target_company"] == "Acme Corp"


def test_tracker_preserves_status_on_reupsert(tmp_path):
    job = JobPosting(title="Chief Data Officer", company="Acme")
    match = MatchResult(job, 90, [], [])
    tracker.upsert([match], path=tmp_path)
    assert tracker.set_status("Acme", "Chief Data Officer", "applied", path=tmp_path)
    # Re-run should not reset the status back to "prepared".
    tracker.upsert([match], path=tmp_path)
    db = tracker.load(path=tmp_path)
    row = next(iter(db["rows"].values()))
    assert row["status"] == "applied"


def test_job_slug_is_filesystem_safe():
    job = JobPosting(title="Chief Data & AI Officer", company="Acme/Globex, Inc.")
    slug = job.slug()
    assert "/" not in slug and " " not in slug and "," not in slug
    assert slug
