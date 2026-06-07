"""Loading of candidate profile and search criteria from YAML."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

# Repo-relative defaults so the tool runs from anywhere.
PKG_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROFILE = PKG_ROOT / "config" / "profile.yaml"
DEFAULT_CRITERIA = PKG_ROOT / "config" / "search_criteria.yaml"
DATA_DIR = PKG_ROOT / "data"
OUTPUT_DIR = PKG_ROOT / "output"


def _load_yaml(path: str | os.PathLike[str]) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def load_profile(path: str | os.PathLike[str] | None = None) -> dict[str, Any]:
    return _load_yaml(path or DEFAULT_PROFILE)


def load_criteria(path: str | os.PathLike[str] | None = None) -> dict[str, Any]:
    return _load_yaml(path or DEFAULT_CRITERIA)


def load_exec_firms() -> list[dict[str, Any]]:
    data = _load_yaml(DATA_DIR / "exec_search_firms.yaml")
    return data.get("firms", [])


def load_target_companies() -> list[dict[str, Any]]:
    data = _load_yaml(DATA_DIR / "target_companies.yaml")
    return data.get("companies", [])
