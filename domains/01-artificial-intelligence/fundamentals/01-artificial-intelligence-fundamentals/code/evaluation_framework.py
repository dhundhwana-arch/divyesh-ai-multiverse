"""Lightweight evaluation framework for AI-001 algorithms and classifiers.

Provides:
1. Binary classification evaluation: confusion matrix, accuracy, precision, recall, F1.
2. Search algorithm comparative benchmarking summary.

Time Complexity:
    - evaluate_classification: O(N) where N is the number of predictions.
    - summarize_search_benchmarks: O(K) where K is the number of benchmark records.
Space Complexity:
    O(1) auxiliary space for classification counts; O(K) for benchmark summaries.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class ClassificationMetrics:
    """Standard binary classification metrics."""

    total: int
    true_positives: int
    true_negatives: int
    false_positives: int
    false_negatives: int
    accuracy: float
    precision: float
    recall: float
    f1_score: float


@dataclass(frozen=True)
class SearchBenchmarkRecord:
    """Single recorded execution of a search algorithm."""

    algorithm: str
    found: bool
    path_length: int
    total_cost: float
    nodes_expanded: int
    peak_frontier_size: int
    runtime_ms: float


def evaluate_classification(
    y_true: Sequence[int | bool],
    y_pred: Sequence[int | bool],
) -> ClassificationMetrics:
    """Evaluate binary predictions (0/1 or False/True) against ground truth."""
    if len(y_true) == 0 or len(y_pred) == 0:
        raise ValueError("y_true and y_pred must be non-empty sequences.")
    if len(y_true) != len(y_pred):
        raise ValueError(
            f"y_true ({len(y_true)}) and y_pred ({len(y_pred)}) must have the same length."
        )

    tp = tn = fp = fn = 0
    for truth, pred in zip(y_true, y_pred):
        if truth not in (0, 1, False, True) or pred not in (0, 1, False, True):
            raise ValueError("Binary classification labels must be 0/1 or False/True.")
        t_bool = bool(truth)
        p_bool = bool(pred)
        if t_bool and p_bool:
            tp += 1
        elif not t_bool and not p_bool:
            tn += 1
        elif not t_bool and p_bool:
            fp += 1
        else:
            fn += 1

    total = len(y_true)
    accuracy = (tp + tn) / total
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

    return ClassificationMetrics(
        total=total,
        true_positives=tp,
        true_negatives=tn,
        false_positives=fp,
        false_negatives=fn,
        accuracy=accuracy,
        precision=precision,
        recall=recall,
        f1_score=f1,
    )


def summarize_search_benchmarks(
    records: Sequence[SearchBenchmarkRecord],
) -> dict[str, object]:
    """Identify lowest-cost and fewest-expansion algorithms across search runs."""
    if not records:
        raise ValueError("records must not be empty.")

    solved = [r for r in records if r.found]
    if not solved:
        return {
            "total_runs": len(records),
            "solved_runs": 0,
            "lowest_cost_algorithms": [],
            "fewest_expansions_algorithm": None,
        }

    min_cost = min(r.total_cost for r in solved)
    optimal_algos = [r.algorithm for r in solved if abs(r.total_cost - min_cost) <= 1e-9]
    most_efficient = min(solved, key=lambda r: (r.nodes_expanded, r.algorithm))

    return {
        "total_runs": len(records),
        "solved_runs": len(solved),
        "optimal_cost": min_cost,
        "lowest_cost_algorithms": optimal_algos,
        "fewest_expansions_algorithm": most_efficient.algorithm,
        "fewest_expansions_count": most_efficient.nodes_expanded,
    }


if __name__ == "__main__":
    # Synthetic email spam-filter evaluation example.
    truth = [1, 0, 1, 1, 0, 0, 1, 0]
    preds = [1, 0, 1, 0, 0, 1, 1, 0]
    metrics = evaluate_classification(truth, preds)
    print("Evaluation Framework Demo (Binary Classification)")
    print(
        f"  Accuracy={metrics.accuracy:.3f}, Precision={metrics.precision:.3f}, "
        f"Recall={metrics.recall:.3f}, F1={metrics.f1_score:.3f}"
    )
