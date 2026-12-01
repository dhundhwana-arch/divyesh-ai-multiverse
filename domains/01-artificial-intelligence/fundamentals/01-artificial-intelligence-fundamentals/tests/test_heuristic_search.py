"""Tests for AI-001 heuristic search (A*)."""

from __future__ import annotations

import math
import unittest

from code.heuristic_search import a_star_search, euclidean_distance, manhattan_distance
from code.uninformed_search import ucs_search


class TestHeuristicSearch(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = {
            "A": [("B", 2.0), ("C", 4.0)],
            "B": [("D", 5.0), ("E", 3.0)],
            "C": [("E", 1.0)],
            "D": [("Goal", 2.0)],
            "E": [("Goal", 3.0)],
            "Goal": [],
        }
        self.h = {"A": 6.0, "B": 5.0, "C": 4.0, "D": 2.0, "E": 3.0, "Goal": 0.0}

    def test_a_star_matches_ucs_optimal_cost(self) -> None:
        res_astar = a_star_search(self.graph, "A", "Goal", self.h)
        res_ucs = ucs_search(self.graph, "A", "Goal")
        self.assertTrue(res_astar.found)
        self.assertEqual(res_astar.total_cost, res_ucs.total_cost)
        self.assertEqual(res_astar.total_cost, 8.0)

    def test_callable_heuristic_and_distances(self) -> None:
        self.assertEqual(manhattan_distance((0, 0), (3, 4)), 7.0)
        self.assertAlmostEqual(euclidean_distance((0.0, 0.0), (3.0, 4.0)), 5.0)
        res = a_star_search(self.graph, "A", "Goal", lambda node, goal: self.h[node])
        self.assertEqual(res.total_cost, 8.0)

    def test_unreachable_goal(self) -> None:
        g = {"A": [], "Goal": []}
        res = a_star_search(g, "A", "Goal", {"A": 1.0, "Goal": 0.0})
        self.assertFalse(res.found)
        self.assertEqual(res.total_cost, math.inf)

    def test_invalid_heuristic_rejected(self) -> None:
        with self.assertRaises(ValueError):
            a_star_search(self.graph, "A", "Goal", {"A": -1.0, "Goal": 0.0})
        with self.assertRaises(ValueError):
            a_star_search(self.graph, "A", "Goal", {"A": 1.0})  # missing keys


if __name__ == "__main__":
    unittest.main()
