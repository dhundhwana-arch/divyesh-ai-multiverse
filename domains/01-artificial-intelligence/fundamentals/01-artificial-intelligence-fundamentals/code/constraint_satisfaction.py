"""Constraint Satisfaction Problem (CSP) solver with MRV and forward checking (AI-001).

Formulates a problem as (Variables, Domains, Binary Constraints) and finds an
assignment satisfying all constraints simultaneously.

Time Complexity:
    O(d^n) in the worst case for n variables with maximum domain size d.
    Minimum Remaining Values (MRV) and forward checking prune inconsistent
    branches early, dramatically reducing explored states on structured problems.
Space Complexity:
    O(n * d) to maintain the recursion stack and pruned domain copies.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

ConstraintFn = Callable[[Any, Any], bool]


@dataclass(frozen=True)
class BinaryConstraint:
    """Constraint relating two distinct variables."""

    var_a: str
    var_b: str
    predicate: ConstraintFn
    description: str = ""

    def __post_init__(self) -> None:
        if not self.var_a or not self.var_b:
            raise ValueError("Constraint variables must be non-empty strings.")
        if self.var_a == self.var_b:
            raise ValueError("BinaryConstraint must reference two distinct variables.")
        if not callable(self.predicate):
            raise TypeError("Constraint predicate must be callable.")


@dataclass(frozen=True)
class CSPProblem:
    """Immutable specification of a binary Constraint Satisfaction Problem."""

    variables: tuple[str, ...]
    domains: Mapping[str, tuple[Any, ...]]
    constraints: tuple[BinaryConstraint, ...]

    def __post_init__(self) -> None:
        if not self.variables:
            raise ValueError("CSPProblem requires at least one variable.")
        if len(set(self.variables)) != len(self.variables):
            raise ValueError("CSP variables must be unique.")
        for var in self.variables:
            if var not in self.domains:
                raise ValueError(f"Domain missing for variable {var!r}.")
            if len(self.domains[var]) == 0:
                raise ValueError(f"Domain for variable {var!r} must not be empty.")
        var_set = set(self.variables)
        for constraint in self.constraints:
            if constraint.var_a not in var_set or constraint.var_b not in var_set:
                raise ValueError(
                    f"Constraint ({constraint.var_a}, {constraint.var_b}) references unknown variable."
                )


@dataclass(frozen=True)
class CSPResult:
    """Output of solving a CSP."""

    solved: bool
    assignment: dict[str, Any]
    backtracks: int
    constraint_checks: int


def solve_csp(problem: CSPProblem) -> CSPResult:
    """Solve a CSP using backtracking with MRV variable ordering and forward checking."""
    if not isinstance(problem, CSPProblem):
        raise TypeError("problem must be a CSPProblem instance.")

    # Index constraints by variable pair for fast lookup.
    neighbors: dict[str, list[tuple[str, ConstraintFn]]] = {v: [] for v in problem.variables}
    for c in problem.constraints:
        neighbors[c.var_a].append((c.var_b, c.predicate))
        # Reverse argument order when checking from var_b to var_a.
        neighbors[c.var_b].append((c.var_a, lambda val_b, val_a, pred=c.predicate: pred(val_a, val_b)))

    stats = {"backtracks": 0, "checks": 0}

    def select_unassigned_variable(
        assignment: dict[str, Any],
        current_domains: dict[str, list[Any]],
    ) -> str:
        unassigned = [v for v in problem.variables if v not in assignment]
        # Minimum Remaining Values (MRV), deterministic tie-break by variable name.
        return min(unassigned, key=lambda v: (len(current_domains[v]), v))

    def is_consistent(var: str, value: Any, assignment: dict[str, Any]) -> bool:
        for other, predicate in neighbors[var]:
            if other in assignment:
                stats["checks"] += 1
                if not predicate(value, assignment[other]):
                    return False
        return True

    def forward_check(
        var: str,
        value: Any,
        assignment: dict[str, Any],
        current_domains: dict[str, list[Any]],
    ) -> dict[str, list[Any]] | None:
        updated = {k: list(v) for k, v in current_domains.items()}
        updated[var] = [value]
        for other, predicate in neighbors[var]:
            if other not in assignment:
                filtered = []
                for candidate in updated[other]:
                    stats["checks"] += 1
                    if predicate(value, candidate):
                        filtered.append(candidate)
                if not filtered:
                    return None
                updated[other] = filtered
        return updated

    def backtrack(
        assignment: dict[str, Any],
        current_domains: dict[str, list[Any]],
    ) -> dict[str, Any] | None:
        if len(assignment) == len(problem.variables):
            return dict(assignment)

        var = select_unassigned_variable(assignment, current_domains)
        for value in current_domains[var]:
            if is_consistent(var, value, assignment):
                assignment[var] = value
                pruned = forward_check(var, value, assignment, current_domains)
                if pruned is not None:
                    solution = backtrack(assignment, pruned)
                    if solution is not None:
                        return solution
                del assignment[var]
                stats["backtracks"] += 1
        return None

    initial_domains = {v: list(problem.domains[v]) for v in problem.variables}
    solution = backtrack({}, initial_domains)
    return CSPResult(
        solved=solution is not None,
        assignment=solution or {},
        backtracks=stats["backtracks"],
        constraint_checks=stats["checks"],
    )


def build_exam_scheduling_csp() -> CSPProblem:
    """Small university exam scheduling CSP (no overlapping slots for conflicting courses)."""
    variables = ("Algorithms", "AI_Fundamentals", "Databases", "Networks")
    slots = ("Mon_AM", "Mon_PM", "Tue_AM")
    domains = {v: slots for v in variables}
    not_equal: ConstraintFn = lambda a, b: a != b
    conflicts = [
        ("Algorithms", "AI_Fundamentals"),
        ("Algorithms", "Databases"),
        ("AI_Fundamentals", "Networks"),
        ("Databases", "Networks"),
    ]
    constraints = tuple(
        BinaryConstraint(a, b, not_equal, f"{a} and {b} share students")
        for a, b in conflicts
    )
    return CSPProblem(variables=variables, domains=domains, constraints=constraints)


if __name__ == "__main__":
    csp = build_exam_scheduling_csp()
    res = solve_csp(csp)
    print("Exam Scheduling CSP Demo")
    print(f"  Solved: {res.solved} | Backtracks: {res.backtracks} | Checks: {res.constraint_checks}")
    for course, slot in sorted(res.assignment.items()):
        print(f"    {course}: {slot}")
