"""Heuristic validation helpers: admissibility, consistency, and dominance checks (AI-005)."""

from __future__ import annotations

import heapq
import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from .problem import ReversibleSearchProblem, S

HeuristicFn = Callable[[S], float]


@dataclass(frozen=True)
class HeuristicAuditReport:
    """Empirical audit of a heuristic over a finite reversible state space."""

    states_checked: int
    admissible: bool
    consistent: bool
    admissibility_violations: int
    consistency_violations: int


def compute_exact_goal_distances(problem: ReversibleSearchProblem[S]) -> dict[S, float]:
    """Compute exact optimal remaining cost h*(s) for all states reaching goal via reverse Dijkstra."""
    goal = problem.goal_state
    dist: dict[S, float] = {goal: 0.0}
    pq: list[tuple[float, int, S]] = [(0.0, 0, goal)]
    counter = 0

    while pq:
        d, _, cur = heapq.heappop(pq)
        if d > dist.get(cur, math.inf):
            continue
        for trans in problem.predecessors(cur):
            cand = d + trans.step_cost
            if cand < dist.get(trans.next_state, math.inf):
                dist[trans.next_state] = cand
                counter += 1
                heapq.heappush(pq, (cand, counter, trans.next_state))
    return dist


def audit_heuristic(
    problem: ReversibleSearchProblem[S],
    heuristic: HeuristicFn[S],
) -> HeuristicAuditReport:
    """Empirically verify admissibility (0 <= h(s) <= h*(s)) and consistency on finite spaces."""
    exact = compute_exact_goal_distances(problem)
    adm_violations = 0
    con_violations = 0

    for state, h_star in exact.items():
        h_val = float(heuristic(state))
        if h_val < -1e-9 or h_val > h_star + 1e-9:
            adm_violations += 1
        for trans in problem.successors(state):
            if trans.next_state in exact:
                h_next = float(heuristic(trans.next_state))
                if h_val > trans.step_cost + h_next + 1e-9:
                    con_violations += 1

    return HeuristicAuditReport(
        states_checked=len(exact),
        admissible=(adm_violations == 0),
        consistent=(con_violations == 0),
        admissibility_violations=adm_violations,
        consistency_violations=con_violations,
    )


def check_dominance(
    states: Iterable[S],
    h_weak: HeuristicFn[S],
    h_strong: HeuristicFn[S],
) -> bool:
    """Return True if h_strong(s) >= h_weak(s) for all states and strictly greater on at least one."""
    strictly_greater = False
    for s in states:
        v1 = float(h_weak(s))
        v2 = float(h_strong(s))
        if v2 < v1 - 1e-9:
            return False
        if v2 > v1 + 1e-9:
            strictly_greater = True
    return strictly_greater
