"""Forward-chaining (data-driven) Modus Ponens inference engine (AI-002).

Time Complexity:
    O(I * R * P) where I <= min(max_iterations, R) is the number of passes,
    R is the number of rules, and P is the maximum number of premises per rule.
Space Complexity:
    O(F + R) for working memory facts, fired rule tracking, and trace records.
"""

from __future__ import annotations

from dataclasses import dataclass

from .inference_trace import InferenceTrace
from .knowledge_base import KnowledgeBase, Literal


@dataclass(frozen=True)
class ForwardChainResult:
    """Structured result of running forward chaining."""

    initial_facts: frozenset[Literal]
    final_facts: frozenset[Literal]
    newly_derived: tuple[Literal, ...]
    goal: Literal | None
    goal_reached: bool
    iterations: int
    rules_evaluated: int
    trace: InferenceTrace


def forward_chain(
    kb: KnowledgeBase,
    *,
    goal: Literal | None = None,
    max_iterations: int = 100,
) -> ForwardChainResult:
    """Execute deterministic forward chaining on a copy of the KnowledgeBase.

    Safely terminates on cyclic rules because each rule fires at most once and
    known literals are never re-added indefinitely.
    """
    if not isinstance(kb, KnowledgeBase):
        raise TypeError("kb must be a KnowledgeBase instance.")
    if isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or max_iterations <= 0:
        raise ValueError("max_iterations must be a positive integer.")

    working_kb = kb.clone()
    initial_facts = frozenset(working_kb.literals)
    trace = InferenceTrace()
    fired_rules: set[str] = set()
    newly_derived: list[Literal] = []
    rules_evaluated = 0
    iterations = 0

    if goal is not None and working_kb.has_literal(goal):
        return ForwardChainResult(
            initial_facts=initial_facts,
            final_facts=frozenset(working_kb.literals),
            newly_derived=(),
            goal=goal,
            goal_reached=True,
            iterations=0,
            rules_evaluated=0,
            trace=trace,
        )

    ordered_rules = working_kb.rules
    for iteration in range(1, max_iterations + 1):
        iterations = iteration
        progressed = False

        for rule in ordered_rules:
            if rule.rule_id in fired_rules:
                continue
            rules_evaluated += 1
            if all(working_kb.has_literal(prem) for prem in rule.premises):
                fired_rules.add(rule.rule_id)
                if not working_kb.has_literal(rule.conclusion):
                    working_kb.add_fact(
                        rule.conclusion[0],
                        rule.conclusion[1],
                        source=f"rule:{rule.rule_id}",
                    )
                    newly_derived.append(rule.conclusion)
                    trace.record(
                        engine="ForwardChain",
                        rule_id=rule.rule_id,
                        premises_used=rule.premises,
                        derived_fact=rule.conclusion,
                        explanation=rule.explanation,
                    )
                    progressed = True
                    if goal is not None and rule.conclusion == goal:
                        return ForwardChainResult(
                            initial_facts=initial_facts,
                            final_facts=frozenset(working_kb.literals),
                            newly_derived=tuple(newly_derived),
                            goal=goal,
                            goal_reached=True,
                            iterations=iterations,
                            rules_evaluated=rules_evaluated,
                            trace=trace,
                        )

        if not progressed:
            break

    return ForwardChainResult(
        initial_facts=initial_facts,
        final_facts=frozenset(working_kb.literals),
        newly_derived=tuple(newly_derived),
        goal=goal,
        goal_reached=(goal is not None and working_kb.has_literal(goal)),
        iterations=iterations,
        rules_evaluated=rules_evaluated,
        trace=trace,
    )
