"""Constraint propagation: Forward Checking and Mackworth's AC-3 algorithm (AI-007)."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable, Mapping
from typing import Any

from .csp_model import CSP


def enforce_unary_consistency(
    csp: CSP,
    domains: Mapping[str, list[Any]],
    counter: list[int] | None = None,
) -> tuple[bool, dict[str, list[Any]], int]:
    """Filter each variable's domain against all unary constraints (node consistency)."""
    updated = {v: list(vals) for v, vals in domains.items()}
    pruned = 0
    for c in csp.constraints:
        if c.arity == 1:
            var = c.scope[0]
            kept = []
            for val in updated[var]:
                if counter is not None:
                    counter[0] += 1
                if c.predicate({var: val}):
                    kept.append(val)
                else:
                    pruned += 1
            if not kept:
                return (False, updated, pruned)
            updated[var] = kept
    return (True, updated, pruned)


def forward_check(
    csp: CSP,
    var: str,
    value: Any,
    assignment: Mapping[str, Any],
    domains: Mapping[str, list[Any]],
    counter: list[int] | None = None,
) -> tuple[bool, dict[str, list[Any]], int]:
    """Prune values from unassigned binary neighbors inconsistent with var=value."""
    updated = {v: list(vals) for v, vals in domains.items()}
    updated[var] = [value]
    pruned = 0

    for nb in csp.neighbors(var):
        if nb in assignment:
            continue
        constraints = csp.binary_constraints_between(var, nb)
        kept = []
        for nb_val in updated[nb]:
            pair = {var: value, nb: nb_val}
            ok = True
            for c in constraints:
                if counter is not None:
                    counter[0] += 1
                if not c.predicate(pair):
                    ok = False
                    break
            if ok:
                kept.append(nb_val)
            else:
                pruned += 1
        if not kept:
            return (False, updated, pruned)
        updated[nb] = kept
    return (True, updated, pruned)


def _revise(
    csp: CSP,
    xi: str,
    xj: str,
    domains: dict[str, list[Any]],
    counter: list[int] | None = None,
) -> int:
    """Remove values from domains[xi] having no supporting value in domains[xj]."""
    constraints = csp.binary_constraints_between(xi, xj)
    if not constraints:
        return 0

    kept: list[Any] = []
    removed = 0
    for x_val in domains[xi]:
        supported = False
        for y_val in domains[xj]:
            pair = {xi: x_val, xj: y_val}
            ok = True
            for c in constraints:
                if counter is not None:
                    counter[0] += 1
                if not c.predicate(pair):
                    ok = False
                    break
            if ok:
                supported = True
                break
        if supported:
            kept.append(x_val)
        else:
            removed += 1
    domains[xi] = kept
    return removed


def ac3(
    csp: CSP,
    domains: Mapping[str, list[Any]],
    *,
    initial_arcs: Iterable[tuple[str, str]] | None = None,
    counter: list[int] | None = None,
) -> tuple[bool, dict[str, list[Any]], int]:
    """Mackworth's AC-3 arc consistency algorithm.

    Returns (is_consistent, reduced_domains, total_pruned_values).
    Time Complexity: O(e * d^3) for e binary constraints and max domain size d.
    """
    updated = {v: list(vals) for v, vals in domains.items()}
    if initial_arcs is None:
        queue: deque[tuple[str, str]] = deque(
            (xi, xj)
            for xi in csp.variables
            for xj in csp.neighbors(xi)
        )
    else:
        queue = deque(initial_arcs)

    total_pruned = 0
    while queue:
        xi, xj = queue.popleft()
        removed = _revise(csp, xi, xj, updated, counter=counter)
        if removed > 0:
            total_pruned += removed
            if not updated[xi]:
                return (False, updated, total_pruned)
            for xk in csp.neighbors(xi):
                if xk != xj:
                    queue.append((xk, xi))
    return (True, updated, total_pruned)
