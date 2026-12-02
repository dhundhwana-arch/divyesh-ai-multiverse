"""Bidirectional Breadth-First Search for reversible, unit-cost state spaces (AI-005).

Assumptions (explicitly enforced/documented):
    1. Problem implements ReversibleSearchProblem (explicit single goal_state & predecessors).
    2. Unit step costs (step_cost == 1.0) are required for shortest-cost optimality;
       non-unit edges raise ValueError unless allow_weighted=True (in which case
       bidirectional BFS finds a minimum-hop path, not necessarily minimum-cost).
"""

from __future__ import annotations

import math
import time
from collections import deque

from .problem import ReversibleSearchProblem, S, SearchResult


def bidirectional_bfs(
    problem: ReversibleSearchProblem[S],
    *,
    allow_weighted: bool = False,
    max_expansions: int = 100_000,
) -> SearchResult[S]:
    """Meet-in-the-middle bidirectional BFS expanding the smaller frontier each step."""
    if not isinstance(problem, ReversibleSearchProblem):
        raise TypeError("bidirectional_bfs requires a ReversibleSearchProblem.")

    t0 = time.perf_counter()
    start = problem.initial_state
    goal = problem.goal_state

    if start == goal:
        return SearchResult(
            algorithm="Bidirectional-BFS",
            status="found",
            path=(start,),
            actions=(),
            total_cost=0.0,
            expanded_states=0,
            generated_states=1,
            max_frontier_size=1,
            runtime_ms=(time.perf_counter() - t0) * 1000.0,
        )

    fwd_q: deque[S] = deque([start])
    bwd_q: deque[S] = deque([goal])
    # parent_map[state] = (parent_state, action_from_parent, step_cost)
    fwd_parent: dict[S, tuple[S | None, str | None, float]] = {start: (None, None, 0.0)}
    # bwd_child[state] = (next_state_toward_goal, action_toward_goal, step_cost)
    bwd_child: dict[S, tuple[S | None, str | None, float]] = {goal: (None, None, 0.0)}

    expanded = 0
    generated = 2
    max_frontier = 2

    def _stitch(meet: S) -> tuple[tuple[S, ...], tuple[str, ...], float]:
        left_states: list[S] = []
        left_actions: list[str] = []
        cost = 0.0
        cur: S | None = meet
        while cur is not None:
            left_states.append(cur)
            p, act, c = fwd_parent[cur]
            if act is not None:
                left_actions.append(act)
                cost += c
            cur = p
        left_states.reverse()
        left_actions.reverse()

        right_states: list[S] = []
        right_actions: list[str] = []
        cur = meet
        while True:
            nxt, act, c = bwd_child[cur]
            if nxt is None or act is None:
                break
            right_states.append(nxt)
            right_actions.append(act)
            cost += c
            cur = nxt

        return (tuple(left_states + right_states), tuple(left_actions + right_actions), cost)

    while fwd_q and bwd_q:
        max_frontier = max(max_frontier, len(fwd_q) + len(bwd_q))
        if expanded >= max_expansions:
            return SearchResult(
                algorithm="Bidirectional-BFS",
                status="expansion_limit",
                path=(),
                actions=(),
                total_cost=math.inf,
                expanded_states=expanded,
                generated_states=generated,
                max_frontier_size=max_frontier,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )

        if len(fwd_q) <= len(bwd_q):
            cur = fwd_q.popleft()
            expanded += 1
            for trans in problem.successors(cur):
                if not allow_weighted and abs(trans.step_cost - 1.0) > 1e-9:
                    raise ValueError(
                        f"Bidirectional BFS requires unit step costs (got {trans.step_cost}); "
                        "pass allow_weighted=True to allow hop-optimal non-weighted search."
                    )
                if trans.next_state not in fwd_parent:
                    fwd_parent[trans.next_state] = (cur, trans.action, trans.step_cost)
                    generated += 1
                    if trans.next_state in bwd_child:
                        p, acts, cost = _stitch(trans.next_state)
                        return SearchResult(
                            algorithm="Bidirectional-BFS",
                            status="found",
                            path=p,
                            actions=acts,
                            total_cost=cost,
                            expanded_states=expanded,
                            generated_states=generated,
                            max_frontier_size=max_frontier,
                            runtime_ms=(time.perf_counter() - t0) * 1000.0,
                        )
                    fwd_q.append(trans.next_state)
        else:
            cur = bwd_q.popleft()
            expanded += 1
            for trans in problem.predecessors(cur):
                if not allow_weighted and abs(trans.step_cost - 1.0) > 1e-9:
                    raise ValueError(
                        f"Bidirectional BFS requires unit step costs (got {trans.step_cost}); "
                        "pass allow_weighted=True to allow hop-optimal non-weighted search."
                    )
                prev_state = trans.next_state
                if prev_state not in bwd_child:
                    bwd_child[prev_state] = (cur, trans.action, trans.step_cost)
                    generated += 1
                    if prev_state in fwd_parent:
                        p, acts, cost = _stitch(prev_state)
                        return SearchResult(
                            algorithm="Bidirectional-BFS",
                            status="found",
                            path=p,
                            actions=acts,
                            total_cost=cost,
                            expanded_states=expanded,
                            generated_states=generated,
                            max_frontier_size=max_frontier,
                            runtime_ms=(time.perf_counter() - t0) * 1000.0,
                        )
                    bwd_q.append(prev_state)

    return SearchResult(
        algorithm="Bidirectional-BFS",
        status="failure",
        path=(),
        actions=(),
        total_cost=math.inf,
        expanded_states=expanded,
        generated_states=generated,
        max_frontier_size=max_frontier,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
    )
