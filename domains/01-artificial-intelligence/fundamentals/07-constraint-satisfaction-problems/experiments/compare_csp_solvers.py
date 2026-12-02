#!/usr/bin/env python3
"""Reproducible comparison of 5 CSP backtracking configurations on identical problem instances."""

from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
if str(TOPIC_ROOT) not in sys.path:
    sys.path.insert(0, str(TOPIC_ROOT))

from code.backtracking import solve_backtracking
from code.csp_model import CSP, binary_constraint
from examples.exam_timetabling import build_exam_timetabling_csp
from examples.map_coloring import build_australia_map_csp
from examples.sudoku_csp import SAMPLE_SUDOKU, build_sudoku_csp


def build_n_queens_csp(n: int = 8) -> CSP:
    """Classic N-Queens CSP (1 variable per column, domain = row 0..n-1)."""
    variables = [f"Q{c}" for c in range(n)]
    domains = {v: tuple(range(n)) for v in variables}
    constraints = []
    for c1 in range(n):
        for c2 in range(c1 + 1, n):
            diff = c2 - c1
            constraints.append(
                binary_constraint(
                    f"Q{c1}",
                    f"Q{c2}",
                    lambda r1, r2, d=diff: r1 != r2 and abs(r1 - r2) != d,
                    name=f"queens({c1},{c2})",
                )
            )
    return CSP(variables, domains, constraints)


CONFIGS = (
    ("Plain Backtracking", dict(variable_ordering="first", value_ordering="natural", inference="none")),
    ("BT + MRV", dict(variable_ordering="mrv", value_ordering="natural", inference="none")),
    ("BT + MRV + LCV", dict(variable_ordering="mrv", value_ordering="lcv", inference="none")),
    ("BT + Forward Checking", dict(variable_ordering="first", value_ordering="natural", inference="forward_checking")),
    ("BT + AC-3 (MAC)", dict(variable_ordering="first", value_ordering="natural", inference="ac3")),
    ("BT + MRV + LCV + AC-3", dict(variable_ordering="mrv_degree", value_ordering="lcv", inference="ac3")),
)


def run_benchmark() -> None:
    instances = [
        ("Australia Map Coloring (3 colors)", build_australia_map_csp()),
        ("8-Queens CSP", build_n_queens_csp(8)),
        ("Exam Timetabling (6 exams)", build_exam_timetabling_csp()),
        ("9x9 Sudoku (AC-3/FC vs Plain capped at 10k nodes)", build_sudoku_csp(SAMPLE_SUDOKU)),
    ]

    print("AI-007 Reproducible Experiment: CSP Solver Configuration Comparison")
    print("Note: Runtime (ms) is hardware-dependent; compare nodes, backtracks, and constraint_checks.")
    print("=" * 98)

    for title, csp in instances:
        print(f"\nInstance: {title}")
        for label, kwargs in CONFIGS:
            sol = solve_backtracking(csp, max_nodes=10_000, **kwargs)
            valid = csp.validate_solution(sol.assignment) if sol.solved else False
            s = sol.stats
            print(
                f"  {label:<24s} | solved={str(sol.solved):<5s} | valid={str(valid):<5s} | "
                f"nodes={s.nodes_visited:<6d} | backtracks={s.backtracks:<5d} | "
                f"checks={s.constraint_checks:<7d} | pruned={s.pruned_values:<5d} | {s.runtime_ms:6.2f} ms"
            )
    print("=" * 98)


if __name__ == "__main__":
    run_benchmark()
