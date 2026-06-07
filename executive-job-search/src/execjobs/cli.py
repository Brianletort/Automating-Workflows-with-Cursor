"""Command-line interface.

    python -m execjobs run                 # full pipeline (default sources)
    python -m execjobs run --sources seed exec_search
    python -m execjobs search              # gather + score, print table, no files
    python -m execjobs track               # show the tracker
    python -m execjobs status --company X --title Y --set applied
"""

from __future__ import annotations

import argparse
import sys

from . import tracker
from .config import load_criteria, load_profile
from .pipeline import run as run_pipeline
from .scoring import shortlist
from .sources import ALL_SOURCES, gather

DEFAULT_SOURCES = ["seed", "aggregator", "exec_search", "company_pages"]


def _print_matches(matches) -> None:
    if not matches:
        print("No roles met the threshold. Lower min_score or add sources/seed data.")
        return
    print(f"\n{'Score':>5}  {'Role':<48} {'Company':<32} Source")
    print("-" * 100)
    for m in matches:
        print(f"{m.score:>5}  {m.posting.title[:47]:<48} "
              f"{m.posting.company[:31]:<32} {m.posting.source}")


def cmd_run(args) -> int:
    run_pipeline(sources=args.sources, prepare=not args.no_prepare)
    return 0


def cmd_search(args) -> int:
    profile = load_profile()
    criteria = load_criteria()
    postings = gather(args.sources, criteria)
    matches = shortlist(postings, criteria, profile)
    _print_matches(matches)
    if args.verbose:
        for m in matches:
            print(f"\n## {m.score} — {m.posting.title} @ {m.posting.company}")
            for r in m.reasons:
                print(f"   + {r}")
            for f in m.flags:
                print(f"   ! {f}")
    return 0


def cmd_track(args) -> int:
    db = tracker.load()
    print(tracker.render_markdown(db))
    return 0


def cmd_status(args) -> int:
    ok = tracker.set_status(args.company, args.title, args.set)
    if not ok:
        print(f"No tracked row for {args.company} / {args.title}.", file=sys.stderr)
        return 1
    print(f"Updated {args.company} / {args.title} -> {args.set}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="execjobs", description="Executive job-search toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)

    src_help = f"sources to use (choices: {', '.join(ALL_SOURCES)})"

    pr = sub.add_parser("run", help="gather, score, prepare drafts, update tracker")
    pr.add_argument("--sources", nargs="+", default=DEFAULT_SOURCES, help=src_help)
    pr.add_argument("--no-prepare", action="store_true", help="score only; skip writing drafts")
    pr.set_defaults(func=cmd_run)

    ps = sub.add_parser("search", help="gather + score, print a table only")
    ps.add_argument("--sources", nargs="+", default=DEFAULT_SOURCES, help=src_help)
    ps.add_argument("-v", "--verbose", action="store_true", help="show reasons/flags")
    ps.set_defaults(func=cmd_search)

    pt = sub.add_parser("track", help="print the application tracker")
    pt.set_defaults(func=cmd_track)

    pst = sub.add_parser("status", help="set the status of a tracked role")
    pst.add_argument("--company", required=True)
    pst.add_argument("--title", required=True)
    pst.add_argument("--set", required=True, help="new status, e.g. applied/interview")
    pst.set_defaults(func=cmd_status)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
