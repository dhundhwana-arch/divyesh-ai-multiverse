"""Tests for AI-001 evaluation framework."""

from __future__ import annotations

import unittest

from code.evaluation_framework import (
    SearchBenchmarkRecord,
    evaluate_classification,
    summarize_search_benchmarks,
)


class TestEvaluationFramework(unittest.TestCase):
    def test_classification_metrics_exact(self) -> None:
        y_true = [1, 0, 1, 1, 0, 0, 1, 0]
        y_pred = [1, 0, 1, 0, 0, 1, 1, 0]
        m = evaluate_classification(y_true, y_pred)
        self.assertEqual((m.true_positives, m.true_negatives, m.false_positives, m.false_negatives), (3, 3, 1, 1))
        self.assertAlmostEqual(m.accuracy, 0.75)
        self.assertAlmostEqual(m.precision, 0.75)
        self.assertAlmostEqual(m.recall, 0.75)
        self.assertAlmostEqual(m.f1_score, 0.75)

    def test_zero_positive_predictions_safe(self) -> None:
        m = evaluate_classification([1, 0, 1], [0, 0, 0])
        self.assertEqual(m.precision, 0.0)
        self.assertEqual(m.recall, 0.0)
        self.assertEqual(m.f1_score, 0.0)

    def test_search_benchmark_summary(self) -> None:
        records = [
            SearchBenchmarkRecord("UCS", True, 3, 8.0, 6, 3, 0.2),
            SearchBenchmarkRecord("A*", True, 3, 8.0, 4, 2, 0.15),
        ]
        summary = summarize_search_benchmarks(records)
        self.assertEqual(summary["optimal_cost"], 8.0)
        self.assertEqual(summary["fewest_expansions_algorithm"], "A*")

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_classification([], [])
        with self.assertRaises(ValueError):
            evaluate_classification([1, 0], [1])
        with self.assertRaises(ValueError):
            evaluate_classification([2], [1])
        with self.assertRaises(ValueError):
            summarize_search_benchmarks([])


if __name__ == "__main__":
    unittest.main()
