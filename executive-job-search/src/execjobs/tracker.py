"""Application tracker — a durable record of every role prepared.

Stored as output/tracker.json (machine-readable) and rendered to output/tracker.md
(human-readable). Status defaults to "prepared"; you update it as you apply and
interview. Re-running the pipeline updates existing rows by (company, title) key
without clobbering a status you've already set.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from .config import OUTPUT_DIR
from .models import MatchResult

STATUS_ORDER = ["prepared", "applied", "screening", "interview", "offer", "rejected", "passed"]


def _key(company: str, title: str) -> str:
    return f"{company.strip().lower()}::{title.strip().lower()}"


def load(path: Path | None = None) -> dict:
    p = (path or OUTPUT_DIR) / "tracker.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"rows": {}}


def upsert(results: list[MatchResult], path: Path | None = None) -> dict:
    """Add/refresh rows for the given matches, preserving existing statuses."""
    db = load(path)
    rows = db["rows"]
    today = date.today().isoformat()
    for r in results:
        k = _key(r.posting.company, r.posting.title)
        existing = rows.get(k, {})
        rows[k] = {
            "company": r.posting.company,
            "title": r.posting.title,
            "score": r.score,
            "source": r.posting.source,
            "url": r.posting.url,
            "location": r.posting.location,
            "status": existing.get("status", "prepared"),
            "first_seen": existing.get("first_seen", today),
            "last_updated": today,
            "notes": existing.get("notes", r.posting.notes),
        }
    save(db, path)
    return db


def save(db: dict, path: Path | None = None) -> None:
    base = path or OUTPUT_DIR
    base.mkdir(parents=True, exist_ok=True)
    (base / "tracker.json").write_text(json.dumps(db, indent=2), encoding="utf-8")
    (base / "tracker.md").write_text(render_markdown(db), encoding="utf-8")


def set_status(company: str, title: str, status: str, path: Path | None = None) -> bool:
    db = load(path)
    k = _key(company, title)
    if k not in db["rows"]:
        return False
    db["rows"][k]["status"] = status
    db["rows"][k]["last_updated"] = date.today().isoformat()
    save(db, path)
    return True


def render_markdown(db: dict) -> str:
    rows = sorted(db.get("rows", {}).values(), key=lambda r: r.get("score", 0), reverse=True)
    lines = ["# Application Tracker", "", f"Total roles tracked: **{len(rows)}**", ""]
    lines.append("| Score | Role | Company | Status | Source | Link |")
    lines.append("| ---: | --- | --- | --- | --- | --- |")
    for r in rows:
        link = f"[apply]({r['url']})" if r.get("url") else ""
        lines.append(
            f"| {r.get('score','')} | {r['title']} | {r['company']} "
            f"| {r.get('status','')} | {r.get('source','')} | {link} |"
        )
    lines.append("")
    return "\n".join(lines)
