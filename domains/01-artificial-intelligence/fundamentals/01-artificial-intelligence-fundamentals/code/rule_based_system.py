"""Forward-chaining rule-based AI system (AI-001).

Demonstrates symbolic, explainable IF-THEN reasoning using an explicit working
memory and priority-ordered production rules.

Example domain: Smart Greenhouse Environment Advisor (synthetic educational example).

Time Complexity:
    O(I * R * C) in the worst case, where I is the number of inference cycles
    (bounded by max_iterations or the number of rules R if each fires once),
    R is the number of rules, and C is the cost of evaluating a rule's conditions.
Space Complexity:
    O(F + R) where F is the number of facts in working memory and R is the
    number of stored rules and trace entries.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

FactMap = dict[str, Any]
ConditionFn = Callable[[Mapping[str, Any]], bool]


@dataclass(frozen=True)
class Rule:
    """A single symbolic IF-THEN production rule.

    Attributes:
        name: Unique human-readable rule identifier.
        priority: Higher numbers are evaluated first during conflict resolution.
        condition: Predicate inspecting current working-memory facts.
        conclusions: Facts added to working memory when the rule fires.
        explanation: Human-readable reason explaining why this rule fires.
    """

    name: str
    priority: int
    condition: ConditionFn
    conclusions: Mapping[str, Any]
    explanation: str

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("Rule name must be a non-empty string.")
        if isinstance(self.priority, bool) or not isinstance(self.priority, int):
            raise TypeError("Rule priority must be an integer.")
        if not callable(self.condition):
            raise TypeError("Rule condition must be callable.")
        if not isinstance(self.conclusions, Mapping) or len(self.conclusions) == 0:
            raise ValueError("Rule conclusions must be a non-empty mapping.")
        if not self.explanation or not self.explanation.strip():
            raise ValueError("Rule explanation must be a non-empty string.")


@dataclass(frozen=True)
class FiredRuleTrace:
    """Record of a single rule firing during forward chaining."""

    step: int
    rule_name: str
    priority: int
    added_facts: dict[str, Any]
    explanation: str


@dataclass(frozen=True)
class InferenceResult:
    """Output of running the forward-chaining engine."""

    initial_facts: dict[str, Any]
    final_facts: dict[str, Any]
    fired_rules: tuple[FiredRuleTrace, ...]
    iterations: int


class RuleBasedEngine:
    """Deterministic forward-chaining production rule engine."""

    def __init__(self, rules: Sequence[Rule]) -> None:
        if not rules:
            raise ValueError("RuleBasedEngine requires at least one Rule.")
        names = [rule.name for rule in rules]
        if len(set(names)) != len(names):
            raise ValueError("Rule names must be unique.")
        # Deterministic ordering: highest priority first, then lexicographical name.
        self._rules: tuple[Rule, ...] = tuple(
            sorted(rules, key=lambda r: (-r.priority, r.name))
        )

    @property
    def rules(self) -> tuple[Rule, ...]:
        """Return rules in deterministic conflict-resolution order."""
        return self._rules

    def infer(
        self,
        initial_facts: Mapping[str, Any],
        *,
        max_iterations: int = 50,
    ) -> InferenceResult:
        """Run forward chaining until no new rules can fire or max_iterations is reached."""
        if not isinstance(initial_facts, Mapping) or len(initial_facts) == 0:
            raise ValueError("initial_facts must be a non-empty mapping.")
        if isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or max_iterations <= 0:
            raise ValueError("max_iterations must be a positive integer.")

        working_memory: FactMap = dict(initial_facts)
        fired_names: set[str] = set()
        trace: list[FiredRuleTrace] = []
        iterations = 0

        for iteration in range(1, max_iterations + 1):
            iterations = iteration
            rule_fired_in_pass = False

            for rule in self._rules:
                if rule.name in fired_names:
                    continue
                if rule.condition(working_memory):
                    added = dict(rule.conclusions)
                    working_memory.update(added)
                    fired_names.add(rule.name)
                    trace.append(
                        FiredRuleTrace(
                            step=len(trace) + 1,
                            rule_name=rule.name,
                            priority=rule.priority,
                            added_facts=added,
                            explanation=rule.explanation,
                        )
                    )
                    rule_fired_in_pass = True
                    # Restart scan from highest-priority rule after working memory changes.
                    break

            if not rule_fired_in_pass:
                break

        return InferenceResult(
            initial_facts=dict(initial_facts),
            final_facts=working_memory,
            fired_rules=tuple(trace),
            iterations=iterations,
        )


def build_greenhouse_advisor_engine() -> RuleBasedEngine:
    """Create a small, educational Smart Greenhouse advisor rule base."""
    rules = [
        Rule(
            name="detect_heat_stress",
            priority=100,
            condition=lambda f: float(f.get("temperature_c", 0.0)) >= 32.0,
            conclusions={"heat_stress": True, "ventilation": "open_max"},
            explanation="Temperature >= 32 C triggers heat-stress alert and maximum ventilation.",
        ),
        Rule(
            name="detect_dry_soil",
            priority=90,
            condition=lambda f: float(f.get("soil_moisture_pct", 100.0)) < 30.0,
            conclusions={"soil_dry": True},
            explanation="Soil moisture below 30% indicates dry soil.",
        ),
        Rule(
            name="activate_irrigation_standard",
            priority=80,
            condition=lambda f: bool(f.get("soil_dry")) and not bool(f.get("heat_stress")),
            conclusions={"irrigation": "standard_cycle", "status": "action_required"},
            explanation="Dry soil without heat stress triggers a standard irrigation cycle.",
        ),
        Rule(
            name="activate_cooling_and_irrigation",
            priority=85,
            condition=lambda f: bool(f.get("soil_dry")) and bool(f.get("heat_stress")),
            conclusions={"irrigation": "extended_cooling_mist", "status": "urgent_action"},
            explanation="Combined dry soil and heat stress triggers extended cooling mist.",
        ),
        Rule(
            name="detect_high_humidity_risk",
            priority=70,
            condition=lambda f: float(f.get("humidity_pct", 0.0)) >= 85.0,
            conclusions={"fungal_risk": "elevated", "airflow_fan": "on"},
            explanation="Humidity >= 85% raises fungal risk and turns on airflow fans.",
        ),
        Rule(
            name="nominal_conditions",
            priority=10,
            condition=lambda f: not bool(f.get("heat_stress"))
            and not bool(f.get("soil_dry"))
            and f.get("fungal_risk") is None,
            conclusions={"irrigation": "off", "ventilation": "normal", "status": "nominal"},
            explanation="All sensor readings are within normal operating thresholds.",
        ),
    ]
    return RuleBasedEngine(rules)


if __name__ == "__main__":
    engine = build_greenhouse_advisor_engine()
    sample_sensors = {
        "temperature_c": 34.5,
        "soil_moisture_pct": 22.0,
        "humidity_pct": 48.0,
    }
    result = engine.infer(sample_sensors)
    print("Smart Greenhouse Rule-Based Inference Demo")
    print(f"Initial facts: {result.initial_facts}")
    for entry in result.fired_rules:
        print(
            f"  Step {entry.step}: [{entry.rule_name}] -> {entry.added_facts} "
            f"({entry.explanation})"
        )
    print(f"Final facts:   {result.final_facts}")
