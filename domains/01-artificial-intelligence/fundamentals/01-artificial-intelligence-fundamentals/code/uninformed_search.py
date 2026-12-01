"""Uninformed search algorithms: BFS, DFS, and Uniform-Cost Search (AI-001).

Operates on explicit directed/undirected weighted graphs represented as adjacency
mappings: ``dict[node, list[tuple[neighbor, step_cost]]]``.

Complexity (V = vertices, E = edges, b = branching factor, d = solution depth):
    - BFS: Time O(V + E), Space O(V). Complete and optimal for unit edge costs.
    - DFS (graph search): Time O(V + E), Space O(V). Complete on finite graphs, not optimal.
    - UCS: Time O((V + E) log V), Space O(V). Complete and optimal for non-negative costs.
"""

from __future__ import annotations

import heapq
import math
from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

WeightedGraph = Mapping[str, Sequence[tuple[str, float]]]


@dataclass(frozen=True)
class SearchResult:
    """Structured output from an uninformed graph search."""

    algorithm: str
    found: bool
    path: tuple[str, ...]
    total_cost: float
    nodes_expanded: int
    expanded_order: tuple[str, ...]
    peak_frontier_size: int


def _validate_graph_and_endpoints(
    graph: WeightedGraph,
    start: str,
    goal: str,
    *,
    require_non_negative_weights: bool = True,
) -> None:
    if not isinstance(graph, Mapping) or len(graph) == 0:
        raise ValueError("graph must be a non-empty adjacency mapping.")
    if start not in graph:
        raise ValueError(f"start node {start!r} not found in graph.")
    if goal not in graph:
        raise ValueError(f"goal node {goal!r} not found in graph.")

    for node, edges in graph.items():
        if not isinstance(node, str) or not node:
            raise ValueError("All graph node names must be non-empty strings.")
        for neighbor, cost in edges:
            if not isinstance(neighbor, str) or not neighbor:
                raise ValueError(f"Invalid neighbor {neighbor!r} for node {node!r}.")
            if isinstance(cost, bool) or not isinstance(cost, (int, float)) or not math.isfinite(cost):
                raise ValueError(f"Edge ({node!r} -> {neighbor!r}) has invalid cost {cost!r}.")
            if require_non_negative_weights and cost < 0:
                raise ValueError(
                    f"Edge ({node!r} -> {neighbor!r}) has negative cost {cost}; "
                    "non-negative costs are required."
                )


def _reconstruct_path(parents: dict[str, str | None], goal: str) -> tuple[str, ...]:
    path: list[str] = []
    curr: str | None = goal
    while curr is not None:
        path.append(curr)
        curr = parents[curr]
    path.reverse()
    return tuple(path)


def _compute_path_cost(graph: WeightedGraph, path: tuple[str, ...]) -> float:
    total = 0.0
    for u, v in zip(path, path[1:]):
        for neighbor, cost in graph.get(u, ()):
            if neighbor == v:
                total += float(cost)
                break
    return total


def bfs_search(graph: WeightedGraph, start: str, goal: str) -> SearchResult:
    """Breadth-First Search: guarantees fewest-edge path on unweighted graphs."""
    _validate_graph_and_endpoints(graph, start, goal)

    frontier: deque[str] = deque([start])
    visited: set[str] = {start}
    parents: dict[str, str | None] = {start: None}
    expanded_order: list[str] = []
    peak_frontier = 1

    while frontier:
        peak_frontier = max(peak_frontier, len(frontier))
        current = frontier.popleft()
        expanded_order.append(current)

        if current == goal:
            path = _reconstruct_path(parents, goal)
            return SearchResult(
                algorithm="BFS",
                found=True,
                path=path,
                total_cost=_compute_path_cost(graph, path),
                nodes_expanded=len(expanded_order),
                expanded_order=tuple(expanded_order),
                peak_frontier_size=peak_frontier,
            )

        for neighbor, _ in graph.get(current, ()):
            if neighbor not in visited:
                visited.add(neighbor)
                parents[neighbor] = current
                frontier.append(neighbor)

    return SearchResult(
        algorithm="BFS",
        found=False,
        path=(),
        total_cost=math.inf,
        nodes_expanded=len(expanded_order),
        expanded_order=tuple(expanded_order),
        peak_frontier_size=peak_frontier,
    )


def dfs_search(graph: WeightedGraph, start: str, goal: str) -> SearchResult:
    """Depth-First Graph Search: explores deep branches first (not guaranteed optimal)."""
    _validate_graph_and_endpoints(graph, start, goal)

    stack: list[str] = [start]
    visited: set[str] = set()
    parents: dict[str, str | None] = {start: None}
    expanded_order: list[str] = []
    peak_frontier = 1

    while stack:
        peak_frontier = max(peak_frontier, len(stack))
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        expanded_order.append(current)

        if current == goal:
            path = _reconstruct_path(parents, goal)
            return SearchResult(
                algorithm="DFS",
                found=True,
                path=path,
                total_cost=_compute_path_cost(graph, path),
                nodes_expanded=len(expanded_order),
                expanded_order=tuple(expanded_order),
                peak_frontier_size=peak_frontier,
            )

        # Reverse neighbor order so first listed neighbor is popped first deterministically.
        for neighbor, _ in reversed(graph.get(current, ())):
            if neighbor not in visited:
                if neighbor not in parents:
                    parents[neighbor] = current
                stack.append(neighbor)

    return SearchResult(
        algorithm="DFS",
        found=False,
        path=(),
        total_cost=math.inf,
        nodes_expanded=len(expanded_order),
        expanded_order=tuple(expanded_order),
        peak_frontier_size=peak_frontier,
    )


def ucs_search(graph: WeightedGraph, start: str, goal: str) -> SearchResult:
    """Uniform-Cost Search (Dijkstra's algorithm): optimal for non-negative edge costs."""
    _validate_graph_and_endpoints(graph, start, goal, require_non_negative_weights=True)

    # Heap items: (path_cost, node_name) for deterministic tie-breaking.
    frontier: list[tuple[float, str]] = [(0.0, start)]
    best_cost: dict[str, float] = {start: 0.0}
    parents: dict[str, str | None] = {start: None}
    expanded: set[str] = set()
    expanded_order: list[str] = []
    peak_frontier = 1

    while frontier:
        peak_frontier = max(peak_frontier, len(frontier))
        cost_so_far, current = heapq.heappop(frontier)
        if current in expanded:
            continue
        expanded.add(current)
        expanded_order.append(current)

        if current == goal:
            path = _reconstruct_path(parents, goal)
            return SearchResult(
                algorithm="UCS",
                found=True,
                path=path,
                total_cost=cost_so_far,
                nodes_expanded=len(expanded_order),
                expanded_order=tuple(expanded_order),
                peak_frontier_size=peak_frontier,
            )

        for neighbor, edge_cost in graph.get(current, ()):
            new_cost = cost_so_far + float(edge_cost)
            if new_cost < best_cost.get(neighbor, math.inf):
                best_cost[neighbor] = new_cost
                parents[neighbor] = current
                heapq.heappush(frontier, (new_cost, neighbor))

    return SearchResult(
        algorithm="UCS",
        found=False,
        path=(),
        total_cost=math.inf,
        nodes_expanded=len(expanded_order),
        expanded_order=tuple(expanded_order),
        peak_frontier_size=peak_frontier,
    )


if __name__ == "__main__":
    demo_graph = {
        "Hub": [("North", 2.0), ("East", 5.0)],
        "North": [("Midtown", 6.0), ("West", 2.0)],
        "East": [("Midtown", 1.0)],
        "West": [("Goal", 9.0)],
        "Midtown": [("Goal", 2.0)],
        "Goal": [],
    }
    print("Uninformed Search Demo (Hub -> Goal)")
    for fn in (bfs_search, dfs_search, ucs_search):
        res = fn(demo_graph, "Hub", "Goal")
        print(
            f"  {res.algorithm}: path={' -> '.join(res.path)}, "
            f"cost={res.total_cost:.1f}, expanded={res.nodes_expanded}"
        )
