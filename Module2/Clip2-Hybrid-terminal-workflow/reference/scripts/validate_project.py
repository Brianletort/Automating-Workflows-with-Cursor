################################################################################################################
# scripts/validate_project.py
# Project validation script for the WorkflowOps Demo App. This is the
# reference "after" version - the one we expect Cursor to converge to
# during the Module 2 Clip 2 demo. It runs three checks in order, prints
# a one-line verdict per check, and exits 0 only when everything passes.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import List, Tuple
################################################################################################################


################################################################################################################
# Step 2 - Resolve the project root
# Run from anywhere by walking up from this script's location.
################################################################################################################
PROJECT_ROOT = Path(__file__).resolve().parents[1]
################################################################################################################


################################################################################################################
# Step 3 - Check 1: required files exist
# These are the files every clip-level snapshot of the app must ship.
################################################################################################################
REQUIRED_FILES = [
    "app/main.py",
    "app/routes/tasks.py",
    "app/services/tasks.py",
    "data/seed_tasks.json",
    "tests/test_tasks_api.py",
]


def check_required_files() -> Tuple[bool, str]:
    missing = [rel for rel in REQUIRED_FILES if not (PROJECT_ROOT / rel).exists()]
    if missing:
        return False, f"missing files: {', '.join(missing)}"
    return True, f"{len(REQUIRED_FILES)} required files present"
################################################################################################################


################################################################################################################
# Step 4 - Check 2: README has the required section headings
# This is the one the demo deliberately breaks - the README that ships
# with the M2/C2 starting state is missing the "Run the tests" heading,
# so the validator catches it on first run.
################################################################################################################
REQUIRED_README_SECTIONS = [
    "## Quick start",
    "## Run the tests",
    "## Layout",
    "## Endpoints",
]


def check_readme_sections() -> Tuple[bool, str]:
    readme = PROJECT_ROOT / "README.md"
    if not readme.exists():
        return False, "README.md not found"
    body = readme.read_text(encoding="utf-8")
    missing = [section for section in REQUIRED_README_SECTIONS if section not in body]
    if missing:
        return False, f"README missing sections: {', '.join(missing)}"
    return True, f"{len(REQUIRED_README_SECTIONS)} README sections present"
################################################################################################################


################################################################################################################
# Step 5 - Check 3: pytest is green
# Capture exit code only; pytest already prints its own summary above.
################################################################################################################
def check_pytest() -> Tuple[bool, str]:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=PROJECT_ROOT,
        check=False,
    )
    if result.returncode == 0:
        return True, "pytest exited 0"
    return False, f"pytest exited {result.returncode}"
################################################################################################################


################################################################################################################
# Step 6 - Run every check and print a verdict
################################################################################################################
def main() -> int:
    checks = [
        ("Required files", check_required_files),
        ("README sections", check_readme_sections),
        ("pytest", check_pytest),
    ]
    results: List[Tuple[str, bool, str]] = []
    for name, fn in checks:
        ok, message = fn()
        results.append((name, ok, message))
        marker = "PASS" if ok else "FAIL"
        print(f"[{marker}] {name}: {message}")

    failed = [name for name, ok, _ in results if not ok]
    if failed:
        print(f"\nFAIL - {len(failed)} check(s) failed: {', '.join(failed)}")
        return 1
    print("\nOK - all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
################################################################################################################
