from execjobs.config import load_profile
from execjobs.models import JobPosting
from execjobs.tailoring import render_cover_letter, render_resume, tailor_experience


def test_resume_includes_target_and_name():
    profile = load_profile()
    job = JobPosting(title="Chief Data Officer", company="Initech",
                     description="data governance MDM analytics")
    resume = render_resume(profile, job)
    assert "Chief Data Officer" in resume
    assert "Initech" in resume
    assert profile["name"] in resume


def test_tailoring_reranks_bullets_by_relevance():
    profile = load_profile()
    # A data-heavy description should float data/governance bullets up.
    data_job = JobPosting(title="Chief Data Officer", company="X",
                          description="data governance mdm master data analytics quality")
    blocks = tailor_experience(profile, data_job)
    # Find the Digital Realty block and confirm a data bullet is ranked above an
    # infrastructure-only one is not guaranteed, but the top bullet should be data-relevant.
    dr = next(b for b in blocks if b["company"] == "Digital Realty")
    top = dr["bullets"][0]["text"].lower()
    assert any(k in top for k in ("data", "mdm", "governance"))


def test_cover_letter_mentions_company_and_role():
    profile = load_profile()
    job = JobPosting(title="Chief AI Officer", company="Hooli",
                     description="enterprise AI strategy governance")
    letter = render_cover_letter(profile, job)
    assert "Hooli" in letter
    assert "Chief AI Officer" in letter
    assert profile["contact"]["email"] in letter
