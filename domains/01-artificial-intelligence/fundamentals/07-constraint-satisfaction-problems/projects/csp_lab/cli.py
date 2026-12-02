"""Command-line interface for the AI-007 Constraint Satisfaction Problems Lab."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from code.backtracking import solve_backtracking
from code.min_conflicts import solve_min_conflicts
from examples.exam_timetabling import build_exam_timetabling_csp
from examples.map_coloring import build_australia_map_csp
from examples.sudoku_csp import SAMPLE_SUDOKU, build_sudoku_csp, format_sudoku
from shared.python.formatting import format_banner, format_section


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csp-lab",
        description="CSP Lab — Map Coloring, 9x9 Sudoku, Exam Timetabling & Local Search (AI-007)",
    )
    parser.add_argument(
        "--mode",
        choices=("map", "sudoku", "timetabling", "min-conflicts", "all"),
        default="all",
        help="Demo mode to run (default: all).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    print(
        format_banner(
            "CONSTRAINT SATISFACTION PROBLEMS LAB",
            f"DIVYESH AI MULTIVERSE — Topic AI-007 | Mode: {args.mode}",
        )
    )

    if args.mode in ("map", "all"):
        print(format_section("1. AUSTRALIA MAP COLORING (MRV+Degree + LCV + AC-3)"))
        csp = build_australia_map_csp()
        sol = solve_backtracking(csp, variable_ordering="mrv_degree", value_ordering="lcv", inference="ac3")
        print(f"  Solved={sol.solved} | Valid={csp.validate_solution(sol.assignment)} | Nodes={sol.stats.nodes_visited} | Backtracks={sol.stats.backtracks}")
        print(f"  Assignment: {sol.assignment}")

    if args.mode in ("sudoku", "all"):
        print(format_section("2. 9x9 SUDOKU CSP (MRV + AC-3)"))
        csp = build_sudoku_csp(SAMPLE_SUDOKU)
        sol = solve_backtracking(csp, variable_ordering="mrv", inference="ac3")
        print(f"  Solved={sol.solved} | Valid={csp.validate_solution(sol.assignment)} | Nodes={sol.stats.nodes_visited} | Backtracks={sol.stats.backtracks} | Pruned={sol.stats.pruned_values}")
        print(format_sudoku(sol.assignment))

    if args.mode in ("timetabling", "all"):
        print(format_section("3. UNIVERSITY EXAM TIMETABLING (Unary + Conflict + Room Constraints)"))
        csp = build_exam_timetabling_csp()
        sol = solve_backtracking(csp, variable_ordering="mrv_degree", value_ordering="lcv", inference="forward_checking")
        print(f"  Solved={sol.solved} | Valid={csp.validate_solution(sol.assignment)} | Nodes={sol.stats.nodes_visited} | Backtracks={sol.stats.backtracks}")
        for exam, (slot, room) in sorted(sol.assignment.items()):
            print(f"    {exam:<16s} -> {slot:<8s} ({room})")

    if args.mode in ("min-conflicts", "all"):
        print(format_section("4. MIN-CONFLICTS LOCAL SEARCH ON MAP COLORING (seed=42)"))
        csp = build_australia_map_csp()
        sol = solve_min_conflicts(csp, max_steps=500, seed=42)
        print(f"  Solved={sol.solved} | Valid={csp.validate_solution(sol.assignment)} | Steps={sol.stats.nodes_visited} | {sol.notes}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
