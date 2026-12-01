"""Tests for symbolic expression parsing and propositional logic evaluation."""

from __future__ import annotations

import unittest

from code.propositional_logic import (
    are_logically_equivalent,
    entails,
    evaluate,
    is_contradiction,
    is_satisfiable,
    is_tautology,
    truth_table,
)
from code.symbolic_expression import extract_symbols, parse_expression


class TestSymbolicAndPropositionalLogic(unittest.TestCase):
    def test_parse_and_evaluate(self) -> None:
        expr = parse_expression("(P AND Q) -> R")
        self.assertEqual(extract_symbols(expr), frozenset({"P", "Q", "R"}))
        self.assertTrue(evaluate(expr, {"P": True, "Q": True, "R": True}))
        self.assertFalse(evaluate(expr, {"P": True, "Q": True, "R": False}))
        self.assertTrue(evaluate(expr, {"P": False, "Q": True, "R": False}))

    def test_tautology_contradiction_and_equivalence(self) -> None:
        self.assertTrue(is_tautology("P OR NOT P"))
        self.assertTrue(is_contradiction("P AND NOT P"))
        self.assertTrue(is_satisfiable("P AND Q"))
        # De Morgan's Law
        self.assertTrue(are_logically_equivalent("NOT (P AND Q)", "NOT P OR NOT Q"))
        # Contrapositive
        self.assertTrue(are_logically_equivalent("P -> Q", "NOT Q -> NOT P"))

    def test_modus_ponens_and_resolution_entailment(self) -> None:
        self.assertTrue(entails(["P", "P -> Q"], "Q"))
        self.assertTrue(entails(["P OR Q", "NOT P OR R"], "Q OR R"))
        self.assertFalse(entails(["P -> Q", "Q"], "P"))  # affirming the consequent is invalid

    def test_truth_table_deterministic_row_count(self) -> None:
        rows = truth_table("A AND B")
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(1 for _, val in rows if val), 1)

    def test_invalid_expressions_and_assignments(self) -> None:
        for bad in ("", "   ", "(P AND Q", "P AND", "P @@ Q", "AND P"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    parse_expression(bad)
        with self.assertRaises(ValueError):
            evaluate("P AND Q", {"P": True})
        with self.assertRaises(TypeError):
            evaluate("P", {"P": 1})  # type: ignore[dict-item]


if __name__ == "__main__":
    unittest.main()
