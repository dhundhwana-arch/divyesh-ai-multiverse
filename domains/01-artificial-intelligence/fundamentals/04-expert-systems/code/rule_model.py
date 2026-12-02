"""Production rule representation (IF-THEN conditions, conclusions, priority & specificity) (AI-004)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .working_memory import WorkingMemory, validate_confidence

SUPPORTED_OPERATORS = ("==", "!=", "<", "<=", ">", ">=", "in")


@dataclass(frozen=True)
class Condition:
    """Atomic condition tested against a fact in WorkingMemory."""

    fact_key: str
    operator: str
    expected: Any

    def __post_init__(self) -> None:
        if not isinstance(self.fact_key, str) or not self.fact_key.strip():
            raise ValueError("Condition.fact_key must be a non-empty string.")
        if self.operator not in SUPPORTED_OPERATORS:
            raise ValueError(
                f"Unsupported operator {self.operator!r}. Expected one of {SUPPORTED_OPERATORS}."
            )

    def evaluate(self, wm: WorkingMemory) -> bool:
        """Return True iff the fact exists in WorkingMemory and satisfies the operator."""
        fact = wm.get_fact(self.fact_key)
        if fact is None:
            return False
        actual = fact.value
        op = self.operator
        if op == "==":
            return actual == self.expected
        if op == "!=":
            return actual != self.expected
        if op == "in":
            return actual in self.expected
        if isinstance(actual, (int, float)) and isinstance(self.expected, (int, float)):
            if op == "<":
                return actual < self.expected
            if op == "<=":
                return actual <= self.expected
            if op == ">":
                return actual > self.expected
            if op == ">=":
                return actual >= self.expected
        return False

    def __str__(self) -> str:
        return f"{self.fact_key} {self.operator} {self.expected!r}"


@dataclass(frozen=True)
class ProductionRule:
    """IF (all conditions) THEN (assert conclusion_key = conclusion_value)."""

    rule_id: str
    conditions: tuple[Condition, ...]
    conclusion_key: str
    conclusion_value: Any
    priority: int = 0
    rule_confidence: float = 1.0
    explanation: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.rule_id, str) or not self.rule_id.strip():
            raise ValueError("ProductionRule.rule_id must be a non-empty string.")
        if not self.conditions:
            raise ValueError(f"Rule {self.rule_id!r} must have at least one condition.")
        if not isinstance(self.conclusion_key, str) or not self.conclusion_key.strip():
            raise ValueError(f"Rule {self.rule_id!r} conclusion_key must be a non-empty string.")
        if isinstance(self.priority, bool) or not isinstance(self.priority, int):
            raise TypeError(f"Rule {self.rule_id!r} priority must be an integer.")
        validate_confidence(self.rule_confidence)

    @property
    def specificity(self) -> int:
        """Number of antecedent conditions (more specific rules have more conditions)."""
        return len(self.conditions)

    def matches(self, wm: WorkingMemory) -> bool:
        return all(cond.evaluate(wm) for cond in self.conditions)
