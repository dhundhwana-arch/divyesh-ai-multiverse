"""Reusable Constraint Satisfaction Problem (CSP) model supporting unary, binary & n-ary constraints (AI-007)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

PredicateFn = Callable[[Mapping[str, Any]], bool]


@dataclass(frozen=True)
class Constraint:
    """Constraint over 1 (unary), 2 (binary), or k (higher-order) variables."""

    scope: tuple[str, ...]
    predicate: PredicateFn
    name: str = ""

    def __post_init__(self) -> None:
        if not self.scope:
            raise ValueError("Constraint scope must contain at least one variable.")
        if len(set(self.scope)) != len(self.scope):
            raise ValueError(f"Constraint scope {self.scope} contains duplicate variables.")
        if not callable(self.predicate):
            raise TypeError("Constraint predicate must be callable.")

    @property
    def arity(self) -> int:
        return len(self.scope)


def binary_constraint(
    var_a: str,
    var_b: str,
    fn: Callable[[Any, Any], bool],
    name: str = "",
) -> Constraint:
    """Helper to construct a clean binary constraint from a 2-argument function."""
    return Constraint(
        scope=(var_a, var_b),
        predicate=lambda a, va=var_a, vb=var_b, f=fn: f(a[va], a[vb]),
        name=name or f"binary({var_a},{var_b})",
    )


def unary_constraint(
    var: str,
    fn: Callable[[Any], bool],
    name: str = "",
) -> Constraint:
    """Helper to construct a unary constraint on a single variable."""
    return Constraint(
        scope=(var,),
        predicate=lambda a, v=var, f=fn: f(a[v]),
        name=name or f"unary({var})",
    )


@dataclass(frozen=True)
class SearchStats:
    """Telemetry returned by CSP solvers."""

    nodes_visited: int
    backtracks: int
    constraint_checks: int
    pruned_values: int
    runtime_ms: float


@dataclass(frozen=True)
class CSPSolution:
    """Structured outcome from any CSP solver."""

    solver: str
    solved: bool
    assignment: dict[str, Any]
    stats: SearchStats
    notes: str = ""


class CSP:
    """Validated finite-domain Constraint Satisfaction Problem."""

    def __init__(
        self,
        variables: Sequence[str],
        domains: Mapping[str, Sequence[Any]],
        constraints: Sequence[Constraint],
    ) -> None:
        if not variables:
            raise ValueError("CSP must define at least one variable.")
        if len(set(variables)) != len(variables):
            raise ValueError("CSP variables must be unique.")

        self.variables: tuple[str, ...] = tuple(variables)
        var_set = set(self.variables)

        cleaned_domains: dict[str, tuple[Any, ...]] = {}
        for var in self.variables:
            if var not in domains:
                raise ValueError(f"Missing domain for variable {var!r}.")
            vals = tuple(domains[var])
            if len(vals) == 0:
                raise ValueError(f"Empty domain for variable {var!r}.")
            cleaned_domains[var] = vals
        self.domains: dict[str, tuple[Any, ...]] = cleaned_domains

        self.constraints: tuple[Constraint, ...] = tuple(constraints)
        self._constraints_by_var: dict[str, list[Constraint]] = {v: [] for v in self.variables}
        self._binary_neighbors: dict[str, set[str]] = {v: set() for v in self.variables}
        self._binary_constraints_pair: dict[tuple[str, str], list[Constraint]] = {}

        for c in self.constraints:
            for v in c.scope:
                if v not in var_set:
                    raise ValueError(f"Constraint {c.name!r} references unknown variable {v!r}.")
                self._constraints_by_var[v].append(c)
            if c.arity == 2:
                va, vb = c.scope
                self._binary_neighbors[va].add(vb)
                self._binary_neighbors[vb].add(va)
                self._binary_constraints_pair.setdefault((va, vb), []).append(c)
                self._binary_constraints_pair.setdefault((vb, va), []).append(c)

    def constraints_for(self, var: str) -> tuple[Constraint, ...]:
        return tuple(self._constraints_by_var[var])

    def neighbors(self, var: str) -> tuple[str, ...]:
        return tuple(sorted(self._binary_neighbors[var]))

    def binary_constraints_between(self, var_a: str, var_b: str) -> tuple[Constraint, ...]:
        return tuple(self._binary_constraints_pair.get((var_a, var_b), ()))

    def is_consistent(
        self,
        var: str,
        value: Any,
        assignment: Mapping[str, Any],
        counter: list[int] | None = None,
    ) -> bool:
        """Check all constraints involving var whose remaining scope variables are assigned."""
        trial = dict(assignment)
        trial[var] = value
        for c in self._constraints_by_var[var]:
            if all(v in trial for v in c.scope):
                if counter is not None:
                    counter[0] += 1
                if not c.predicate(trial):
                    return False
        return True

    def count_conflicts(
        self,
        var: str,
        value: Any,
        assignment: Mapping[str, Any],
        counter: list[int] | None = None,
    ) -> int:
        """Count violated constraints involving var if var=value in a complete assignment."""
        trial = dict(assignment)
        trial[var] = value
        conflicts = 0
        for c in self._constraints_by_var[var]:
            if all(v in trial for v in c.scope):
                if counter is not None:
                    counter[0] += 1
                if not c.predicate(trial):
                    conflicts += 1
        return conflicts

    def validate_solution(self, assignment: Mapping[str, Any]) -> bool:
        """Independently verify that every variable is assigned a valid domain value and all constraints hold."""
        if set(assignment.keys()) != set(self.variables):
            return False
        for var, val in assignment.items():
            if val not in self.domains[var]:
                return False
        return all(c.predicate(assignment) for c in self.constraints)
