"""Evaluation framework for symbolic reasoning engines (AI-002).

Measures query accuracy, soundness against expected truth values, rules evaluated,
derivation steps, and execution latency for Forward vs. Backward Chaining.
"""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass

from .backward_chaining import backward_chain
from .forward_chaining import forward_chain
from .knowledge_base import KnowledgeBase, Literal


@dataclass(frozen=True)
class QueryCase:
    """Labeled test query for evaluating a symbolic inference engine."""

    goal: Literal
    expected_proved: bool


@dataclass(frozen=True)
class SymbolicEvalReport:
    """Aggregated evaluation report for a single reasoning strategy."""

    engine: str
    total_queries: int
    correct_predictions: int
    accuracy: float
    total_rules_evaluated: int
    total_steps_recorded: int
    total_runtime_ms: float


def evaluate_engine(
    kb: KnowledgeBase,
    cases: Sequence[QueryCase],
    *,
    engine: str = "backward",
) -> SymbolicEvalReport:
    """Benchmark either 'forward' or 'backward' chaining on a set of QueryCases."""
    if not isinstance(kb, KnowledgeBase):
        raise TypeError("kb must be a KnowledgeBase instance.")
    if not cases:
        raise ValueError("cases must contain at least one QueryCase.")
    if engine not in ("forward", "backward"):
        raise ValueError("engine must be 'forward' or 'backward'.")

    correct = 0
    total_rules = 0
    total_steps = 0
    t0 = time.perf_counter()

    for case in cases:
        if engine == "forward":
            res = forward_chain(kb, goal=case.goal)
            proved = res.goal_reached
            total_rules += res.rules_evaluated
            total_steps += len(res.trace.steps)
        else:
            res = backward_chain(kb, case.goal[0], case.goal[1])
            proved = res.proved
            total_rules += res.rules_evaluated
            total_steps += len(res.trace.steps)

        if proved == case.expected_proved:
            correct += 1

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return SymbolicEvalReport(
        engine=engine,
        total_queries=len(cases),
        correct_predictions=correct,
        accuracy=correct / len(cases),
        total_rules_evaluated=total_rules,
        total_steps_recorded=total_steps,
        total_runtime_ms=elapsed_ms,
    )
