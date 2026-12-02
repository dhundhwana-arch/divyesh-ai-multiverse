"""Greedy Best-First Search (GBFS) and Iterative Deepening A* (IDA*) (AI-005).

- Greedy Best-First Search expands lowest h(n) only: fast, but ignores g(n) and
  is NOT guaranteed optimal on weighted graphs or obstacle detours.
- IDA* (Korf, 1985) performs depth-first searches bounded by f(n) = g(n) + h(n)
  thresholds, guaranteeing optimal solutions (with admissible h) in O(d) space.
"""

from __future__ import annotations

import heapq
import math
import time
from collections.abc import Callable

from .problem import S, SearchProblem, SearchResult

HeuristicFn = Callable[[S], float]


def greedy_best_first_search(
    problem: SearchProblem[S],
    heuristic: HeuristicFn[S],
    *,
    max_expansions: int = 100_000,
) -> SearchResult[S]:
    """Greedy Best-First Search expanding states by minimum h(n) (non-optimal)."""
    t0 = time.perf_counter()
    start = problem.initial_state
    h0 = float(heuristic(start))
    # Heap item: (h_cost, insertion_seq, state, g_cost)
    counter = 0
    frontier: list[tuple[float, int, S, float]] = [(h0, counter, start, 0.0)]
    parents: dict[S, tuple[S | None, str | None]] = {start: (None, None)}
    closed: set[S] = set()
    expanded = 0
    generated = 1
    max_frontier = 1

    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        _, _, cur, g_cur = heapq.heappop(frontier)
        if cur in closed:
            continue
        closed.add(cur)

        if problem.is_goal(cur):
            path: list[S] = []
            acts: list[str] = []
            ptr: S | None = cur
            while ptr is not None:
                path.append(ptr)
                p, a = parents[ptr]
                if a is not None:
                    acts.append(a)
                ptr = p
            path.reverse()
            acts.reverse()
            return SearchResult(
                algorithm="Greedy-Best-First",
                status="found",
                path=tuple(path),
                actions=tuple(acts),
                total_cost=g_cur,
                expanded_states=expanded,
                generated_states=generated,
                max_frontier_size=max_frontier,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )

        if expanded >= max_expansions:
            return SearchResult(
                algorithm="Greedy-Best-First",
                status="expansion_limit",
                path=(),
                actions=(),
                total_cost=math.inf,
                expanded_states=expanded,
                generated_states=generated,
                max_frontier_size=max_frontier,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )

        expanded += 1
        for trans in problem.successors(cur):
            if trans.next_state not in closed and trans.next_state not in parents:
                parents[trans.next_state] = (cur, trans.action)
                counter += 1
                generated += 1
                heapq.heappush(
                    frontier,
                    (float(heuristic(trans.next_state)), counter, trans.next_state, g_cur + trans.step_cost),
                )

    return SearchResult(
        algorithm="Greedy-Best-First",
        status="failure",
        path=(),
        actions=(),
        total_cost=math.inf,
        expanded_states=expanded,
        generated_states=generated,
        max_frontier_size=max_frontier,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
    )


def ida_star_search(
    problem: SearchProblem[S],
    heuristic: HeuristicFn[S],
    *,
    max_expansions: int = 200_000,
) -> SearchResult[S]:
    """Iterative Deepening A* (Korf, 1985): optimal (with admissible h) in O(d) space."""
    t0 = time.perf_counter()
    start = problem.initial_state
    bound = float(heuristic(start))
    if bound < 0.0:
        raise ValueError(f"Heuristic must be non-negative, got {bound}.")

    expanded = 0
    generated = 1
    max_depth_seen = 1
    limit_hit = False

    def _dfs(
        path: list[S],
        actions: list[str],
        path_set: set[S],
        g: float,
        threshold: float,
    ) -> tuple[float, bool]:
        nonlocal expanded, generated, max_depth_seen, limit_hit
        cur = path[-1]
        max_depth_seen = max(max_depth_seen, len(path))
        h_val = float(heuristic(cur))
        f = g + h_val
        if f > threshold + 1e-9:
            return (f, False)
        if problem.is_goal(cur):
            return (g, True)
        if expanded >= max_expansions:
            limit_hit = True
            return (math.inf, False)

        expanded += 1
        min_exceeded = math.inf
        # Order children by f-value deterministically to find goal earlier on final bound.
        children = []
        for idx, trans in enumerate(problem.successors(cur)):
            if trans.next_state in path_set:
                continue
            h_n = float(heuristic(trans.next_state))
            children.append((g + trans.step_cost + h_n, idx, trans))
        children.sort(key=lambda item: (item[0], item[1]))

        for _, _, trans in children:
            generated += 1
            path.append(trans.next_state)
            actions.append(trans.action)
            path_set.add(trans.next_state)
            val, found = _dfs(path, actions, path_set, g + trans.step_cost, threshold)
            if found:
                return (val, True)
            path.pop()
            actions.pop()
            path_set.remove(trans.next_state)
            if limit_hit:
                return (math.inf, False)
            if val < min_exceeded:
                min_exceeded = val
        return (min_exceeded, False)

    iterations = 0
    while True:
        iterations += 1
        path = [start]
        actions: list[str] = []
        val, found = _dfs(path, actions, {start}, 0.0, bound)
        if found:
            return SearchResult(
                algorithm="IDA*",
                status="found",
                path=tuple(path),
                actions=tuple(actions),
                total_cost=val,
                expanded_states=expanded,
                generated_states=generated,
                max_frontier_size=max_depth_seen,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
                notes=f"Converged in {iterations} threshold iteration(s), final f-bound={bound:.2f}.",
            )
        if limit_hit:
            return SearchResult(
                algorithm="IDA*",
                status="expansion_limit",
                path=(),
                actions=(),
                total_cost=math.inf,
                expanded_states=expanded,
                generated_states=generated,
                max_frontier_size=max_depth_seen,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )
        if math.isinf(val):
            return SearchResult(
                algorithm="IDA*",
                status="failure",
                path=(),
                actions=(),
                total_cost=math.inf,
                expanded_states=expanded,
                generated_states=generated,
                max_frontier_size=max_depth_seen,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )
        bound = val
