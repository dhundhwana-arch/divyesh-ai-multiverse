"""Rule conflict, contradiction, and cycle detector for symbolic knowledge bases (AI-002).

Detects four structural or logical defects:
1. Direct fact contradictions: both (P, True) and (P, False) asserted in the KB.
2. Derived contradictions: forward chaining derives opposite truth values for the same symbol.
3. Conflicting rules: two rules with identical premise sets concluding P and NOT P.
4. Rule cycles: directed cycles in the rule premise -> conclusion dependency graph.
"""

from __future__ import annotations

from dataclasses import dataclass

from .forward_chaining import forward_chain
from .knowledge_base import KnowledgeBase


@dataclass(frozen=True)
class ConflictReport:
    """Comprehensive consistency audit of a symbolic KnowledgeBase."""

    is_consistent: bool
    direct_fact_contradictions: tuple[str, ...]
    derived_contradictions: tuple[str, ...]
    conflicting_rule_pairs: tuple[tuple[str, str, str], ...]  # (rule_a, rule_b, symbol)
    cyclic_rules: tuple[tuple[str, ...], ...]

    def render(self) -> str:
        lines = [f"  Consistent Knowledge Base : {self.is_consistent}"]
        lines.append(
            f"  Direct Fact Contradictions: {list(self.direct_fact_contradictions) or 'none'}"
        )
        lines.append(
            f"  Derived Contradictions    : {list(self.derived_contradictions) or 'none'}"
        )
        lines.append(
            f"  Conflicting Rule Pairs    : {list(self.conflicting_rule_pairs) or 'none'}"
        )
        lines.append(
            f"  Rule Dependency Cycles    : {[list(c) for c in self.cyclic_rules] or 'none'}"
        )
        return "\n".join(lines)


def _find_rule_cycles(kb: KnowledgeBase) -> tuple[tuple[str, ...], ...]:
    """Detect directed cycles among symbol dependencies induced by Horn rules."""
    adj: dict[str, list[str]] = {}
    for rule in kb.rules:
        conc_sym = rule.conclusion[0]
        for prem_sym, _ in rule.premises:
            adj.setdefault(prem_sym, []).append(conc_sym)

    for k in adj:
        adj[k] = sorted(set(adj[k]))

    cycles: set[tuple[str, ...]] = set()
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done
    path: list[str] = []

    def dfs(node: str) -> None:
        state[node] = 1
        path.append(node)
        for nxt in adj.get(node, ()):
            if state.get(nxt, 0) == 1:
                idx = path.index(nxt)
                cycle = tuple(path[idx:] + [nxt])
                cycles.add(cycle)
            elif state.get(nxt, 0) == 0:
                dfs(nxt)
        path.pop()
        state[node] = 2

    for node in sorted(adj):
        if state.get(node, 0) == 0:
            dfs(node)

    return tuple(sorted(cycles))


def detect_conflicts(kb: KnowledgeBase) -> ConflictReport:
    """Audit a KnowledgeBase for contradictions, conflicting rules, and cycles."""
    if not isinstance(kb, KnowledgeBase):
        raise TypeError("kb must be a KnowledgeBase instance.")

    # 1. Direct fact contradictions
    all_symbols = sorted({sym for sym, _ in kb.literals})
    direct = tuple(sym for sym in all_symbols if len(kb.get_fact_values(sym)) > 1)

    # 2. Derived contradictions via forward chaining
    fc = forward_chain(kb)
    derived_polarities: dict[str, set[bool]] = {}
    for sym, val in fc.final_facts:
        derived_polarities.setdefault(sym, set()).add(val)
    derived = tuple(
        sorted(
            sym
            for sym, vals in derived_polarities.items()
            if len(vals) > 1 and sym not in direct
        )
    )

    # 3. Conflicting rule pairs (identical premises, opposite conclusions on same symbol)
    conflicting_pairs: list[tuple[str, str, str]] = []
    rules = kb.rules
    for i in range(len(rules)):
        for j in range(i + 1, len(rules)):
            r1, r2 = rules[i], rules[j]
            if (
                frozenset(r1.premises) == frozenset(r2.premises)
                and r1.conclusion[0] == r2.conclusion[0]
                and r1.conclusion[1] != r2.conclusion[1]
            ):
                conflicting_pairs.append((r1.rule_id, r2.rule_id, r1.conclusion[0]))

    # 4. Dependency cycles
    cycles = _find_rule_cycles(kb)

    is_consistent = (len(direct) == 0) and (len(derived) == 0) and (len(conflicting_pairs) == 0)
    return ConflictReport(
        is_consistent=is_consistent,
        direct_fact_contradictions=direct,
        derived_contradictions=derived,
        conflicting_rule_pairs=tuple(conflicting_pairs),
        cyclic_rules=cycles,
    )
