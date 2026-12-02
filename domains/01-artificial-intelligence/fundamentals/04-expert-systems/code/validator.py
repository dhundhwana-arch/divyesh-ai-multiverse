"""Knowledge Base validator detecting contradictory rules, cycles, and unreachable rules (AI-004)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .rule_model import ProductionRule


@dataclass(frozen=True)
class ValidationReport:
    """Structural and logical audit of a production rule base."""

    is_valid: bool
    contradictory_rule_pairs: tuple[tuple[str, str, str], ...]
    dependency_cycles: tuple[tuple[str, ...], ...]
    unreachable_rules: tuple[str, ...]

    def render(self) -> str:
        return "\n".join([
            f"  Valid Knowledge Base    : {self.is_valid}",
            f"  Contradictory Rule Pairs: {list(self.contradictory_rule_pairs) or 'none'}",
            f"  Rule Dependency Cycles  : {[list(c) for c in self.dependency_cycles] or 'none'}",
            f"  Unreachable Rules       : {list(self.unreachable_rules) or 'none'}",
        ])


def validate_rule_base(
    rules: Sequence[ProductionRule],
    *,
    askable_or_input_facts: set[str] | None = None,
) -> ValidationReport:
    """Inspect a rule base for contradictory rules, cycles, and unreachable rules."""
    contradictory: list[tuple[str, str, str]] = []
    for i in range(len(rules)):
        for j in range(i + 1, len(rules)):
            r1, r2 = rules[i], rules[j]
            if (
                frozenset(r1.conditions) == frozenset(r2.conditions)
                and r1.conclusion_key == r2.conclusion_key
                and r1.conclusion_value != r2.conclusion_value
            ):
                contradictory.append((r1.rule_id, r2.rule_id, r1.conclusion_key))

    # Build dependency graph: condition fact_key -> conclusion_key
    adj: dict[str, set[str]] = {}
    concluded_keys: set[str] = set()
    for r in rules:
        concluded_keys.add(r.conclusion_key)
        for c in r.conditions:
            adj.setdefault(c.fact_key, set()).add(r.conclusion_key)

    state: dict[str, int] = {}
    path: list[str] = []
    cycles: set[tuple[str, ...]] = set()

    def dfs(node: str) -> None:
        state[node] = 1
        path.append(node)
        for nxt in sorted(adj.get(node, ())):
            if state.get(nxt, 0) == 1:
                idx = path.index(nxt)
                cycles.add(tuple(path[idx:] + [nxt]))
            elif state.get(nxt, 0) == 0:
                dfs(nxt)
        path.pop()
        state[node] = 2

    for node in sorted(adj):
        if state.get(node, 0) == 0:
            dfs(node)

    # Unreachable rules: if askable_or_input_facts is provided, any condition key
    # that is neither an input/askable fact nor concluded by any rule makes the rule unreachable.
    unreachable: list[str] = []
    if askable_or_input_facts is not None:
        available = set(askable_or_input_facts) | concluded_keys
        for r in rules:
            if any(c.fact_key not in available for c in r.conditions):
                unreachable.append(r.rule_id)

    is_valid = (len(contradictory) == 0) and (len(cycles) == 0) and (len(unreachable) == 0)
    return ValidationReport(
        is_valid=is_valid,
        contradictory_rule_pairs=tuple(contradictory),
        dependency_cycles=tuple(sorted(cycles)),
        unreachable_rules=tuple(sorted(unreachable)),
    )
