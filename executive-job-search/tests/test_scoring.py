from execjobs.config import load_criteria, load_profile
from execjobs.models import JobPosting
from execjobs.scoring import score_posting, shortlist


def _criteria():
    return load_criteria()


def _profile():
    return load_profile()


def test_excluded_title_scores_zero():
    job = JobPosting(title="Data Engineer", company="Acme", description="AI platform")
    res = score_posting(job, _criteria(), _profile())
    assert res.score == 0
    assert any("Excluded" in f for f in res.flags)


def test_strong_match_scores_high():
    job = JobPosting(
        title="Chief AI Officer",
        company="Globex",
        location="Remote",
        description=(
            "Own enterprise AI strategy, AI governance, operating model, MLOps, GenAI "
            "and platform engineering across the data center footprint."
        ),
        comp_max=800000,
    )
    res = score_posting(job, _criteria(), _profile())
    assert res.score >= 80
    assert any("Title matches" in r for r in res.reasons)


def test_below_comp_floor_is_flagged_not_excluded():
    job = JobPosting(
        title="Chief Data Officer",
        company="SmallCo",
        description="data governance analytics",
        comp_max=200000,
    )
    res = score_posting(job, _criteria(), _profile())
    assert any("Below comp floor" in f for f in res.flags)
    assert res.score > 0  # still scored on title/keywords/seniority


def test_unknown_comp_gets_partial_credit():
    job = JobPosting(title="Chief Technology Officer", company="X", description="AI strategy")
    res = score_posting(job, _criteria(), _profile())
    assert any("not disclosed" in f for f in res.flags)


def test_shortlist_filters_and_sorts():
    crit = _criteria()
    prof = _profile()
    jobs = [
        JobPosting(title="Chief AI Officer", company="A", comp_max=900000,
                   description="enterprise AI governance MLOps platform GenAI agentic"),
        JobPosting(title="Software Engineer", company="B", description="python"),
        JobPosting(title="Chief Data Officer", company="C", comp_max=700000,
                   description="data governance"),
    ]
    results = shortlist(jobs, crit, prof)
    titles = [r.posting.title for r in results]
    assert "Software Engineer" not in titles
    assert results == sorted(results, key=lambda r: r.score, reverse=True)
