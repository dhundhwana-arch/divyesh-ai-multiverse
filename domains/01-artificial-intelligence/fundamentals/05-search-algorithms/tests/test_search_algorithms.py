"""Tests for DLS, IDDFS, Bidirectional BFS, Greedy Best-First, IDA*, Beam Search, and validation."""

from __future__ import annotations

import unittest

from code.beam_search import beam_search
from code.bidirectional_search import bidirectional_bfs
from code.environments import SlidingPuzzleProblem, WeightedGridProblem
from code.heuristics import audit_heuristic, check_dominance
from code.informed_advanced import greedy_best_first_search, ida_star_search
from code.problem import validate_solution_path
from code.uninformed_advanced import dls_search, iddfs_search


class TestAI005SearchAlgorithms(unittest.TestCase):
    def setUp(self) -> None:
        self.weighted_grid = WeightedGridProblem(
            rows=5,
            cols=5,
            start=(0, 0),
            goal=(4, 4),
            obstacles={(1, 1), (2, 1), (3, 1)},
            terrain_costs={(0, 1): 9.0, (0, 2): 9.0, (0, 3): 9.0, (1, 2): 9.0, (2, 2): 9.0},
        )
        self.unit_grid = WeightedGridProblem(rows=4, cols=4, start=(0, 0), goal=(3, 3), obstacles={(1, 1), (2, 2)})
        self.unsolvable_grid = WeightedGridProblem(
            rows=3,
            cols=3,
            start=(0, 0),
            goal=(2, 2),
            obstacles={(0, 1), (1, 0), (1, 1)},
        )

    def test_dls_cutoff_and_iddfs_solves(self) -> None:
        cutoff = dls_search(self.unit_grid, depth_limit=3)
        self.assertEqual(cutoff.status, "cutoff")
        self.assertFalse(cutoff.found)

        iddfs = iddfs_search(self.unit_grid, max_depth=10)
        self.assertTrue(iddfs.found)
        self.assertEqual(iddfs.path_length, 6)
        ok, msg = validate_solution_path(self.unit_grid, iddfs)
        self.assertTrue(ok, msg)

    def test_bidirectional_bfs_unit_cost_and_weighted_rejection(self) -> None:
        bi = bidirectional_bfs(self.unit_grid)
        self.assertTrue(bi.found)
        self.assertEqual(bi.total_cost, 6.0)
        ok, msg = validate_solution_path(self.unit_grid, bi)
        self.assertTrue(ok, msg)

        # Rejects non-unit weights unless allow_weighted=True
        with self.assertRaises(ValueError):
            bidirectional_bfs(self.weighted_grid)

        bi_hop = bidirectional_bfs(self.weighted_grid, allow_weighted=True)
        self.assertTrue(bi_hop.found)
        self.assertTrue(validate_solution_path(self.weighted_grid, bi_hop)[0])

    def test_ida_star_optimal_vs_greedy_suboptimal_on_weighted_trap(self) -> None:
        ida = ida_star_search(self.weighted_grid, self.weighted_grid.manhattan_heuristic)
        gbfs = greedy_best_first_search(self.weighted_grid, self.weighted_grid.manhattan_heuristic)

        self.assertTrue(ida.found)
        self.assertTrue(gbfs.found)
        self.assertTrue(validate_solution_path(self.weighted_grid, ida)[0])
        self.assertTrue(validate_solution_path(self.weighted_grid, gbfs)[0])
        self.assertEqual(ida.total_cost, 8.0)
        self.assertGreaterEqual(gbfs.total_cost, ida.total_cost)

    def test_beam_search_memory_bound_and_width_validation(self) -> None:
        b = beam_search(self.unit_grid, self.unit_grid.manhattan_heuristic, beam_width=2)
        self.assertTrue(b.found)
        self.assertLessEqual(b.max_frontier_size, 2)
        self.assertTrue(validate_solution_path(self.unit_grid, b)[0])

        with self.assertRaises(ValueError):
            beam_search(self.unit_grid, self.unit_grid.manhattan_heuristic, beam_width=0)

    def test_unsolvable_problem_terminates_cleanly(self) -> None:
        for res in (
            iddfs_search(self.unsolvable_grid, max_depth=8),
            bidirectional_bfs(self.unsolvable_grid),
            greedy_best_first_search(self.unsolvable_grid, self.unsolvable_grid.manhattan_heuristic),
            ida_star_search(self.unsolvable_grid, self.unsolvable_grid.manhattan_heuristic),
            beam_search(self.unsolvable_grid, self.unsolvable_grid.manhattan_heuristic, beam_width=2),
        ):
            self.assertEqual(res.status, "failure")
            self.assertFalse(res.found)

    def test_sliding_puzzle_and_heuristic_audits(self) -> None:
        puzzle = SlidingPuzzleProblem((1, 2, 3, 4, 5, 6, 0, 7, 8))
        self.assertTrue(SlidingPuzzleProblem.is_solvable(puzzle.initial_state))
        self.assertFalse(SlidingPuzzleProblem.is_solvable((1, 2, 3, 4, 5, 6, 8, 7, 0)))

        ida = ida_star_search(puzzle, puzzle.manhattan_heuristic)
        self.assertTrue(ida.found)
        self.assertEqual(ida.path_length, 2)
        self.assertTrue(validate_solution_path(puzzle, ida)[0])

        audit = audit_heuristic(self.weighted_grid, self.weighted_grid.manhattan_heuristic)
        self.assertTrue(audit.admissible)
        self.assertTrue(audit.consistent)

        # Inadmissible 5x heuristic must fail admissibility audit
        bad_audit = audit_heuristic(self.weighted_grid, lambda s: 5.0 * self.weighted_grid.manhattan_heuristic(s))
        self.assertFalse(bad_audit.admissible)

        dom_puzzle = SlidingPuzzleProblem((1, 2, 3, 5, 6, 0, 4, 7, 8))
        sample_states = [dom_puzzle.initial_state, *[t.next_state for t in dom_puzzle.successors(dom_puzzle.initial_state)]]
        self.assertTrue(check_dominance(sample_states, dom_puzzle.misplaced_tiles_heuristic, dom_puzzle.manhattan_heuristic))


if __name__ == "__main__":
    unittest.main()
