"""Tests for rule matching, forward/backward chaining, conflict resolution, and cycles."""

from __future__ import annotations

import unittest

from code.inference_engine import ExpertSystemEngine
from code.rule_model import Condition, ProductionRule
from code.validator import validate_rule_base
from code.working_memory import WorkingMemory


class TestRulesChainingAndConflict(unittest.TestCase):
    def test_condition_operators_and_matching(self) -> None:
        wm = WorkingMemory()
        wm.assert_fact("score", 85)
        wm.assert_fact("role", "student")
        self.assertTrue(Condition("score", ">=", 80).evaluate(wm))
        self.assertTrue(Condition("score", "<", 90).evaluate(wm))
        self.assertTrue(Condition("role", "in", ("student", "TA")).evaluate(wm))
        self.assertFalse(Condition("missing", "==", True).evaluate(wm))

    def test_conflict_resolution_strategies_differ_deterministically(self) -> None:
        wm = WorkingMemory()
        wm.assert_fact("a", True)  # t=1
        wm.assert_fact("b", True)  # t=2

        r_prio = ProductionRule("R_prio", (Condition("a", "==", True),), "out", "from_prio", priority=100)
        r_spec = ProductionRule(
            "R_spec",
            (Condition("a", "==", True), Condition("b", "==", True)),
            "out",
            "from_spec",
            priority=10,
        )
        r_rec = ProductionRule("R_rec", (Condition("b", "==", True),), "out", "from_rec", priority=50)
        engine = ExpertSystemEngine([r_prio, r_spec, r_rec])

        self.assertEqual(engine.forward_chain(wm, strategy="priority", goal_key="out").goal_value, "from_prio")
        self.assertEqual(engine.forward_chain(wm, strategy="specificity", goal_key="out").goal_value, "from_spec")
        self.assertEqual(engine.forward_chain(wm, strategy="recency", goal_key="out").goal_value, "from_rec")

    def test_backward_chaining_cycle_protection_and_validator(self) -> None:
        r1 = ProductionRule("C1", (Condition("x", "==", True),), "y", True)
        r2 = ProductionRule("C2", (Condition("y", "==", True),), "x", True)
        engine = ExpertSystemEngine([r1, r2])

        res = engine.backward_chain(WorkingMemory(), "y")
        self.assertFalse(res.established)
        self.assertTrue(res.cycle_detected)

        audit = validate_rule_base([r1, r2])
        self.assertFalse(audit.is_valid)
        self.assertGreaterEqual(len(audit.dependency_cycles), 1)

    def test_contradictory_and_unreachable_rules_detected(self) -> None:
        r1 = ProductionRule("R1", (Condition("a", "==", True),), "res", "yes")
        r2 = ProductionRule("R2", (Condition("a", "==", True),), "res", "no")
        r3 = ProductionRule("R3", (Condition("never_provided", "==", True),), "other", 1)

        report = validate_rule_base([r1, r2, r3], askable_or_input_facts={"a"})
        self.assertFalse(report.is_valid)
        self.assertEqual(len(report.contradictory_rule_pairs), 1)
        self.assertIn("R3", report.unreachable_rules)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Condition("a", "INVALID_OP", 1)
        with self.assertRaises(ValueError):
            ProductionRule("R1", (), "x", 1)
        with self.assertRaises(ValueError):
            WorkingMemory().assert_fact("a", 1, confidence=1.5)


if __name__ == "__main__":
    unittest.main()
