#!/usr/bin/env python3
"""Single-command launcher for the AI-004 Expert Systems Lab."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AI_004_DIR = (
    REPO_ROOT
    / "domains"
    / "01-artificial-intelligence"
    / "fundamentals"
    / "04-expert-systems"
)

for path in (str(AI_004_DIR), str(REPO_ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)

from projects.expert_systems_lab.cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
