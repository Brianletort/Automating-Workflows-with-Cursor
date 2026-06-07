import pytest

from execjobs import llm
from execjobs.autofill import build_package
from execjobs.config import load_profile
from execjobs.models import JobPosting, MatchResult


def test_polish_unavailable_without_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert llm.is_available() is False
    job = JobPosting(title="Chief AI Officer", company="Acme")
    with pytest.raises(llm.LLMUnavailable):
        llm.polish_cover_letter(load_profile(), job, "base letter")


class _FakeBlock:
    type = "text"

    def __init__(self, text):
        self.text = text


class _FakeMessage:
    def __init__(self, text):
        self.content = [_FakeBlock(text)]


class _FakeClient:
    """Records the call and returns canned text — no network."""

    def __init__(self):
        self.last_kwargs = None
        self.messages = self

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        return _FakeMessage("Polished cover letter for the role.")


def test_polish_uses_injected_client_and_model():
    fake = _FakeClient()
    job = JobPosting(title="Chief Data Officer", company="Globex",
                     description="enterprise data governance")
    out = llm.polish_cover_letter(load_profile(), job, "draft", client=fake)
    assert out.strip() == "Polished cover letter for the role."
    assert fake.last_kwargs["model"] == "claude-opus-4-8"
    # The job and draft must reach the prompt so facts are preserved.
    sent = fake.last_kwargs["messages"][0]["content"]
    assert "Globex" in sent and "draft" in sent


def test_build_package_without_llm_uses_template(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    profile = load_profile()
    job = JobPosting(title="Chief AI Officer", company="Hooli",
                     description="enterprise AI strategy")
    pkg = build_package(MatchResult(job, 90, [], []), profile, use_llm=False)
    # Deterministic template signature line is present; no network was needed.
    assert "Dear Hooli Hiring Committee" in pkg.cover_letter


def test_build_package_with_llm_falls_back_when_unavailable(monkeypatch, capsys):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    profile = load_profile()
    job = JobPosting(title="Chief AI Officer", company="Hooli")
    pkg = build_package(MatchResult(job, 90, [], []), profile, use_llm=True)
    # Falls back to the template and prints a skip note rather than raising.
    assert "Dear Hooli Hiring Committee" in pkg.cover_letter
    assert "polish skipped" in capsys.readouterr().out
