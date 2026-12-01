"""Heuristic search: A* Search algorithm with admissible heuristic support (AI-001).

Evaluates frontier nodes by:
    f(n) = g(n) + h(n)
where:
    g(n) = exact path cost from start to node n
    h(n) = estimated remaining cost from node n to goal

Time Complexity:
    O((V + E) log V) with a consistent heuristic on a finite graph; exponential in
    solution depth in the worst case on implicit state spaces with weak heuristics.
Space Complexity:
    O(V) to retain generated states in the open frontier and closed/cost tables.
"""

from __future__ import annotations

import heapq
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from .uninformed_search import WeightedGraph, _validate_graph_and_endpoints

HeuristicFn = Callable[[str, str], float]


@dataclass(frozen=True)
class HeuristicStep:
    """Record of a node expansion showing g(n), h(n), and f(n)."""

    node: str
    g_cost: float
    h_cost: float
    f_cost: float


@dataclass(frozen=True)
class HeuristicSearchResult:
    """Structured output from A* search."""

    algorithm: str
    found: bool
    path: tuple[str, ...]
    total_cost: float
    nodes_expanded: int
    expansion_trace: tuple[HeuristicStep, ...]
    peak_frontier_size: int


def manhattan_distance(
    a: tuple[int, int],
    b: tuple[int, int],
) -> float:
    """Admissible L1 distance heuristic for 4-directional unit-cost grids."""
    return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


def euclidean_distance(
    a: tuple[float, float],
    b: tuple[float, float],
) -> float:
    """Admissible L2 straight-line distance heuristic for spatial graphs."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


def a_star_search(
    graph: WeightedGraph,
    start: str,
    goal: str,
    heuristic: Mapping[str, float] | HeuristicFn,
) -> HeuristicSearchResult:
    """Run A* search from start to goal using a heuristic table or callable.

    Args:
        graph: Weighted adjacency list with non-negative edge costs.
        start: Starting node name.
        goal: Target goal node name.
        heuristic: Either a mapping ``{node: h(node)}`` or a function ``h(node, goal)``.

    Returns:
        HeuristicSearchResult with optimal path (when heuristic is admissible/consistent)
        and full expansion trace of g, h, and f values.
    """
    _validate_graph_and_endpoints(graph, start, goal, require_non_negative_weights=True)

    def eval_h(node: str) -> float:
        if isinstance(heuristic, Mapping):
            if node not in heuristic:
                raise ValueError(f"Heuristic value missing for node {node!r}.")
            val = heuristic[node]
        elif callable(heuristic):
            val = heuristic(node, goal)
        else:
            raise TypeError("heuristic must be a mapping or a callable.")

        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            raise ValueError(f"Heuristic for {node!r} must be finite, got {val!r}.")
        if val < 0.0:
            raise ValueError(f"Heuristic for {node!r} must be non-negative, got {val}.")
        return float(val)

    h_start = eval_h(start)
    # Priority queue items: (f_cost, h_cost, node_name) for deterministic tie-breaking.
    frontier: list[tuple[float, float, str]] = [(h_start, h_start, start)]
    g_score: dict[str, float] = {start: 0.0}
    parents: dict[str, str | None] = {start: None}
    closed: set[str] = set()
    trace: list[HeuristicStep] = []
    peak_frontier = 1

    while frontier:
        peak_frontier = max(peak_frontier, len(frontier))
        f_curr, h_curr, current = heapq.heappop(frontier)
        if current in closed:
            continue
        closed.add(current)
        g_curr = g_score[current]
        trace.append(HeuristicStep(node=current, g_cost=g_curr, h_cost=h_curr, f_cost=f_curr))

        if current == goal:
            path: list[str] = []
            node_ptr: str | None = goal
            while node_ptr is not None:
                path.append(node_ptr)
                node_ptr = parents[node_ptr]
            path.reverse()
            return HeuristicSearchResult(
                algorithm="A*",
                found=True,
                path=tuple(path),
                total_cost=g_curr,
                nodes_expanded=len(trace),
                expansion_trace=tuple(trace),
                peak_frontier_size=peak_frontier,
            )

        for neighbor, edge_cost in graph.get(current, ()):
            tentative_g = g_curr + float(edge_cost)
            if tentative_g < g_score.get(neighbor, math.inf):
                g_score[neighbor] = tentative_g
                parents[neighbor] = current
                h_n = eval_h(neighbor)
                heapq.heappush(frontier, (tentative_g + h_n, h_n, neighbor))

    return HeuristicSearchResult(
        algorithm="A*",
        found=False,
        path=(),
        total_cost=math.inf,
        nodes_expanded=len(trace),
        expansion_trace=tuple(trace),
        peak_frontier_size=peak_frontier,
    )


if __name__ == "__main__":
    city_graph = {
        "A": [("B", 2.0), ("C", 4.0)],
        "B": [("D", 5.0), ("E", 3.0)],
        "C": [("E", 1.0)],
        "D": [("Goal", 2.0)],
        "E": [("Goal", 3.0)],
        "Goal": [],
    }
    admissible_h = {"A": 6.0, "B": 5.0, "C": 4.0, "D": 2.0, "E": 3.0, "Goal": 0.0}
    res = a_star_search(city_graph, "A", "Goal", admissible_h)
    print("A* Heuristic Search Demo (A -> Goal)")
    print(f"  Path: {' -> '.join(res.path)} | Cost: {res.total_cost:.1f} | Expanded: {res.nodes_expanded}")
    for step in res.expansion_trace:
        print(f"    Expand {step.node}: g={step.g_cost:.1f}, h={step.h_cost:.1f}, f={step.f_cost:.1f}")
