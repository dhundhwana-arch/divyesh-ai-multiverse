"""Executable educational implementations for AI-001: Artificial Intelligence Fundamentals."""

from .constraint_satisfaction import CSPProblem, CSPResult, solve_csp
from .decision_under_uncertainty import (
    DecisionOption,
    DecisionResult,
    bayes_update,
    choose_best_action,
)
from .evaluation_framework import (
    ClassificationMetrics,
    SearchBenchmarkRecord,
    evaluate_classification,
    summarize_search_benchmarks,
)
from .heuristic_search import HeuristicSearchResult, a_star_search, manhattan_distance
from .intelligent_agent import (
    AgentSimulationResult,
    GridEnvironment,
    ModelBasedCleaningAgent,
    SimpleReflexCleaningAgent,
    simulate_agent,
)
from .rule_based_system import InferenceResult, Rule, RuleBasedEngine
from .uninformed_search import SearchResult, bfs_search, dfs_search, ucs_search

__all__ = [
    "AgentSimulationResult",
    "CSPProblem",
    "CSPResult",
    "ClassificationMetrics",
    "DecisionOption",
    "DecisionResult",
    "GridEnvironment",
    "HeuristicSearchResult",
    "InferenceResult",
    "ModelBasedCleaningAgent",
    "Rule",
    "RuleBasedEngine",
    "SearchBenchmarkRecord",
    "SearchResult",
    "SimpleReflexCleaningAgent",
    "a_star_search",
    "bayes_update",
    "bfs_search",
    "choose_best_action",
    "dfs_search",
    "evaluate_classification",
    "manhattan_distance",
    "simulate_agent",
    "solve_csp",
    "summarize_search_benchmarks",
    "ucs_search",
]
