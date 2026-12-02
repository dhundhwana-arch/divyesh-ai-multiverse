"""Deterministic conflict resolution strategies for production rule engines (AI-004).

Supported strategies:
    - "priority":    Highest explicit rule.priority first (tie-break: specificity, rule_id).
    - "specificity": Most conditions first (tie-break: priority, rule_id).
    - "recency":     Highest max timestamp among matched working-memory facts first
                     (tie-break: priority, specificity, rule_id).
"""

from __future__ import annotations

from collections.abc import Sequence

from .rule_model import ProductionRule
from .working_memory import WorkingMemory

SUPPORTED_STRATEGIES = ("priority", "specificity", "recency")


def _rule_recency(rule: ProductionRule, wm: WorkingMemory) -> int:
    timestamps = [
        fact.timestamp
        for cond in rule.conditions
        if (fact := wm.get_fact(cond.fact_key)) is not None
    ]
    return max(timestamps) if timestamps else 0


def select_rule(
    agenda: Sequence[ProductionRule],
    wm: WorkingMemory,
    strategy: str = "priority",
) -> ProductionRule:
    """Select one rule deterministically from the matched conflict set (agenda)."""
    if not agenda:
        raise ValueError("Cannot select a rule from an empty agenda.")
    if strategy not in SUPPORTED_STRATEGIES:
        raise ValueError(
            f"Unsupported conflict resolution strategy {strategy!r}. "
            f"Expected one of {SUPPORTED_STRATEGIES}."
        )

    if strategy == "priority":
        return min(agenda, key=lambda r: (-r.priority, -r.specificity, r.rule_id))
    if strategy == "specificity":
        return min(agenda, key=lambda r: (-r.specificity, -r.priority, r.rule_id))
    return min(
        agenda,
        key=lambda r: (-_rule_recency(r, wm), -r.priority, -r.specificity, r.rule_id),
    )
