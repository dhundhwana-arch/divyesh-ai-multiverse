"""Backward-chaining (goal-driven) inference engine with cycle detection (AI-002).

Starts from a query literal and recursively attempts to prove rule premises
until reaching asserted base facts. Tracks active goals on the recursion stack
so cyclic rules terminate cleanly without infinite recursion.

Time Complexity:
    O(R * P) on acyclic propositional Horn bases with memoized proven literals;
    bounded by max_depth and active-path cycle detection on cyclic graphs.
Space Complexity:
    O(D + F) where D is maximum proof depth and F is the number of proven literals.
"""

from __future__ import annotations

from dataclasses import dataclass

from .inference_trace import InferenceTrace
from .knowledge_base import KnowledgeBase, Literal


@dataclass(frozen=True)
class BackwardChainResult:
    """Structured result of a backward-chaining proof attempt."""

    goal: Literal
    proved: bool
    cycle_detected: bool
    rules_evaluated: int
    base_facts: frozenset[Literal]
    trace: InferenceTrace


def backward_chain(
    kb: KnowledgeBase,
    goal_symbol: str,
    goal_value: bool = True,
    *,
    max_depth: int = 50,
) -> BackwardChainResult:
    """Attempt to prove (goal_symbol, goal_value) using goal-driven backward chaining."""
    if not isinstance(kb, KnowledgeBase):
        raise TypeError("kb must be a KnowledgeBase instance.")
    if not isinstance(goal_symbol, str) or not goal_symbol.strip():
        raise ValueError("goal_symbol must be a non-empty string.")
    if not isinstance(goal_value, bool):
        raise TypeError("goal_value must be bool.")
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth <= 0:
        raise ValueError("max_depth must be a positive integer.")

    goal: Literal = (goal_symbol, goal_value)
    base_facts = frozenset(kb.literals)
    trace = InferenceTrace()
    proven: set[Literal] = set(base_facts)
    stats = {"rules_evaluated": 0, "cycle_detected": False}

    # Pre-index rules by conclusion literal in deterministic order.
    rules_by_conclusion: dict[Literal, list] = {}
    for rule in kb.rules:
        rules_by_conclusion.setdefault(rule.conclusion, []).append(rule)

    def _prove(target: Literal, visiting: frozenset[Literal], depth: int) -> bool:
        if target in proven:
            return True
        if target in visiting:
            stats["cycle_detected"] = True
            return False
        if depth > max_depth:
            return False

        next_visiting = visiting | {target}
        for rule in rules_by_conclusion.get(target, ()):
            stats["rules_evaluated"] += 1
            if all(_prove(prem, next_visiting, depth + 1) for prem in rule.premises):
                proven.add(target)
                trace.record(
                    engine="BackwardChain",
                    rule_id=rule.rule_id,
                    premises_used=rule.premises,
                    derived_fact=target,
                    explanation=rule.explanation,
                    depth=depth,
                )
                return True
        return False

    proved = _prove(goal, frozenset(), 0)
    return BackwardChainResult(
        goal=goal,
        proved=proved,
        cycle_detected=stats["cycle_detected"],
        rules_evaluated=stats["rules_evaluated"],
        base_facts=base_facts,
        trace=trace,
    )
