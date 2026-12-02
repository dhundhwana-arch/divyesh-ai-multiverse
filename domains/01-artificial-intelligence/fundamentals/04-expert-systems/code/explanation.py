"""Explanation facility providing WHY and HOW traces for Expert Systems (AI-004)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .rule_model import ProductionRule
from .working_memory import WorkingMemory


@dataclass(frozen=True)
class FiringRecord:
    """Audit record of a single fired production rule."""

    step: int
    engine: str
    rule_id: str
    matched_conditions: tuple[str, ...]
    conclusion_key: str
    conclusion_value: Any
    derived_confidence: float
    explanation: str


class ExplanationFacility:
    """Stores fired rule records and answers HOW and WHY explanation queries."""

    def __init__(self) -> None:
        self._records: list[FiringRecord] = []
        self._by_conclusion: dict[str, FiringRecord] = {}

    def record_firing(
        self,
        *,
        engine: str,
        rule: ProductionRule,
        derived_confidence: float,
    ) -> FiringRecord:
        rec = FiringRecord(
            step=len(self._records) + 1,
            engine=engine,
            rule_id=rule.rule_id,
            matched_conditions=tuple(str(c) for c in rule.conditions),
            conclusion_key=rule.conclusion_key,
            conclusion_value=rule.conclusion_value,
            derived_confidence=round(derived_confidence, 4),
            explanation=rule.explanation,
        )
        self._records.append(rec)
        self._by_conclusion[rule.conclusion_key] = rec
        return rec

    @property
    def records(self) -> tuple[FiringRecord, ...]:
        return tuple(self._records)

    def render_trace(self) -> str:
        if not self._records:
            return "  (no rules fired)"
        lines: list[str] = []
        for r in self._records:
            conds = " AND ".join(r.matched_conditions)
            lines.append(
                f"  Step {r.step} [{r.engine} | {r.rule_id}]: "
                f"IF ({conds}) THEN {r.conclusion_key}={r.conclusion_value!r} "
                f"(confidence={r.derived_confidence:.2f})"
            )
            if r.explanation:
                lines.append(f"    Rationale: {r.explanation}")
        return "\n".join(lines)

    def explain_how(self, fact_key: str, wm: WorkingMemory) -> str:
        """Answer 'HOW was fact_key established?' using actual inference records."""
        lines: list[str] = []
        visited: set[str] = set()

        def _walk(key: str, depth: int) -> None:
            pad = "  " * (depth + 1)
            fact = wm.get_fact(key)
            if key in visited:
                lines.append(f"{pad}- {key} (see above)")
                return
            visited.add(key)

            rec = self._by_conclusion.get(key)
            if rec is None:
                if fact is not None:
                    lines.append(
                        f"{pad}- {key} = {fact.value!r} [provided fact, source={fact.source}, "
                        f"confidence={fact.confidence:.2f}]"
                    )
                else:
                    lines.append(f"{pad}- {key} [unknown / not established]")
                return

            lines.append(
                f"{pad}- {key} = {rec.conclusion_value!r} [derived by rule '{rec.rule_id}', "
                f"confidence={rec.derived_confidence:.2f}]"
            )
            if rec.explanation:
                lines.append(f"{pad}  Rationale: {rec.explanation}")
            for cond_str in rec.matched_conditions:
                dep_key = cond_str.split(" ", 1)[0]
                _walk(dep_key, depth + 1)

        _walk(fact_key, 0)
        return "\n".join(lines)

    @staticmethod
    def explain_why(fact_key: str, active_rule: ProductionRule, goal_stack: tuple[str, ...]) -> str:
        """Answer 'WHY are you asking for fact_key?' during a consultation session."""
        chain = " -> ".join(goal_stack) if goal_stack else active_rule.conclusion_key
        return (
            f"Asking for '{fact_key}' to test rule '{active_rule.rule_id}' "
            f"(concludes '{active_rule.conclusion_key} = {active_rule.conclusion_value!r}') "
            f"while working on goal chain: {chain}."
        )
