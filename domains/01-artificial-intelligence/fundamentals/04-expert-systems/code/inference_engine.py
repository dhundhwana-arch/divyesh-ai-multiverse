"""Expert System Inference Engine: Forward Chaining, Backward Chaining & Consultations (AI-004)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .conflict_resolution import SUPPORTED_STRATEGIES, select_rule
from .explanation import ExplanationFacility
from .rule_model import ProductionRule
from .working_memory import Fact, WorkingMemory

# Callback signature: (fact_key, prompt_text, why_explanation) -> (value, confidence) | None
QuestionCallback = Callable[[str, str, str], tuple[Any, float] | None]


@dataclass(frozen=True)
class ForwardResult:
    """Outcome of forward-chaining inference."""

    strategy: str
    fired_rules: tuple[str, ...]
    iterations: int
    working_memory: WorkingMemory
    explanations: ExplanationFacility
    goal_key: str | None
    goal_value: Any


@dataclass(frozen=True)
class BackwardResult:
    """Outcome of backward-chaining consultation."""

    goal_key: str
    established: bool
    value: Any
    confidence: float
    cycle_detected: bool
    questions_asked: tuple[str, ...]
    working_memory: WorkingMemory
    explanations: ExplanationFacility


def _combine_confidence(rule: ProductionRule, wm: WorkingMemory) -> float:
    """Educational heuristic confidence propagation: min(premise confidences) * rule_confidence.

    Explicitly NOT a calibrated probability model.
    """
    premise_confs = [
        wm.get_fact(c.fact_key).confidence  # type: ignore[union-attr]
        for c in rule.conditions
        if wm.has_fact(c.fact_key)
    ]
    min_prem = min(premise_confs) if premise_confs else 1.0
    return round(min_prem * rule.rule_confidence, 4)


class ExpertSystemEngine:
    """Deterministic production-rule inference engine supporting forward & backward chaining."""

    def __init__(
        self,
        rules: Sequence[ProductionRule],
        questions: Mapping[str, str] | None = None,
    ) -> None:
        if not rules:
            raise ValueError("ExpertSystemEngine requires at least one ProductionRule.")
        ids = [r.rule_id for r in rules]
        if len(set(ids)) != len(ids):
            raise ValueError("Rule IDs must be unique.")
        self._rules: tuple[ProductionRule, ...] = tuple(rules)
        self._questions: dict[str, str] = dict(questions or {})

    @property
    def rules(self) -> tuple[ProductionRule, ...]:
        return self._rules

    @property
    def questions(self) -> dict[str, str]:
        return dict(self._questions)

    def forward_chain(
        self,
        initial_wm: WorkingMemory,
        *,
        strategy: str = "priority",
        goal_key: str | None = None,
        max_iterations: int = 100,
    ) -> ForwardResult:
        """Run forward chaining with deterministic conflict resolution and cycle safeguards."""
        if strategy not in SUPPORTED_STRATEGIES:
            raise ValueError(f"Unsupported strategy {strategy!r}.")
        if isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or max_iterations <= 0:
            raise ValueError("max_iterations must be a positive integer.")

        wm = initial_wm.clone()
        explanations = ExplanationFacility()
        fired_ids: set[str] = set()
        fired_order: list[str] = []
        iterations = 0

        for it in range(1, max_iterations + 1):
            if goal_key is not None and wm.has_fact(goal_key):
                break
            iterations = it
            agenda = [r for r in self._rules if r.rule_id not in fired_ids and r.matches(wm)]
            if not agenda:
                break

            chosen = select_rule(agenda, wm, strategy=strategy)
            fired_ids.add(chosen.rule_id)
            fired_order.append(chosen.rule_id)

            conf = _combine_confidence(chosen, wm)
            wm.assert_fact(
                chosen.conclusion_key,
                chosen.conclusion_value,
                confidence=conf,
                source=f"rule:{chosen.rule_id}",
            )
            explanations.record_firing(
                engine=f"ForwardChain({strategy})",
                rule=chosen,
                derived_confidence=conf,
            )

        goal_fact = wm.get_fact(goal_key) if goal_key else None
        return ForwardResult(
            strategy=strategy,
            fired_rules=tuple(fired_order),
            iterations=iterations,
            working_memory=wm,
            explanations=explanations,
            goal_key=goal_key,
            goal_value=goal_fact.value if goal_fact is not None else None,
        )

    def backward_chain(
        self,
        initial_wm: WorkingMemory,
        goal_key: str,
        *,
        strategy: str = "priority",
        ask_callback: QuestionCallback | None = None,
        max_depth: int = 40,
    ) -> BackwardResult:
        """Run goal-driven backward chaining with cycle detection and optional user consultation."""
        if not isinstance(goal_key, str) or not goal_key.strip():
            raise ValueError("goal_key must be a non-empty string.")
        if strategy not in SUPPORTED_STRATEGIES:
            raise ValueError(f"Unsupported strategy {strategy!r}.")
        if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth <= 0:
            raise ValueError("max_depth must be a positive integer.")

        wm = initial_wm.clone()
        explanations = ExplanationFacility()
        questions_asked: list[str] = []
        asked_set: set[str] = set()
        state = {"cycle_detected": False}

        rules_by_goal: dict[str, list[ProductionRule]] = {}
        for r in self._rules:
            rules_by_goal.setdefault(r.conclusion_key, []).append(r)

        def _order_candidates(cands: list[ProductionRule]) -> list[ProductionRule]:
            ordered: list[ProductionRule] = []
            remaining = list(cands)
            while remaining:
                best = select_rule(remaining, wm, strategy=strategy)
                ordered.append(best)
                remaining.remove(best)
            return ordered

        def _solve(target: str, goal_stack: tuple[str, ...], depth: int) -> Fact | None:
            if wm.has_fact(target):
                return wm.get_fact(target)
            if target in goal_stack:
                state["cycle_detected"] = True
                return None
            if depth > max_depth:
                return None

            next_stack = goal_stack + (target,)
            candidates = _order_candidates(rules_by_goal.get(target, []))

            for rule in candidates:
                all_met = True
                for cond in rule.conditions:
                    if not wm.has_fact(cond.fact_key):
                        # First try deriving via rules
                        if cond.fact_key in rules_by_goal:
                            _solve(cond.fact_key, next_stack, depth + 1)
                        # If still unknown and ask_callback is provided, ask user
                        if not wm.has_fact(cond.fact_key) and ask_callback is not None and cond.fact_key not in asked_set:
                            asked_set.add(cond.fact_key)
                            prompt = self._questions.get(
                                cond.fact_key,
                                f"Please provide value for '{cond.fact_key}':",
                            )
                            why_text = ExplanationFacility.explain_why(cond.fact_key, rule, next_stack)
                            answer = ask_callback(cond.fact_key, prompt, why_text)
                            questions_asked.append(cond.fact_key)
                            if answer is not None:
                                val, conf = answer
                                wm.assert_fact(cond.fact_key, val, confidence=conf, source="consultation")

                    if not cond.evaluate(wm):
                        all_met = False
                        break

                if all_met:
                    conf = _combine_confidence(rule, wm)
                    derived = wm.assert_fact(
                        rule.conclusion_key,
                        rule.conclusion_value,
                        confidence=conf,
                        source=f"rule:{rule.rule_id}",
                    )
                    explanations.record_firing(
                        engine=f"BackwardChain({strategy})",
                        rule=rule,
                        derived_confidence=conf,
                    )
                    return derived
            return None

        result_fact = _solve(goal_key, (), 0)
        return BackwardResult(
            goal_key=goal_key,
            established=result_fact is not None,
            value=result_fact.value if result_fact is not None else None,
            confidence=result_fact.confidence if result_fact is not None else 0.0,
            cycle_detected=state["cycle_detected"],
            questions_asked=tuple(questions_asked),
            working_memory=wm,
            explanations=explanations,
        )
