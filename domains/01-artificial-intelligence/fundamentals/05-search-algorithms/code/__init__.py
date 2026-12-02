"""Reusable search framework and advanced search algorithms for AI-005."""

from .beam_search import beam_search
from .bidirectional_search import bidirectional_bfs
from .environments import SlidingPuzzleProblem, WeightedGridProblem
from .heuristics import HeuristicAuditReport, audit_heuristic, check_dominance
from .informed_advanced import greedy_best_first_search, ida_star_search
from .problem import (
    ReversibleSearchProblem,
    SearchProblem,
    SearchResult,
    Transition,
    validate_solution_path,
)
from .uninformed_advanced import dls_search, iddfs_search

__all__ = [
    "HeuristicAuditReport",
    "ReversibleSearchProblem",
    "SearchProblem",
    "SearchResult",
    "SlidingPuzzleProblem",
    "Transition",
    "WeightedGridProblem",
    "audit_heuristic",
    "beam_search",
    "bidirectional_bfs",
    "check_dominance",
    "dls_search",
    "greedy_best_first_search",
    "ida_star_search",
    "iddfs_search",
    "validate_solution_path",
]
