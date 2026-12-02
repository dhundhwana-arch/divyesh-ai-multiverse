"""Configurable Backtracking CSP Solver with MRV, Degree, LCV, Forward Checking & AC-3 (AI-007)."""

from __future__ import annotations

import time
from typing import Any

from .csp_model import CSP, CSPSolution, SearchStats
from .heuristics import VALUE_STRATEGIES, VARIABLE_STRATEGIES, order_domain_values, select_unassigned_variable
from .propagation import ac3, enforce_unary_consistency, forward_check

INFERENCE_MODES = ("none", "forward_checking", "ac3")


def solve_backtracking(
    csp: CSP,
    *,
    variable_ordering: str = "first",
    value_ordering: str = "natural",
    inference: str = "none",
    max_nodes: int = 200_000,
) -> CSPSolution:
    """Solve a CSP using backtracking with selectable ordering heuristics and inference."""
    if variable_ordering not in VARIABLE_STRATEGIES:
        raise ValueError(f"Unsupported variable_ordering {variable_ordering!r}.")
    if value_ordering not in VALUE_STRATEGIES:
        raise ValueError(f"Unsupported value_ordering {value_ordering!r}.")
    if inference not in INFERENCE_MODES:
        raise ValueError(f"Unsupported inference {inference!r}; expected {INFERENCE_MODES}.")
    if isinstance(max_nodes, bool) or not isinstance(max_nodes, int) or max_nodes <= 0:
        raise ValueError("max_nodes must be a positive integer.")

    t0 = time.perf_counter()
    checks = [0]
    nodes = 0
    backtracks = 0
    pruned_total = 0
    node_limit_hit = False

    solver_name = f"BT(var={variable_ordering}, val={value_ordering}, inf={inference})"
    domains: dict[str, list[Any]] = {v: list(csp.domains[v]) for v in csp.variables}

    # Pre-filter unary constraints (node consistency)
    ok_unary, domains, pruned_u = enforce_unary_consistency(csp, domains, counter=checks)
    pruned_total += pruned_u
    if not ok_unary:
        return CSPSolution(
            solver=solver_name,
            solved=False,
            assignment={},
            stats=SearchStats(0, 0, checks[0], pruned_total, (time.perf_counter() - t0) * 1000.0),
            notes="Unsatisfiable during initial node (unary) consistency.",
        )

    # Initial AC-3 preprocessing if AC-3 inference is enabled
    if inference == "ac3":
        ok_ac3, domains, pruned_ac = ac3(csp, domains, counter=checks)
        pruned_total += pruned_ac
        if not ok_ac3:
            return CSPSolution(
                solver=solver_name,
                solved=False,
                assignment={},
                stats=SearchStats(0, 0, checks[0], pruned_total, (time.perf_counter() - t0) * 1000.0),
                notes="Unsatisfiable detected during initial AC-3 propagation.",
            )

    def _search(assignment: dict[str, Any], cur_domains: dict[str, list[Any]]) -> dict[str, Any] | None:
        nonlocal nodes, backtracks, pruned_total, node_limit_hit
        if len(assignment) == len(csp.variables):
            return dict(assignment)
        if nodes >= max_nodes:
            node_limit_hit = True
            return None

        var = select_unassigned_variable(csp, assignment, cur_domains, strategy=variable_ordering)
        ordered_vals = order_domain_values(
            csp, var, assignment, cur_domains, strategy=value_ordering, counter=checks
        )

        for val in ordered_vals:
            nodes += 1
            if nodes > max_nodes:
                node_limit_hit = True
                return None
            if not csp.is_consistent(var, val, assignment, counter=checks):
                continue

            assignment[var] = val
            next_domains = cur_domains
            consistent_inf = True

            if inference == "forward_checking":
                consistent_inf, next_domains, p = forward_check(
                    csp, var, val, assignment, cur_domains, counter=checks
                )
                pruned_total += p
            elif inference == "ac3":
                # Maintaining Arc Consistency (MAC): restrict var=[val] and propagate arcs into var
                restricted = {k: list(v) for k, v in cur_domains.items()}
                restricted[var] = [val]
                arcs = [(nb, var) for nb in csp.neighbors(var) if nb not in assignment]
                consistent_inf, next_domains, p = ac3(csp, restricted, initial_arcs=arcs, counter=checks)
                pruned_total += p

            if consistent_inf:
                sol = _search(assignment, next_domains)
                if sol is not None:
                    return sol
                if node_limit_hit:
                    del assignment[var]
                    return None

            del assignment[var]
            backtracks += 1
        return None

    solution = _search({}, domains)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    notes = "Node limit reached before exhausting search space." if node_limit_hit else ""
    return CSPSolution(
        solver=solver_name,
        solved=(solution is not None),
        assignment=solution or {},
        stats=SearchStats(nodes, backtracks, checks[0], pruned_total, elapsed_ms),
        notes=notes,
    )
