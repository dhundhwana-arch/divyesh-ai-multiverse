#!/usr/bin/env python3
"""Reproducible experiment comparing BFS, DFS, UCS, and A* on a 6x6 obstacle grid."""

from __future__ import annotations

import sys
import time
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = TOPIC_ROOT.parents[3]
for p in (str(REPO_ROOT), str(TOPIC_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from code.evaluation_framework import SearchBenchmarkRecord, summarize_search_benchmarks
from code.heuristic_search import a_star_search, manhattan_distance
from code.uninformed_search import bfs_search, dfs_search, ucs_search


def build_grid_graph(
    rows: int,
    cols: int,
    obstacles: set[tuple[int, int]],
    mud_cells: set[tuple[int, int]],
) -> tuple[dict[str, list[tuple[str, float]]], dict[str, tuple[int, int]]]:
    """Convert a 2D grid with obstacles and higher-cost mud cells into a weighted graph."""
    graph: dict[str, list[tuple[str, float]]] = {}
    coords: dict[str, tuple[int, int]] = {}
    for r in range(rows):
        for c in range(cols):
            if (r, c) in obstacles:
                continue
            name = f"({r},{c})"
            coords[name] = (r, c)
            neighbors: list[tuple[str, float]] = []
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in obstacles:
                    step_cost = 3.0 if (nr, nc) in mud_cells else 1.0
                    neighbors.append((f"({nr},{nc})", step_cost))
            graph[name] = neighbors
    return graph, coords


def run_experiment() -> list[SearchBenchmarkRecord]:
    rows, cols = 6, 6
    obstacles = {(1, 1), (1, 2), (2, 2), (3, 2), (4, 4)}
    mud_cells = {(0, 3), (1, 3), (2, 3), (3, 3)}
    graph, coords = build_grid_graph(rows, cols, obstacles, mud_cells)
    start, goal = "(0,0)", "(5,5)"

    # Admissible heuristic: Manhattan distance with minimum step cost = 1.0.
    heuristics = {
        node: manhattan_distance(pos, coords[goal])
        for node, pos in coords.items()
    }

    algorithms = [
        ("BFS", lambda: bfs_search(graph, start, goal)),
        ("DFS", lambda: dfs_search(graph, start, goal)),
        ("UCS", lambda: ucs_search(graph, start, goal)),
        ("A*", lambda: a_star_search(graph, start, goal, heuristics)),
    ]

    records: list[SearchBenchmarkRecord] = []
    for name, runner in algorithms:
        t0 = time.perf_counter()
        res = runner()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        records.append(
            SearchBenchmarkRecord(
                algorithm=name,
                found=res.found,
                path_length=max(0, len(res.path) - 1),
                total_cost=res.total_cost,
                nodes_expanded=res.nodes_expanded,
                peak_frontier_size=res.peak_frontier_size,
                runtime_ms=elapsed_ms,
            )
        )
    return records


if __name__ == "__main__":
    results = run_experiment()
    summary = summarize_search_benchmarks(results)
    print("AI-001 Experiment: Search Algorithm Comparison (6x6 Weighted Obstacle Grid)")
    print("-" * 76)
    print(f"{'Algo':<6} {'Found':<6} {'Steps':<6} {'Cost':<7} {'Expanded':<10} {'PeakFrontier':<13} {'Time(ms)':<8}")
    for r in results:
        print(
            f"{r.algorithm:<6} {str(r.found):<6} {r.path_length:<6} {r.total_cost:<7.1f} "
            f"{r.nodes_expanded:<10} {r.peak_frontier_size:<13} {r.runtime_ms:<8.3f}"
        )
    print("-" * 76)
    print(f"Summary: {summary}")
