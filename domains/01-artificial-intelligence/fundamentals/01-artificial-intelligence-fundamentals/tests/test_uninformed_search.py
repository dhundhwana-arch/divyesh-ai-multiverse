"""Tests for AI-001 uninformed search algorithms (BFS, DFS, UCS)."""

from __future__ import annotations

import math
import unittest

from code.uninformed_search import bfs_search, dfs_search, ucs_search


class TestUninformedSearch(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = {
            "S": [("A", 1.0), ("B", 5.0)],
            "A": [("C", 4.0), ("G", 10.0)],
            "B": [("G", 1.0)],
            "C": [("G", 1.0)],
            "G": [],
        }

    def test_bfs_finds_fewest_edges(self) -> None:
        res = bfs_search(self.graph, "S", "G")
        self.assertTrue(res.found)
        self.assertEqual(len(res.path), 3)  # S -> A -> G (2 edges)

    def test_ucs_finds_minimum_cost_path(self) -> None:
        res = ucs_search(self.graph, "S", "G")
        self.assertTrue(res.found)
        self.assertEqual(res.total_cost, 6.0)
        self.assertIn(res.path, (("S", "A", "C", "G"), ("S", "B", "G")))

    def test_dfs_finds_valid_path(self) -> None:
        res = dfs_search(self.graph, "S", "G")
        self.assertTrue(res.found)
        self.assertEqual(res.path[0], "S")
        self.assertEqual(res.path[-1], "G")

    def test_unreachable_goal_edge_case(self) -> None:
        disconnected = {"S": [("A", 1.0)], "A": [], "G": []}
        for fn in (bfs_search, dfs_search, ucs_search):
            res = fn(disconnected, "S", "G")
            self.assertFalse(res.found)
            self.assertEqual(res.path, ())
            self.assertEqual(res.total_cost, math.inf)

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            bfs_search({}, "S", "G")
        with self.assertRaises(ValueError):
            ucs_search({"S": [("G", -1.0)], "G": []}, "S", "G")
        with self.assertRaises(ValueError):
            dfs_search(self.graph, "UNKNOWN", "G")


if __name__ == "__main__":
    unittest.main()
