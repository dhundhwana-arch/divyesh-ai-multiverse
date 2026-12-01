"""Tests for AI-001 forward-chaining rule-based system."""

from __future__ import annotations

import unittest

from code.rule_based_system import Rule, RuleBasedEngine, build_greenhouse_advisor_engine


class TestRuleBasedSystem(unittest.TestCase):
    def test_greenhouse_urgent_cooling_chain(self) -> None:
        engine = build_greenhouse_advisor_engine()
        result = engine.infer(
            {"temperature_c": 35.0, "soil_moisture_pct": 20.0, "humidity_pct": 45.0}
        )
        self.assertTrue(result.final_facts["heat_stress"])
        self.assertTrue(result.final_facts["soil_dry"])
        self.assertEqual(result.final_facts["irrigation"], "extended_cooling_mist")
        self.assertEqual(result.final_facts["status"], "urgent_action")
        self.assertEqual(len(result.fired_rules), 3)

    def test_greenhouse_nominal_conditions(self) -> None:
        engine = build_greenhouse_advisor_engine()
        result = engine.infer(
            {"temperature_c": 24.0, "soil_moisture_pct": 55.0, "humidity_pct": 50.0}
        )
        self.assertEqual(result.final_facts["status"], "nominal")
        self.assertEqual(result.final_facts["irrigation"], "off")

    def test_reproducibility(self) -> None:
        engine = build_greenhouse_advisor_engine()
        facts = {"temperature_c": 33.0, "soil_moisture_pct": 25.0, "humidity_pct": 90.0}
        r1 = engine.infer(facts)
        r2 = engine.infer(facts)
        self.assertEqual(r1, r2)

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            RuleBasedEngine([])
        with self.assertRaises(ValueError):
            Rule(name="", priority=1, condition=lambda f: True, conclusions={"a": 1}, explanation="x")
        engine = build_greenhouse_advisor_engine()
        with self.assertRaises(ValueError):
            engine.infer({})
        with self.assertRaises(ValueError):
            engine.infer({"temperature_c": 20.0}, max_iterations=0)


if __name__ == "__main__":
    unittest.main()
