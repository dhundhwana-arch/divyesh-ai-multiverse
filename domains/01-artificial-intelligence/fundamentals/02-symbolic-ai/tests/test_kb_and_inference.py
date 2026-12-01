"""Tests for KnowledgeBase, forward chaining, backward chaining, cycles, contradictions, and traces."""

from __future__ import annotations

import unittest

from code.backward_chaining import backward_chain
from code.contradiction_detector import detect_conflicts
from code.forward_chaining import forward_chain
from code.knowledge_base import HornRule, KnowledgeBase
from code.symbolic_evaluation import QueryCase, evaluate_engine


class TestKnowledgeBaseAndInference(unittest.TestCase):
    def _build_chain_kb(self) -> KnowledgeBase:
        kb = KnowledgeBase()
        kb.add_fact("A", True)
        kb.add_fact("B", True)
        kb.add_rule(HornRule("R1", (("A", True), ("B", True)), ("C", True), 10, "A and B give C"))
        kb.add_rule(HornRule("R2", (("C", True),), ("D", True), 5, "C gives D"))
        return kb

    def test_kb_operations_and_retraction(self) -> None:
        kb = KnowledgeBase()
        kb.add_fact("X", True)
        self.assertTrue(kb.has_literal(("X", True)))
        kb.retract_fact("X", True)
        self.assertFalse(kb.has_literal(("X", True)))

    def test_forward_and_backward_chaining_agree_deterministically(self) -> None:
        kb = self._build_chain_kb()
        fc1 = forward_chain(kb, goal=("D", True))
        fc2 = forward_chain(kb, goal=("D", True))
        bc = backward_chain(kb, "D", True)

        self.assertTrue(fc1.goal_reached)
        self.assertEqual(fc1.newly_derived, fc2.newly_derived)
        self.assertTrue(bc.proved)
        self.assertFalse(bc.cycle_detected)

        # Verify explanation trace mentions rules and base facts
        explanation = bc.trace.explain(("D", True), bc.base_facts)
        self.assertIn("R2", explanation)
        self.assertIn("R1", explanation)
        self.assertIn("given base fact", explanation)

    def test_cyclic_rules_terminate_cleanly(self) -> None:
        kb = KnowledgeBase()
        kb.add_rule(HornRule("C1", (("X", True),), ("Y", True)))
        kb.add_rule(HornRule("C2", (("Y", True),), ("X", True)))

        fc = forward_chain(kb, goal=("Y", True))
        self.assertFalse(fc.goal_reached)

        bc = backward_chain(kb, "Y", True)
        self.assertFalse(bc.proved)
        self.assertTrue(bc.cycle_detected)

        audit = detect_conflicts(kb)
        self.assertGreaterEqual(len(audit.cyclic_rules), 1)

    def test_direct_and_derived_contradictions_detected(self) -> None:
        kb = KnowledgeBase()
        kb.add_fact("rain", True)
        kb.add_fact("rain", False)
        report = detect_conflicts(kb)
        self.assertFalse(report.is_consistent)
        self.assertIn("rain", report.direct_fact_contradictions)

        kb2 = KnowledgeBase()
        kb2.add_fact("temp_high", True)
        kb2.add_rule(HornRule("R_pos", (("temp_high", True),), ("fan_on", True)))
        kb2.add_rule(HornRule("R_neg", (("temp_high", True),), ("fan_on", False)))
        report2 = detect_conflicts(kb2)
        self.assertFalse(report2.is_consistent)
        self.assertIn("fan_on", report2.derived_contradictions)
        self.assertEqual(len(report2.conflicting_rule_pairs), 1)

    def test_symbolic_evaluation_framework(self) -> None:
        kb = self._build_chain_kb()
        cases = [
            QueryCase(("D", True), True),
            QueryCase(("Z", True), False),
        ]
        fc_rep = evaluate_engine(kb, cases, engine="forward")
        bc_rep = evaluate_engine(kb, cases, engine="backward")
        self.assertEqual(fc_rep.accuracy, 1.0)
        self.assertEqual(bc_rep.accuracy, 1.0)


if __name__ == "__main__":
    unittest.main()
