"""CLI for the AI-005 Search Algorithms Lab."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from code.beam_search import beam_search
from code.bidirectional_search import bidirectional_bfs
from code.environments import SlidingPuzzleProblem, WeightedGridProblem
from code.heuristics import audit_heuristic, check_dominance
from code.informed_advanced import greedy_best_first_search, ida_star_search
from code.problem import SearchResult, validate_solution_path
from code.uninformed_advanced import dls_search, iddfs_search
from shared.python.formatting import format_banner, format_section

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "default_config.json"


def _build_grid(cfg: dict) -> WeightedGridProblem:
    g = cfg["weighted_grid"]
    terrain = {}
    for k, v in g.get("terrain_costs", {}).items():
        r, c = k.split(",")
        terrain[(int(r), int(c))] = float(v)
    return WeightedGridProblem(
        rows=int(g["rows"]),
        cols=int(g["cols"]),
        start=(int(g["start"][0]), int(g["start"][1])),
        goal=(int(g["goal"][0]), int(g["goal"][1])),
        obstacles=[(int(r), int(c)) for r, c in g.get("obstacles", [])],
        terrain_costs=terrain,
    )


def _format_row(problem, res: SearchResult) -> str:
    valid_str = "-"
    if res.found:
        ok, _ = validate_solution_path(problem, res)
        valid_str = "OK" if ok else "INVALID"
    cost_str = f"{res.total_cost:.1f}" if res.found else "inf"
    return (
        f"  {res.algorithm:<20s} | {res.status:<8s} | len={res.path_length:<3d} | "
        f"cost={cost_str:<6s} | exp={res.expanded_states:<5d} | gen={res.generated_states:<5d} | "
        f"mem={res.max_frontier_size:<4d} | valid={valid_str}"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="search-algorithms-lab",
        description="Search Algorithms Lab — DLS, IDDFS, Bidirectional, GBFS, IDA*, Beam (AI-005)",
    )
    parser.add_argument(
        "--mode",
        choices=("grid", "puzzle", "heuristics", "all"),
        default="all",
        help="Demonstration mode to execute (default: all).",
    )
    parser.add_argument("--config", type=Path, default=None, help="Optional JSON config path.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = json.loads((args.config or DEFAULT_CONFIG_PATH).read_text(encoding="utf-8"))

    print(
        format_banner(
            "SEARCH ALGORITHMS LAB",
            f"DIVYESH AI MULTIVERSE — Topic AI-005 | Mode: {args.mode}",
        )
    )

    grid = _build_grid(cfg)
    puzzle = SlidingPuzzleProblem(cfg["sliding_puzzle_harder"])

    if args.mode in ("grid", "all"):
        print(format_section("1. WEIGHTED GRID COST-TRAP COMPARISON (5x5)"))
        grid_runs = [
            dls_search(grid, depth_limit=6),
            iddfs_search(grid, max_depth=12),
            bidirectional_bfs(grid, allow_weighted=True),
            greedy_best_first_search(grid, grid.manhattan_heuristic),
            ida_star_search(grid, grid.manhattan_heuristic),
            beam_search(grid, grid.manhattan_heuristic, beam_width=1),
            beam_search(grid, grid.manhattan_heuristic, beam_width=3, use_f_score=True),
        ]
        for r in grid_runs:
            print(_format_row(grid, r))

    if args.mode in ("puzzle", "all"):
        print(format_section("2. 8-PUZZLE BENCHMARK (Reversible Unit-Cost State Space)"))
        puzzle_runs = [
            iddfs_search(puzzle, max_depth=12),
            bidirectional_bfs(puzzle),
            greedy_best_first_search(puzzle, puzzle.manhattan_heuristic),
            ida_star_search(puzzle, puzzle.misplaced_tiles_heuristic),
            ida_star_search(puzzle, puzzle.manhattan_heuristic),
            beam_search(puzzle, puzzle.manhattan_heuristic, beam_width=2),
        ]
        for r in puzzle_runs:
            print(_format_row(puzzle, r))

    if args.mode in ("heuristics", "all"):
        print(format_section("3. HEURISTIC VALIDATION (Admissibility, Consistency, Dominance)"))
        audit = audit_heuristic(grid, grid.manhattan_heuristic)
        print(
            f"  WeightedGrid Manhattan Audit: states={audit.states_checked}, "
            f"admissible={audit.admissible}, consistent={audit.consistent}"
        )
        sample_states = [puzzle.initial_state, *[t.next_state for t in puzzle.successors(puzzle.initial_state)]]
        dom = check_dominance(
            sample_states,
            puzzle.misplaced_tiles_heuristic,
            puzzle.manhattan_heuristic,
        )
        print(f"  8-Puzzle Dominance (Manhattan dominates Misplaced Tiles on sampled states): {dom}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
