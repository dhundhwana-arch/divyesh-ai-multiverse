#!/usr/bin/env python3
"""Single-command launcher for the AI-002 Symbolic AI Reasoning Laboratory."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AI_002_DIR = (
    REPO_ROOT
    / "domains"
    / "01-artificial-intelligence"
    / "fundamentals"
    / "02-symbolic-ai"
)

for path in (str(REPO_ROOT), str(AI_002_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

from projects.symbolic_ai_lab.cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
