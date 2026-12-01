"""Tests for AI-001 intelligent agent and simulated grid environment."""

from __future__ import annotations

import unittest

from code.intelligent_agent import (
    GridEnvironment,
    ModelBasedCleaningAgent,
    SimpleReflexCleaningAgent,
    simulate_agent,
)


class TestIntelligentAgent(unittest.TestCase):
    def test_model_based_agent_cleans_all_dirt(self) -> None:
        env = GridEnvironment(rows=3, cols=3, start=(0, 0), dirty_cells=[(0, 2), (2, 1)])
        res = simulate_agent(env, ModelBasedCleaningAgent(), max_steps=20)
        self.assertTrue(res.cleaned_all_dirt)
        self.assertEqual(res.remaining_dirt, 0)
        self.assertGreater(res.total_reward, 0.0)

    def test_reflex_agent_cleans_unobstructed_grid(self) -> None:
        env = GridEnvironment(rows=2, cols=3, start=(0, 0), dirty_cells=[(0, 2), (1, 0)])
        res = simulate_agent(env, SimpleReflexCleaningAgent(), max_steps=20)
        self.assertTrue(res.cleaned_all_dirt)

    def test_already_clean_environment_edge_case(self) -> None:
        env = GridEnvironment(rows=2, cols=2, start=(0, 0), dirty_cells=[])
        res = simulate_agent(env, ModelBasedCleaningAgent(), max_steps=10)
        self.assertTrue(res.cleaned_all_dirt)
        self.assertEqual(res.steps_taken, 1)
        self.assertEqual(res.total_reward, 0.0)

    def test_wall_bump_penalty(self) -> None:
        env = GridEnvironment(rows=2, cols=2, start=(0, 0), dirty_cells=[(1, 1)])
        reward = env.step("UP")
        self.assertEqual(reward, -2.0)
        self.assertEqual(env.agent_position, (0, 0))

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            GridEnvironment(rows=0, cols=3, start=(0, 0), dirty_cells=[])
        with self.assertRaises(ValueError):
            GridEnvironment(rows=3, cols=3, start=(3, 0), dirty_cells=[])
        with self.assertRaises(ValueError):
            GridEnvironment(rows=3, cols=3, start=(0, 0), dirty_cells=[(1, 1)], obstacles=[(1, 1)])
        env = GridEnvironment(rows=2, cols=2, start=(0, 0), dirty_cells=[])
        with self.assertRaises(ValueError):
            env.step("TELEPORT")


if __name__ == "__main__":
    unittest.main()
