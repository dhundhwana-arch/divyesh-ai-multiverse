#!/usr/bin/env python3
"""Single-command launcher for the AI-001 Interactive AI Concepts Explorer."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AI_001_DIR = (
    REPO_ROOT
    / "domains"
    / "01-artificial-intelligence"
    / "fundamentals"
    / "01-artificial-intelligence-fundamentals"
)

for path in (str(REPO_ROOT), str(AI_001_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

from projects.ai_fundamentals_lab.cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
