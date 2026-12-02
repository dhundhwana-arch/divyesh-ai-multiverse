#!/usr/bin/env python3
"""Single-command isolated test runner for DIVYESH AI MULTIVERSE (stdlib unittest)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

SUITES: list[tuple[str, Path, Path]] = [
    ("Repository Integrity", REPO_ROOT / "tests", REPO_ROOT),
    (
        "AI-001: Artificial Intelligence Fundamentals",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/01-artificial-intelligence-fundamentals/tests",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/01-artificial-intelligence-fundamentals",
    ),
    (
        "AI-002: Symbolic AI",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/02-symbolic-ai/tests",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/02-symbolic-ai",
    ),
    (
        "AI-003: Knowledge Representation",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/03-knowledge-representation/tests",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/03-knowledge-representation",
    ),
    (
        "AI-004: Expert Systems",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/04-expert-systems/tests",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/04-expert-systems",
    ),
    (
        "AI-005: Search Algorithms",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/05-search-algorithms/tests",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/05-search-algorithms",
    ),
    (
        "AI-006: Adversarial Search & Game-Playing Agents",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/06-adversarial-search-game-playing-agents/tests",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/06-adversarial-search-game-playing-agents",
    ),
    (
        "AI-007: Constraint Satisfaction Problems (CSPs)",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/07-constraint-satisfaction-problems/tests",
        REPO_ROOT / "domains/01-artificial-intelligence/fundamentals/07-constraint-satisfaction-problems",
    ),
]


def main() -> int:
    overall_ok = True
    for label, test_dir, topic_root in SUITES:
        print(f"\n=== Running Suite: {label} ===", flush=True)
        env = os.environ.copy()
        pythonpath_entries = [str(topic_root)]
        if topic_root != REPO_ROOT:
            pythonpath_entries.append(str(REPO_ROOT))
        env["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)

        cmd = [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            str(test_dir),
            "-t",
            str(topic_root),
            "-p",
            "test_*.py",
            "-v",
        ]
        completed = subprocess.run(cmd, env=env, cwd=str(topic_root), check=False)
        if completed.returncode != 0:
            overall_ok = False

    print("\n" + ("ALL SUITES PASSED." if overall_ok else "ONE OR MORE SUITES FAILED."), flush=True)
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
