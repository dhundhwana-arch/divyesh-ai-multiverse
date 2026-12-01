"""Tests for AI-001 Bayesian belief update and Expected Utility decision-making."""

from __future__ import annotations

import unittest

from code.decision_under_uncertainty import DecisionOption, bayes_update, choose_best_action


class TestDecisionUnderUncertainty(unittest.TestCase):
    def test_bayes_update_exact_posterior(self) -> None:
        priors = {"rain": 0.3, "clear": 0.7}
        likelihoods = {"rain": 0.85, "clear": 0.15}
        post = bayes_update(priors, likelihoods)
        # P(rain|e) = (0.3 * 0.85) / (0.255 + 0.105) = 0.255 / 0.36 = 0.708333...
        self.assertAlmostEqual(post["rain"], 0.255 / 0.36, places=6)
        self.assertAlmostEqual(post["clear"], 0.105 / 0.36, places=6)
        self.assertAlmostEqual(sum(post.values()), 1.0, places=6)

    def test_choose_best_action_maximizes_expected_utility(self) -> None:
        probs = {"rain": 0.7, "clear": 0.3}
        options = [
            DecisionOption("cover", {"rain": 80.0, "clear": 60.0}),       # EU = 74.0
            DecisionOption("uncovered", {"rain": -40.0, "clear": 100.0}), # EU = 2.0
        ]
        res = choose_best_action(probs, options)
        self.assertEqual(res.best_action, "cover")
        self.assertAlmostEqual(res.best_expected_utility, 74.0, places=6)

    def test_invalid_probabilities_rejected(self) -> None:
        with self.assertRaises(ValueError):
            bayes_update({"a": 0.6, "b": 0.6}, {"a": 0.5, "b": 0.5})
        with self.assertRaises(ValueError):
            bayes_update({"a": 0.5, "b": 0.5}, {"a": 0.0, "b": 0.0})
        with self.assertRaises(ValueError):
            choose_best_action({"a": 1.0}, [])


if __name__ == "__main__":
    unittest.main()
