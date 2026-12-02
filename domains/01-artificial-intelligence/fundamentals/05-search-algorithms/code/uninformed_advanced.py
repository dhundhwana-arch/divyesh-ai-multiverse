"""Depth-Limited Search (DLS) and Iterative Deepening DFS (IDDFS) (AI-005).

Distinct from AI-001's BFS/DFS/UCS:
    - DLS enforces an explicit depth bound and distinguishes 'cutoff' from 'failure'.
    - IDDFS achieves BFS-like shortest-edge optimality in O(b * d) linear space.
"""

from __future__ import annotations

import math
import time

from .problem import S, SearchProblem, SearchResult


def dls_search(
    problem: SearchProblem[S],
    depth_limit: int,
    *,
    max_expansions: int = 100_000,
) -> SearchResult[S]:
    """Depth-Limited Search with cycle-path protection and explicit cutoff reporting."""
    if isinstance(depth_limit, bool) or not isinstance(depth_limit, int) or depth_limit < 0:
        raise ValueError("depth_limit must be a non-negative integer.")
    if isinstance(max_expansions, bool) or not isinstance(max_expansions, int) or max_expansions <= 0:
        raise ValueError("max_expansions must be a positive integer.")

    t0 = time.perf_counter()
    expanded = 0
    generated = 1
    max_depth_seen = 1
    cutoff_occurred = False
    limit_hit = False

    def _rec(
        state: S,
        path: list[S],
        actions: list[str],
        path_set: set[S],
        cost: float,
        depth: int,
    ) -> tuple[tuple[S, ...], tuple[str, ...], float] | None:
        nonlocal expanded, generated, max_depth_seen, cutoff_occurred, limit_hit
        max_depth_seen = max(max_depth_seen, len(path))
        if problem.is_goal(state):
            return (tuple(path), tuple(actions), cost)
        if depth == depth_limit:
            cutoff_occurred = True
            return None
        if expanded >= max_expansions:
            limit_hit = True
            return None

        expanded += 1
        for trans in problem.successors(state):
            if trans.next_state in path_set:
                continue  # prevent cycles along active branch
            generated += 1
            path.append(trans.next_state)
            actions.append(trans.action)
            path_set.add(trans.next_state)
            res = _rec(
                trans.next_state,
                path,
                actions,
                path_set,
                cost + trans.step_cost,
                depth + 1,
            )
            if res is not None:
                return res
            path.pop()
            actions.pop()
            path_set.remove(trans.next_state)
            if limit_hit:
                return None
        return None

    start = problem.initial_state
    found = _rec(start, [start], [], {start}, 0.0, 0)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    if found is not None:
        p, acts, total_cost = found
        return SearchResult(
            algorithm=f"DLS(limit={depth_limit})",
            status="found",
            path=p,
            actions=acts,
            total_cost=total_cost,
            expanded_states=expanded,
            generated_states=generated,
            max_frontier_size=max_depth_seen,
            runtime_ms=elapsed_ms,
        )

    status = "expansion_limit" if limit_hit else ("cutoff" if cutoff_occurred else "failure")
    return SearchResult(
        algorithm=f"DLS(limit={depth_limit})",
        status=status,
        path=(),
        actions=(),
        total_cost=math.inf,
        expanded_states=expanded,
        generated_states=generated,
        max_frontier_size=max_depth_seen,
        runtime_ms=elapsed_ms,
    )


def iddfs_search(
    problem: SearchProblem[S],
    *,
    max_depth: int = 30,
    max_expansions: int = 100_000,
) -> SearchResult[S]:
    """Iterative Deepening Depth-First Search: runs DLS for limits 0, 1, ..., max_depth."""
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0:
        raise ValueError("max_depth must be a non-negative integer.")

    t0 = time.perf_counter()
    total_expanded = 0
    total_generated = 0
    peak_mem = 1
    remaining_budget = max_expansions

    for depth in range(max_depth + 1):
        res = dls_search(problem, depth_limit=depth, max_expansions=max(1, remaining_budget))
        total_expanded += res.expanded_states
        total_generated += res.generated_states
        peak_mem = max(peak_mem, res.max_frontier_size)
        remaining_budget -= res.expanded_states

        if res.found:
            return SearchResult(
                algorithm="IDDFS",
                status="found",
                path=res.path,
                actions=res.actions,
                total_cost=res.total_cost,
                expanded_states=total_expanded,
                generated_states=total_generated,
                max_frontier_size=peak_mem,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
                notes=f"Found at depth limit {depth}.",
            )
        if res.status == "failure":
            return SearchResult(
                algorithm="IDDFS",
                status="failure",
                path=(),
                actions=(),
                total_cost=math.inf,
                expanded_states=total_expanded,
                generated_states=total_generated,
                max_frontier_size=peak_mem,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )
        if res.status == "expansion_limit" or remaining_budget <= 0:
            return SearchResult(
                algorithm="IDDFS",
                status="expansion_limit",
                path=(),
                actions=(),
                total_cost=math.inf,
                expanded_states=total_expanded,
                generated_states=total_generated,
                max_frontier_size=peak_mem,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )

    return SearchResult(
        algorithm="IDDFS",
        status="cutoff",
        path=(),
        actions=(),
        total_cost=math.inf,
        expanded_states=total_expanded,
        generated_states=total_generated,
        max_frontier_size=peak_mem,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
        notes=f"Reached max_depth={max_depth} without finding goal.",
    )
