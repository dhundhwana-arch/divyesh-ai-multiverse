#!/usr/bin/env python3
"""Example 2: 9x9 Sudoku formulated and solved as a binary CSP with AC-3 + MRV."""

from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
if str(TOPIC_ROOT) not in sys.path:
    sys.path.insert(0, str(TOPIC_ROOT))

from code.backtracking import solve_backtracking
from code.csp_model import CSP, binary_constraint

SAMPLE_SUDOKU = (
    "530070000"
    "600195000"
    "098000060"
    "800060003"
    "400803001"
    "700020006"
    "060000280"
    "000419005"
    "000080079"
)


def build_sudoku_csp(grid_81: str) -> CSP:
    """Build a 9x9 Sudoku CSP from an 81-char string ('0' or '.' for blanks)."""
    cleaned = "".join(ch for ch in grid_81 if not ch.isspace())
    if len(cleaned) != 81:
        raise ValueError(f"Sudoku grid must have 81 cells, got {len(cleaned)}.")

    variables = [f"r{r}c{c}" for r in range(9) for c in range(9)]
    domains: dict[str, tuple[int, ...]] = {}
    for idx, ch in enumerate(cleaned):
        var = variables[idx]
        if ch in ("0", "."):
            domains[var] = tuple(range(1, 10))
        elif "1" <= ch <= "9":
            domains[var] = (int(ch),)
        else:
            raise ValueError(f"Invalid Sudoku cell character {ch!r} at index {idx}.")

    # Build unique binary != constraints across every row, column, and 3x3 box
    pairs: set[tuple[str, str]] = set()
    for r in range(9):
        row_vars = [f"r{r}c{c}" for c in range(9)]
        for i in range(9):
            for j in range(i + 1, 9):
                pairs.add((row_vars[i], row_vars[j]))
    for c in range(9):
        col_vars = [f"r{r}c{c}" for r in range(9)]
        for i in range(9):
            for j in range(i + 1, 9):
                pairs.add((col_vars[i], col_vars[j]))
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            box_vars = [f"r{r}c{c}" for r in range(br, br + 3) for c in range(bc, bc + 3)]
            for i in range(9):
                for j in range(i + 1, 9):
                    a, b = sorted((box_vars[i], box_vars[j]))
                    pairs.add((a, b))

    constraints = [
        binary_constraint(a, b, lambda x, y: x != y, name=f"{a}!={b}")
        for a, b in sorted(pairs)
    ]
    return CSP(variables, domains, constraints)


def format_sudoku(assignment: dict[str, int]) -> str:
    lines: list[str] = []
    for r in range(9):
        row = [str(assignment[f"r{r}c{c}"]) for c in range(9)]
        lines.append(f"  {' '.join(row[:3])} | {' '.join(row[3:6])} | {' '.join(row[6:])}")
        if r in (2, 5):
            lines.append("  ------+-------+------")
    return "\n".join(lines)


if __name__ == "__main__":
    csp = build_sudoku_csp(SAMPLE_SUDOKU)
    sol = solve_backtracking(csp, variable_ordering="mrv", inference="ac3")
    print("Example 2: 9x9 Sudoku CSP (AC-3 + MRV)")
    print(
        f"  Solved: {sol.solved} | Valid: {csp.validate_solution(sol.assignment)} | "
        f"Nodes: {sol.stats.nodes_visited} | Backtracks: {sol.stats.backtracks} | "
        f"Pruned: {sol.stats.pruned_values} | Time: {sol.stats.runtime_ms:.2f} ms"
    )
    if sol.solved:
        print(format_sudoku(sol.assignment))
