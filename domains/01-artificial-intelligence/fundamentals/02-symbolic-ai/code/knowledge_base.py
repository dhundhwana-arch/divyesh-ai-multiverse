"""Symbolic Knowledge Base storing explicit signed facts, rules, and sentences (AI-002).

A Literal is a tuple ``(symbol_name, truth_value)`` where ``True`` represents
the positive atom ``P`` and ``False`` represents its explicit negation ``NOT P``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .symbolic_expression import Expr, Symbol, parse_expression

Literal = tuple[str, bool]


def format_literal(lit: Literal) -> str:
    """Render a signed literal as 'symbol' or 'NOT symbol'."""
    sym, val = lit
    return sym if val else f"NOT {sym}"


def _validate_symbol_name(name: str) -> str:
    Symbol(name)  # Reuses strict identifier validation
    return name


@dataclass(frozen=True)
class Fact:
    """An explicit asserted or derived fact in the knowledge base."""

    symbol: str
    value: bool = True
    source: str = "user"

    def __post_init__(self) -> None:
        _validate_symbol_name(self.symbol)
        if not isinstance(self.value, bool):
            raise TypeError(f"Fact value must be bool, got {type(self.value).__name__}.")
        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("Fact source must be a non-empty string.")

    @property
    def literal(self) -> Literal:
        return (self.symbol, self.value)


@dataclass(frozen=True)
class HornRule:
    """A definite signed Horn rule: (p1 AND p2 AND ...) -> conclusion."""

    rule_id: str
    premises: tuple[Literal, ...]
    conclusion: Literal
    priority: int = 0
    explanation: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.rule_id, str) or not self.rule_id.strip():
            raise ValueError("rule_id must be a non-empty string.")
        if not self.premises:
            raise ValueError(f"Rule {self.rule_id!r} must have at least one premise.")
        for sym, val in self.premises:
            _validate_symbol_name(sym)
            if not isinstance(val, bool):
                raise TypeError(f"Premise value for {sym!r} must be bool.")
        csym, cval = self.conclusion
        _validate_symbol_name(csym)
        if not isinstance(cval, bool):
            raise TypeError(f"Conclusion value for {csym!r} must be bool.")
        if isinstance(self.priority, bool) or not isinstance(self.priority, int):
            raise TypeError("priority must be an integer.")


class KnowledgeBase:
    """Deterministic symbolic knowledge base supporting facts, Horn rules, and sentences."""

    def __init__(self) -> None:
        self._facts: dict[str, set[bool]] = {}
        self._fact_sources: dict[Literal, str] = {}
        self._rules: dict[str, HornRule] = {}
        self._sentences: list[Expr] = []

    def add_fact(self, symbol: str, value: bool = True, source: str = "user") -> Fact:
        """Assert a signed fact. Allows recording contradictory assertions so detectors can audit them."""
        fact = Fact(symbol=symbol, value=value, source=source)
        self._facts.setdefault(fact.symbol, set()).add(fact.value)
        self._fact_sources.setdefault(fact.literal, fact.source)
        return fact

    def retract_fact(self, symbol: str, value: bool | None = None) -> None:
        """Remove a fact (specific truth value or both polarities)."""
        if symbol not in self._facts:
            return
        if value is None:
            for v in list(self._facts[symbol]):
                self._fact_sources.pop((symbol, v), None)
            del self._facts[symbol]
        else:
            self._facts[symbol].discard(value)
            self._fact_sources.pop((symbol, value), None)
            if not self._facts[symbol]:
                del self._facts[symbol]

    def has_literal(self, lit: Literal) -> bool:
        """Return True if the exact signed literal is currently asserted in the KB."""
        sym, val = lit
        return val in self._facts.get(sym, set())

    def get_fact_values(self, symbol: str) -> frozenset[bool]:
        """Return all asserted truth values for symbol (size 2 indicates direct contradiction)."""
        return frozenset(self._facts.get(symbol, set()))

    def get_fact_source(self, lit: Literal) -> str:
        return self._fact_sources.get(lit, "unknown")

    @property
    def literals(self) -> tuple[Literal, ...]:
        """Return all asserted literals in deterministic sorted order."""
        items: list[Literal] = []
        for sym in sorted(self._facts):
            for val in sorted(self._facts[sym], reverse=True):
                items.append((sym, val))
        return tuple(items)

    def add_rule(self, rule: HornRule) -> None:
        """Register a Horn rule with unique rule_id."""
        if not isinstance(rule, HornRule):
            raise TypeError("rule must be a HornRule instance.")
        if rule.rule_id in self._rules:
            raise ValueError(f"Duplicate rule_id {rule.rule_id!r}.")
        self._rules[rule.rule_id] = rule

    @property
    def rules(self) -> tuple[HornRule, ...]:
        """Return rules in deterministic priority-descending, rule_id-ascending order."""
        return tuple(sorted(self._rules.values(), key=lambda r: (-r.priority, r.rule_id)))

    def add_sentence(self, expr: Expr | str) -> Expr:
        """Add a general propositional logic sentence to the KB."""
        parsed = parse_expression(expr) if isinstance(expr, str) else expr
        if not isinstance(parsed, Expr):
            raise TypeError("sentence must be an Expr or str.")
        self._sentences.append(parsed)
        return parsed

    @property
    def sentences(self) -> tuple[Expr, ...]:
        return tuple(self._sentences)

    def clone(self) -> KnowledgeBase:
        """Create an independent deep copy of the knowledge base."""
        copy = KnowledgeBase()
        for sym, vals in self._facts.items():
            for v in vals:
                copy.add_fact(sym, v, source=self.get_fact_source((sym, v)))
        for rule in self._rules.values():
            copy.add_rule(rule)
        for sent in self._sentences:
            copy.add_sentence(sent)
        return copy

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> KnowledgeBase:
        """Load a KnowledgeBase from a structured dictionary / JSON config."""
        if not isinstance(data, Mapping):
            raise TypeError("KnowledgeBase config must be a mapping.")
        kb = cls()
        for item in data.get("facts", []):
            if isinstance(item, str):
                kb.add_fact(item, True, source="config")
            elif isinstance(item, Mapping):
                kb.add_fact(
                    str(item["symbol"]),
                    bool(item.get("value", True)),
                    source=str(item.get("source", "config")),
                )
            else:
                raise ValueError(f"Invalid fact entry: {item!r}")

        for r in data.get("rules", []):
            premises: list[Literal] = []
            for p in r["premises"]:
                if isinstance(p, str):
                    premises.append((p, True))
                elif isinstance(p, Mapping):
                    premises.append((str(p["symbol"]), bool(p.get("value", True))))
                elif isinstance(p, Sequence) and len(p) == 2:
                    premises.append((str(p[0]), bool(p[1])))
                else:
                    raise ValueError(f"Invalid premise entry: {p!r}")

            raw_conc = r["conclusion"]
            if isinstance(raw_conc, str):
                conclusion: Literal = (raw_conc, True)
            elif isinstance(raw_conc, Mapping):
                conclusion = (str(raw_conc["symbol"]), bool(raw_conc.get("value", True)))
            elif isinstance(raw_conc, Sequence) and len(raw_conc) == 2:
                conclusion = (str(raw_conc[0]), bool(raw_conc[1]))
            else:
                raise ValueError(f"Invalid conclusion entry: {raw_conc!r}")

            kb.add_rule(
                HornRule(
                    rule_id=str(r["rule_id"]),
                    premises=tuple(premises),
                    conclusion=conclusion,
                    priority=int(r.get("priority", 0)),
                    explanation=str(r.get("explanation", "")),
                )
            )
        return kb
