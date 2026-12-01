"""Tests for AI-001 Constraint Satisfaction Problem (CSP) solver."""

from __future__ import annotations

import unittest

from code.constraint_satisfaction import (
    BinaryConstraint,
    CSPProblem,
    build_exam_scheduling_csp,
    solve_csp,
)


class TestConstraintSatisfaction(unittest.TestCase):
    def test_exam_scheduling_csp_solves_all_constraints(self) -> None:
        problem = build_exam_scheduling_csp()
        res = solve_csp(problem)
        self.assertTrue(res.solved)
        self.assertEqual(set(res.assignment.keys()), set(problem.variables))
        for constraint in problem.constraints:
            val_a = res.assignment[constraint.var_a]
            val_b = res.assignment[constraint.var_b]
            self.assertTrue(constraint.predicate(val_a, val_b))

    def test_unsatisfiable_csp_returns_unsolved(self) -> None:
        # Triangle (K3) cannot be colored with only 2 colors.
        variables = ("X", "Y", "Z")
        domains = {v: ("Red", "Blue") for v in variables}
        neq = lambda a, b: a != b
        constraints = (
            BinaryConstraint("X", "Y", neq),
            BinaryConstraint("Y", "Z", neq),
            BinaryConstraint("X", "Z", neq),
        )
        res = solve_csp(CSPProblem(variables, domains, constraints))
        self.assertFalse(res.solved)
        self.assertEqual(res.assignment, {})

    def test_invalid_csp_definition(self) -> None:
        with self.assertRaises(ValueError):
            BinaryConstraint("X", "X", lambda a, b: a != b)
        with self.assertRaises(ValueError):
            CSPProblem(variables=("X",), domains={"X": ()}, constraints=())


if __name__ == "__main__":
    unittest.main()
