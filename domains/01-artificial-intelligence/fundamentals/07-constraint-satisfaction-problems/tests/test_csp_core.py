"""Tests for CSP model, validation, MRV/Degree/LCV, Forward Checking, AC-3, and Min-Conflicts."""

from __future__ import annotations

import unittest

from code.backtracking import solve_backtracking
from code.csp_model import CSP, binary_constraint, unary_constraint
from code.heuristics import order_domain_values, select_unassigned_variable
from code.min_conflicts import solve_min_conflicts
from code.propagation import ac3, forward_check
from examples.map_coloring import build_australia_map_csp


class TestCSPCore(unittest.TestCase):
    def test_valid_solution_and_unsatisfiable_detection(self) -> None:
        csp3 = build_australia_map_csp(("Red", "Green", "Blue"))
        sol3 = solve_backtracking(csp3, variable_ordering="mrv_degree", value_ordering="lcv", inference="ac3")
        self.assertTrue(sol3.solved)
        self.assertTrue(csp3.validate_solution(sol3.assignment))

        csp2 = build_australia_map_csp(("Red", "Green"))
        sol2 = solve_backtracking(csp2, variable_ordering="mrv", inference="ac3")
        self.assertFalse(sol2.solved)
        self.assertEqual(sol2.assignment, {})

    def test_empty_domain_and_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            CSP([], {}, [])
        with self.assertRaises(ValueError):
            CSP(["A"], {"A": ()}, [])
        with self.assertRaises(ValueError):
            CSP(["A"], {"A": (1, 2)}, [binary_constraint("A", "MISSING", lambda x, y: x != y)])

    def test_mrv_degree_and_lcv_heuristics(self) -> None:
        csp = CSP(
            ["A", "B", "C"],
            {"A": (1, 2, 3), "B": (1, 2), "C": (1, 2, 3)},
            [
                binary_constraint("A", "B", lambda x, y: x != y),
                binary_constraint("A", "C", lambda x, y: x != y),
            ],
        )
        domains = {v: list(csp.domains[v]) for v in csp.variables}
        self.assertEqual(select_unassigned_variable(csp, {}, domains, "mrv"), "B")
        self.assertEqual(select_unassigned_variable(csp, {}, domains, "degree"), "A")

        # Value 3 in A rules out 0 values from B=(1,2) and only 1 value from C=(1,2,3), so 3 is least constraining
        ordered = order_domain_values(csp, "A", {}, domains, "lcv")
        self.assertEqual(ordered[0], 3)

    def test_forward_checking_and_ac3_domain_reduction_and_contradiction(self) -> None:
        csp = CSP(
            ["X", "Y", "Z"],
            {"X": (1,), "Y": (1, 2), "Z": (1, 2)},
            [
                binary_constraint("X", "Y", lambda a, b: a != b),
                binary_constraint("Y", "Z", lambda a, b: a != b),
            ],
        )
        domains = {v: list(csp.domains[v]) for v in csp.variables}

        ok_fc, fc_doms, pruned_fc = forward_check(csp, "X", 1, {"X": 1}, domains)
        self.assertTrue(ok_fc)
        self.assertEqual(fc_doms["Y"], [2])
        self.assertEqual(pruned_fc, 1)

        ok_ac, ac_doms, pruned_ac = ac3(csp, domains)
        self.assertTrue(ok_ac)
        self.assertEqual(ac_doms["Y"], [2])
        self.assertEqual(ac_doms["Z"], [1])
        self.assertGreaterEqual(pruned_ac, 2)

        # Unsatisfiable K3 over 2 values detected directly by AC-3 when one node is fixed
        bad_csp = CSP(
            ["A", "B", "C"],
            {"A": (1,), "B": (1, 2), "C": (1, 2)},
            [
                binary_constraint("A", "B", lambda a, b: a != b),
                binary_constraint("A", "C", lambda a, b: a != b),
                binary_constraint("B", "C", lambda a, b: a != b),
            ],
        )
        ok_bad, _, _ = ac3(bad_csp, {v: list(bad_csp.domains[v]) for v in bad_csp.variables})
        self.assertFalse(ok_bad)

    def test_unary_constraint_and_min_conflicts_bounded(self) -> None:
        csp = build_australia_map_csp(("Red", "Green", "Blue"))
        sol = solve_min_conflicts(csp, max_steps=500, seed=42)
        self.assertTrue(sol.solved)
        self.assertTrue(csp.validate_solution(sol.assignment))

        # Bounded failure on unsatisfiable 2-color map
        csp2 = build_australia_map_csp(("Red", "Green"))
        sol2 = solve_min_conflicts(csp2, max_steps=30, seed=42)
        self.assertFalse(sol2.solved)
        self.assertEqual(sol2.stats.nodes_visited, 30)

        # Unary constraint respected
        u_csp = CSP(["X"], {"X": (1, 2, 3)}, [unary_constraint("X", lambda v: v == 3)])
        u_sol = solve_backtracking(u_csp)
        self.assertTrue(u_sol.solved)
        self.assertEqual(u_sol.assignment["X"], 3)


if __name__ == "__main__":
    unittest.main()
