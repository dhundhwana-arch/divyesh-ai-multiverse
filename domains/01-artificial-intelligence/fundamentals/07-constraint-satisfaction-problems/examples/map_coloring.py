#!/usr/bin/env python3
"""Example 1: Australia Map Coloring CSP (3-color satisfiable vs 2-color unsatisfiable)."""

from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
if str(TOPIC_ROOT) not in sys.path:
    sys.path.insert(0, str(TOPIC_ROOT))

from code.backtracking import solve_backtracking
from code.csp_model import CSP, binary_constraint

AUSTRALIA_REGIONS = ("WA", "NT", "SA", "Q", "NSW", "V", "T")
AUSTRALIA_BORDERS = (
    ("WA", "NT"), ("WA", "SA"),
    ("NT", "SA"), ("NT", "Q"),
    ("SA", "Q"), ("SA", "NSW"), ("SA", "V"),
    ("Q", "NSW"), ("NSW", "V"),
)


def build_australia_map_csp(colors: tuple[str, ...] = ("Red", "Green", "Blue")) -> CSP:
    domains = {r: colors for r in AUSTRALIA_REGIONS}
    constraints = [
        binary_constraint(a, b, lambda x, y: x != y, name=f"{a}!={b}")
        for a, b in AUSTRALIA_BORDERS
    ]
    return CSP(AUSTRALIA_REGIONS, domains, constraints)


if __name__ == "__main__":
    csp3 = build_australia_map_csp(("Red", "Green", "Blue"))
    sol3 = solve_backtracking(csp3, variable_ordering="mrv_degree", value_ordering="lcv", inference="ac3")
    print("Example 1: Australia Map Coloring (3 Colors)")
    print(f"  Solved: {sol3.solved} | Valid: {csp3.validate_solution(sol3.assignment)} | Nodes: {sol3.stats.nodes_visited}")
    print(f"  Assignment: {sol3.assignment}")

    csp2 = build_australia_map_csp(("Red", "Green"))
    sol2 = solve_backtracking(csp2, variable_ordering="mrv", inference="ac3")
    print("Australia Map Coloring (2 Colors — contains odd triangle WA-NT-SA, provably unsatisfiable)")
    print(f"  Solved: {sol2.solved} | Notes: {sol2.notes}")
