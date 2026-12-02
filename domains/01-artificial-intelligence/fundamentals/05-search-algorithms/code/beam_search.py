"""Memory-bounded Beam Search with configurable beam width (AI-005).

Retains only the top-k (beam_width) states at each depth level according to h(n)
(or f(n) = g(n) + h(n) when use_f_score=True). Guarantees O(k) frontier memory,
but explicitly sacrifices BOTH completeness and optimality when k is too small.
"""

from __future__ import annotations

import math
import time
from collections.abc import Callable

from .problem import S, SearchProblem, SearchResult

HeuristicFn = Callable[[S], float]


def beam_search(
    problem: SearchProblem[S],
    heuristic: HeuristicFn[S],
    *,
    beam_width: int = 2,
    max_depth: int = 50,
    use_f_score: bool = False,
) -> SearchResult[S]:
    """Level-by-level Beam Search keeping at most beam_width states per depth."""
    if isinstance(beam_width, bool) or not isinstance(beam_width, int) or beam_width <= 0:
        raise ValueError("beam_width must be a positive integer.")
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0:
        raise ValueError("max_depth must be a non-negative integer.")

    t0 = time.perf_counter()
    start = problem.initial_state
    # Beam entry: (state, path, actions, g_cost)
    beam: list[tuple[S, tuple[S, ...], tuple[str, ...], float]] = [(start, (start,), (), 0.0)]
    visited: set[S] = {start}
    expanded = 0
    generated = 1
    max_frontier = 1
    algo_name = f"Beam(k={beam_width})"

    if problem.is_goal(start):
        return SearchResult(
            algorithm=algo_name,
            status="found",
            path=(start,),
            actions=(),
            total_cost=0.0,
            expanded_states=0,
            generated_states=1,
            max_frontier_size=1,
            runtime_ms=(time.perf_counter() - t0) * 1000.0,
        )

    for _ in range(max_depth):
        if not beam:
            break
        candidates: list[tuple[float, int, S, tuple[S, ...], tuple[str, ...], float]] = []
        seq = 0

        for state, path, actions, g_cost in beam:
            expanded += 1
            for trans in problem.successors(state):
                if trans.next_state in visited:
                    continue
                visited.add(trans.next_state)
                generated += 1
                new_path = path + (trans.next_state,)
                new_actions = actions + (trans.action,)
                new_g = g_cost + trans.step_cost
                if problem.is_goal(trans.next_state):
                    return SearchResult(
                        algorithm=algo_name,
                        status="found",
                        path=new_path,
                        actions=new_actions,
                        total_cost=new_g,
                        expanded_states=expanded,
                        generated_states=generated,
                        max_frontier_size=max_frontier,
                        runtime_ms=(time.perf_counter() - t0) * 1000.0,
                        notes="Beam search is neither complete nor optimal in general.",
                    )
                h_val = float(heuristic(trans.next_state))
                score = (new_g + h_val) if use_f_score else h_val
                seq += 1
                candidates.append((score, seq, trans.next_state, new_path, new_actions, new_g))

        if not candidates:
            return SearchResult(
                algorithm=algo_name,
                status="failure",
                path=(),
                actions=(),
                total_cost=math.inf,
                expanded_states=expanded,
                generated_states=generated,
                max_frontier_size=max_frontier,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
                notes="Beam pruned all promising paths or space exhausted.",
            )

        candidates.sort(key=lambda item: (item[0], item[1]))
        beam = [(c[2], c[3], c[4], c[5]) for c in candidates[:beam_width]]
        max_frontier = max(max_frontier, len(beam))

    return SearchResult(
        algorithm=algo_name,
        status="cutoff",
        path=(),
        actions=(),
        total_cost=math.inf,
        expanded_states=expanded,
        generated_states=generated,
        max_frontier_size=max_frontier,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
        notes=f"Reached max_depth={max_depth} without finding goal.",
    )
