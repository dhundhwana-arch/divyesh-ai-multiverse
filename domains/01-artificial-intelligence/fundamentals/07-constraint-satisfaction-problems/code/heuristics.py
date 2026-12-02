"""CSP variable and value ordering heuristics: MRV, Degree, and LCV (AI-007)."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .csp_model import CSP

VARIABLE_STRATEGIES = ("first", "mrv", "degree", "mrv_degree")
VALUE_STRATEGIES = ("natural", "lcv")


def unassigned_degree(csp: CSP, var: str, assignment: Mapping[str, Any]) -> int:
    """Count constraints connecting var to currently unassigned neighbors."""
    return sum(1 for nb in csp.neighbors(var) if nb not in assignment)


def select_unassigned_variable(
    csp: CSP,
    assignment: Mapping[str, Any],
    domains: Mapping[str, list[Any]],
    strategy: str = "first",
) -> str:
    """Choose the next unassigned variable deterministically according to strategy."""
    if strategy not in VARIABLE_STRATEGIES:
        raise ValueError(f"Unsupported variable strategy {strategy!r}; expected {VARIABLE_STRATEGIES}.")

    unassigned = [v for v in csp.variables if v not in assignment]
    if not unassigned:
        raise ValueError("No unassigned variables remain.")

    if strategy == "first":
        return unassigned[0]
    if strategy == "mrv":
        return min(unassigned, key=lambda v: (len(domains[v]), v))
    if strategy == "degree":
        return min(unassigned, key=lambda v: (-unassigned_degree(csp, v, assignment), v))
    # mrv_degree: Minimum Remaining Values with Degree heuristic tie-breaker
    return min(
        unassigned,
        key=lambda v: (len(domains[v]), -unassigned_degree(csp, v, assignment), v),
    )


def order_domain_values(
    csp: CSP,
    var: str,
    assignment: Mapping[str, Any],
    domains: Mapping[str, list[Any]],
    strategy: str = "natural",
    counter: list[int] | None = None,
) -> list[Any]:
    """Order candidate values for var using natural order or Least Constraining Value (LCV)."""
    if strategy not in VALUE_STRATEGIES:
        raise ValueError(f"Unsupported value strategy {strategy!r}; expected {VALUE_STRATEGIES}.")

    values = list(domains[var])
    if strategy == "natural" or len(values) <= 1:
        return values

    # LCV: count how many neighbor domain values are ruled out by var=val; fewer eliminations first.
    unassigned_neighbors = [nb for nb in csp.neighbors(var) if nb not in assignment]

    def eliminated_count(val: Any) -> int:
        ruled_out = 0
        for nb in unassigned_neighbors:
            constraints = csp.binary_constraints_between(var, nb)
            for nb_val in domains[nb]:
                pair = {var: val, nb: nb_val}
                for c in constraints:
                    if counter is not None:
                        counter[0] += 1
                    if not c.predicate(pair):
                        ruled_out += 1
                        break
        return ruled_out

    return sorted(values, key=lambda val: (eliminated_count(val), str(val)))
