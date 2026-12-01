"""Finite-domain First-Order Logic (FOL) subset: predicates, quantifiers & rules (AI-003).

Supported Educational Subset:
    1. Ground atomic predicates: ``Predicate(arg1, arg2, ...)``
    2. Pattern queries with variables prefixed by ``?`` (e.g., ``("requires", ("ai_201", "?x"))``)
    3. Finite-domain universal (FORALL) and existential (EXISTS) quantifier evaluation
       with explicit counterexample / witness reporting.
    4. Safe finite-domain Datalog-style production rules deriving new ground facts.

Explicit Boundary:
    Does NOT implement general first-order resolution theorem proving, Skolemization,
    function symbols, or infinite Herbrand domains.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass

from .ontology import _validate_identifier


@dataclass(frozen=True)
class PredicateFact:
    """Ground atomic predicate fact such as EnrolledIn('alice', 'ai_101')."""

    predicate: str
    args: tuple[str, ...]

    def __post_init__(self) -> None:
        _validate_identifier(self.predicate, "predicate")
        if not self.args:
            raise ValueError("PredicateFact must have at least one argument.")
        for arg in self.args:
            _validate_identifier(arg, "predicate argument")

    def __str__(self) -> str:
        return f"{self.predicate}({', '.join(self.args)})"


@dataclass(frozen=True)
class QuantifierResult:
    """Outcome of evaluating FORALL or EXISTS over a finite entity domain."""

    quantifier: str
    holds: bool
    domain_size: int
    witness_or_counterexample: str | None


@dataclass(frozen=True)
class PredicateRuleDerivation:
    """Record of a ground predicate derived via variable substitution."""

    rule_name: str
    substitution: dict[str, str]
    derived_fact: PredicateFact


def _is_var(token: str) -> bool:
    return isinstance(token, str) and len(token) > 1 and token.startswith("?")


class PredicateStore:
    """Finite-domain ground predicate store supporting pattern queries and Datalog rules."""

    def __init__(self) -> None:
        self._facts: set[PredicateFact] = set()

    def add_fact(self, predicate: str, *args: str) -> PredicateFact:
        fact = PredicateFact(predicate=predicate, args=tuple(args))
        self._facts.add(fact)
        return fact

    def has_fact(self, predicate: str, *args: str) -> bool:
        return PredicateFact(predicate=predicate, args=tuple(args)) in self._facts

    @property
    def facts(self) -> tuple[PredicateFact, ...]:
        return tuple(sorted(self._facts, key=lambda f: (f.predicate, f.args)))

    def query_pattern(
        self,
        predicate: str,
        pattern: Sequence[str],
        initial_binding: dict[str, str] | None = None,
    ) -> list[dict[str, str]]:
        """Match a predicate pattern containing constants and ?variables against ground facts."""
        _validate_identifier(predicate, "predicate")
        if not pattern:
            raise ValueError("pattern must contain at least one term.")

        base = dict(initial_binding or {})
        results: list[dict[str, str]] = []

        for fact in self.facts:
            if fact.predicate != predicate or len(fact.args) != len(pattern):
                continue
            binding = dict(base)
            matched = True
            for term, actual in zip(pattern, fact.args):
                if _is_var(term):
                    if term in binding and binding[term] != actual:
                        matched = False
                        break
                    binding[term] = actual
                elif term != actual:
                    matched = False
                    break
            if matched:
                results.append(binding)
        return results

    def evaluate_forall(
        self,
        domain: Iterable[str],
        predicate_fn: Callable[[str], bool],
    ) -> QuantifierResult:
        """Evaluate FORALL x in domain: predicate_fn(x); returns first counterexample if False."""
        items = tuple(sorted(set(domain)))
        if not items:
            return QuantifierResult("FORALL", True, 0, None)
        for item in items:
            if not predicate_fn(item):
                return QuantifierResult("FORALL", False, len(items), item)
        return QuantifierResult("FORALL", True, len(items), None)

    def evaluate_exists(
        self,
        domain: Iterable[str],
        predicate_fn: Callable[[str], bool],
    ) -> QuantifierResult:
        """Evaluate EXISTS x in domain: predicate_fn(x); returns first witness if True."""
        items = tuple(sorted(set(domain)))
        for item in items:
            if predicate_fn(item):
                return QuantifierResult("EXISTS", True, len(items), item)
        return QuantifierResult("EXISTS", False, len(items), None)

    def apply_production_rule(
        self,
        rule_name: str,
        antecedents: Sequence[tuple[str, Sequence[str]]],
        consequent: tuple[str, Sequence[str]],
    ) -> list[PredicateRuleDerivation]:
        """Apply a conjunctive Datalog-style rule and materialize newly derived ground facts."""
        if not antecedents:
            raise ValueError("antecedents must not be empty.")
        bindings: list[dict[str, str]] = [{}]
        for pred, pat in antecedents:
            next_bindings: list[dict[str, str]] = []
            for b in bindings:
                next_bindings.extend(self.query_pattern(pred, pat, initial_binding=b))
            bindings = next_bindings
            if not bindings:
                break

        derivations: list[PredicateRuleDerivation] = []
        cons_pred, cons_pat = consequent
        for b in bindings:
            ground_args: list[str] = []
            for term in cons_pat:
                if _is_var(term):
                    if term not in b:
                        raise ValueError(f"Unbound variable {term!r} in rule {rule_name!r} consequent.")
                    ground_args.append(b[term])
                else:
                    ground_args.append(term)
            fact = PredicateFact(cons_pred, tuple(ground_args))
            if fact not in self._facts:
                self._facts.add(fact)
                derivations.append(PredicateRuleDerivation(rule_name, dict(b), fact))
        return derivations
