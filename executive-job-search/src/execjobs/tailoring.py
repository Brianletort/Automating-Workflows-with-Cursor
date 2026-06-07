"""Generate a tailored resume and cover letter for a specific role.

Tailoring is deterministic and template-based (no LLM call required), so it runs
offline and is fully testable:

  * Bullets are re-ranked by how well their tags overlap the job description, so the
    most relevant accomplishments float to the top of each role.
  * The summary line is lightly customized with the target title and company.
  * The cover letter pulls the candidate's top matching themes for this role.

If you later want LLM-polished prose, swap `render_cover_letter` for a call to the
Claude API — the structured inputs here are already the right shape for that.
"""

from __future__ import annotations

from .models import JobPosting

# Maps a tag to the keywords whose presence in a job description boosts that tag.
_TAG_SIGNALS = {
    "ai": ["ai", "artificial intelligence", "genai", "llm", "machine learning"],
    "data": ["data", "analytics", "governance", "mdm", "master data"],
    "governance": ["governance", "risk", "compliance", "policy", "ai act"],
    "platform": ["platform", "engineering", "infrastructure", "mlops"],
    "architecture": ["architecture", "architect", "modernization", "integration"],
    "strategy": ["strategy", "roadmap", "operating model", "transformation"],
    "executive": ["executive", "board", "c-suite", "leadership", "p&l"],
    "infrastructure": ["infrastructure", "data center", "gpu", "compute", "cloud"],
    "impact": ["savings", "roi", "efficiency", "scale"],
    "genai": ["genai", "agentic", "rag", "generative"],
    "mlops": ["mlops", "ml ops", "model", "pipeline"],
    "patent": ["patent", "ip", "innovation"],
    "advisory": ["advisory", "advise", "stakeholder", "executive"],
    "operating-model": ["operating model", "intake", "council", "framework"],
    "modernization": ["modernization", "legacy", "migration"],
    "portfolio": ["portfolio", "budget", "investment"],
    "budget": ["budget", "p&l", "investment", "cost"],
    "enablement": ["training", "adoption", "enablement", "upskilling"],
    "innovation": ["innovation", "research", "patent", "prototype"],
}


def _bullet_relevance(tags: list[str], desc_low: str) -> int:
    score = 0
    for tag in tags:
        for kw in _TAG_SIGNALS.get(tag, [tag]):
            if kw in desc_low:
                score += 1
                break
    return score


def tailor_experience(profile: dict, job: JobPosting) -> list[dict]:
    """Return experience blocks with bullets re-ranked for this job."""
    desc_low = (job.title + " " + job.description).lower()
    tailored = []
    for exp in profile.get("experience", []):
        bullets = exp.get("bullets", [])
        ranked = sorted(
            bullets,
            key=lambda b: _bullet_relevance(b.get("tags", []), desc_low),
            reverse=True,
        )
        tailored.append({**exp, "bullets": ranked})
    return tailored


def render_resume(profile: dict, job: JobPosting) -> str:
    """Render a tailored resume as Markdown."""
    c = profile.get("contact", {})
    lines: list[str] = []
    lines.append(f"# {profile.get('name','')}")
    lines.append(f"*{profile.get('headline','')}*")
    lines.append("")
    contact_bits = [c.get("location"), c.get("phone"), c.get("email"),
                    c.get("linkedin"), c.get("website")]
    lines.append(" | ".join(b for b in contact_bits if b))
    lines.append("")
    lines.append(f"> **Targeting: {job.title} — {job.company}**")
    lines.append("")
    lines.append("## Executive Summary")
    lines.append(profile.get("summary", "").strip())
    lines.append("")

    lines.append("## Core Capabilities")
    lines.append(" • ".join(profile.get("skills", [])))
    lines.append("")

    lines.append("## Executive Experience")
    for exp in tailor_experience(profile, job):
        lines.append(f"### {exp.get('title','')} — {exp.get('company','')}  ")
        lines.append(f"*{exp.get('dates','')}*  ")
        if exp.get("context"):
            lines.append(f"{exp['context']}")
        for b in exp.get("bullets", []):
            lines.append(f"- {b.get('text','')}")
        lines.append("")

    if profile.get("education"):
        lines.append("## Education")
        for e in profile["education"]:
            lines.append(f"- {e}")
        lines.append("")

    if profile.get("extras"):
        lines.append("## Thought Leadership, Patents & Academia")
        for e in profile["extras"]:
            lines.append(f"- {e}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_resume_html(profile: dict, job: JobPosting) -> str:
    """Convert the tailored Markdown resume to a clean, printable HTML document.

    ATS forms want PDF/DOCX; this HTML opens in any browser and prints to PDF, giving
    you an uploadable artifact without extra dependencies.
    """
    md = render_resume(profile, job)
    body: list[str] = []
    in_list = False

    def close_list():
        nonlocal in_list
        if in_list:
            body.append("</ul>")
            in_list = False

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line:
            close_list()
            continue
        if line.startswith("### "):
            close_list(); body.append(f"<h3>{_esc(line[4:])}</h3>")
        elif line.startswith("## "):
            close_list(); body.append(f"<h2>{_esc(line[3:])}</h2>")
        elif line.startswith("# "):
            close_list(); body.append(f"<h1>{_esc(line[2:])}</h1>")
        elif line.startswith("> "):
            close_list(); body.append(f"<blockquote>{_esc(line[2:])}</blockquote>")
        elif line.startswith("- "):
            if not in_list:
                body.append("<ul>"); in_list = True
            body.append(f"<li>{_esc(line[2:])}</li>")
        elif line.startswith("*") and line.endswith("*"):
            close_list(); body.append(f"<p class='subtitle'>{_esc(line.strip('*'))}</p>")
        else:
            close_list(); body.append(f"<p>{_esc(line)}</p>")
    close_list()

    name = _esc(profile.get("name", "Resume"))
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>{name}</title><style>"
        "body{font-family:Georgia,serif;max-width:780px;margin:40px auto;line-height:1.45;color:#1a1a1a}"
        "h1{margin-bottom:0;font-size:26px}h2{border-bottom:2px solid #333;padding-bottom:4px;margin-top:26px}"
        "h3{margin-bottom:0}.subtitle{color:#555;margin-top:2px}"
        "blockquote{background:#f4f6f8;border-left:4px solid #0a66c2;margin:14px 0;padding:8px 14px;font-style:italic}"
        "ul{margin-top:6px}li{margin-bottom:4px}"
        "</style></head><body>" + "\n".join(body) + "</body></html>\n"
    )


def _esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def render_cover_letter(profile: dict, job: JobPosting) -> str:
    """Render a tailored cover letter as plain text."""
    name = profile.get("name", "")
    c = profile.get("contact", {})
    desc_low = (job.title + " " + job.description).lower()

    # Pull the three most relevant accomplishment lines across all roles.
    scored: list[tuple[int, str]] = []
    for exp in profile.get("experience", []):
        for b in exp.get("bullets", []):
            scored.append((_bullet_relevance(b.get("tags", []), desc_low), b.get("text", "")))
    scored.sort(key=lambda t: t[0], reverse=True)
    highlights = [text for _, text in scored[:3] if text]

    company = job.company
    title = job.title

    para_highlights = "\n".join(f"  • {h}" for h in highlights)

    return f"""{name}
{c.get('location','')} | {c.get('phone','')} | {c.get('email','')}
{c.get('linkedin','')}

Dear {company} Hiring Committee,

I am writing to express my interest in the {title} role at {company}. As a
{profile.get('current_title','senior technology executive')} with {profile.get('years_experience','25')}+
years leading enterprise AI and data transformation across global infrastructure,
defense, and Fortune 500 environments, I bring directly relevant experience to this
mandate.

A few accomplishments most relevant to what {company} is building:

{para_highlights}

I would welcome the opportunity to discuss how I can help {company} turn AI from
isolated experimentation into a governed, scalable enterprise capability — and to
align AI strategy with operational, financial, and business priorities at the
executive level.

Thank you for your consideration.

Sincerely,
{name}
"""
