#!/usr/bin/env python3
"""Reproducible experiment comparing completeness, optimality, and memory across AI-005 algorithms."""

from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = TOPIC_ROOT.parents[3]
for p in (str(REPO_ROOT), str(TOPIC_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from code.beam_search import beam_search
from code.bidirectional_search import bidirectional_bfs
from code.environments import SlidingPuzzleProblem, WeightedGridProblem
from code.informed_advanced import greedy_best_first_search, ida_star_search
from code.problem import validate_solution_path
from code.uninformed_advanced import dls_search, iddfs_search


def run_experiments() -> None:
    # Scenario A: Weighted 5x5 Grid where direct path through high-cost mud is expensive (cost 9/cell)
    grid = WeightedGridProblem(
        rows=5,
        cols=5,
        start=(0, 0),
        goal=(4, 4),
        obstacles={(1, 1), (2, 1), (3, 1)},
        terrain_costs={(0, 1): 9.0, (0, 2): 9.0, (0, 3): 9.0, (1, 2): 9.0, (2, 2): 9.0},
    )
    # Scenario B: Unit-cost 8-puzzle requiring 8 moves (solvable, deterministic)
    puzzle = SlidingPuzzleProblem((1, 2, 3, 5, 6, 0, 4, 7, 8))

    print("AI-005 Reproducible Experiment: Completeness, Optimality & Memory Trade-Offs")
    print("Caveat: Runtime (ms) is machine-dependent; compare expanded/generated states and max_frontier_size.")
    print("=" * 94)
    print("SCENARIO A — Weighted 5x5 Grid Cost-Trap (Optimal Cost = 8.0 via left/bottom clear corridor)")
    for res in (
        dls_search(grid, depth_limit=5),
        iddfs_search(grid, max_depth=12),
        greedy_best_first_search(grid, grid.manhattan_heuristic),
        ida_star_search(grid, grid.manhattan_heuristic),
        beam_search(grid, grid.manhattan_heuristic, beam_width=1),
        beam_search(grid, grid.manhattan_heuristic, beam_width=3, use_f_score=True),
    ):
        ok = validate_solution_path(grid, res)[0] if res.found else False
        print(
            f"  {res.algorithm:<18s} | {res.status:<7s} | len={res.path_length:<2d} | "
            f"cost={res.total_cost:<6.1f} | exp={res.expanded_states:<4d} | "
            f"gen={res.generated_states:<4d} | mem={res.max_frontier_size:<3d} | "
            f"{res.runtime_ms:6.3f} ms | valid={ok}"
        )

    print("-" * 94)
    print("SCENARIO B — 8-Puzzle Reversible Unit-Cost Space (Start: 1,2,3 / 5,6,0 / 4,7,8)")
    for res in (
        iddfs_search(puzzle, max_depth=12),
        bidirectional_bfs(puzzle),
        greedy_best_first_search(puzzle, puzzle.manhattan_heuristic),
        ida_star_search(puzzle, puzzle.manhattan_heuristic),
        beam_search(puzzle, puzzle.manhattan_heuristic, beam_width=2),
    ):
        ok = validate_solution_path(puzzle, res)[0] if res.found else False
        print(
            f"  {res.algorithm:<18s} | {res.status:<7s} | len={res.path_length:<2d} | "
            f"cost={res.total_cost:<6.1f} | exp={res.expanded_states:<4d} | "
            f"gen={res.generated_states:<4d} | mem={res.max_frontier_size:<3d} | "
            f"{res.runtime_ms:6.3f} ms | valid={ok}"
        )
    print("=" * 94)


if __name__ == "__main__":
    run_experiments()
