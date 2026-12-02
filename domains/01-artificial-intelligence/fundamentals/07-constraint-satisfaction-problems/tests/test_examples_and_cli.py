"""Integration tests for Map Coloring, 9x9 Sudoku, Exam Timetabling, and CLI Lab."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

from code.backtracking import solve_backtracking
from examples.exam_timetabling import build_exam_timetabling_csp
from examples.sudoku_csp import SAMPLE_SUDOKU, build_sudoku_csp
from projects.csp_lab.cli import main


class TestExamplesAndCLI(unittest.TestCase):
    def test_sudoku_9x9_solves_and_validates(self) -> None:
        csp = build_sudoku_csp(SAMPLE_SUDOKU)
        sol = solve_backtracking(csp, variable_ordering="mrv", inference="ac3")
        self.assertTrue(sol.solved)
        self.assertTrue(csp.validate_solution(sol.assignment))

        with self.assertRaises(ValueError):
            build_sudoku_csp("123")  # invalid length

    def test_exam_timetabling_satisfies_all_constraints(self) -> None:
        csp = build_exam_timetabling_csp()
        sol = solve_backtracking(csp, variable_ordering="mrv_degree", value_ordering="lcv", inference="forward_checking")
        self.assertTrue(sol.solved)
        self.assertTrue(csp.validate_solution(sol.assignment))
        self.assertNotEqual(sol.assignment["OS_Lab"][0], "Mon_AM")
        self.assertEqual(sol.assignment["AI_101"][1], "Hall_A")

    def test_cli_all_mode_runs_cleanly(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--mode", "all"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("CONSTRAINT SATISFACTION PROBLEMS LAB", out)
        self.assertIn("Solved=True | Valid=True", out)


if __name__ == "__main__":
    unittest.main()
