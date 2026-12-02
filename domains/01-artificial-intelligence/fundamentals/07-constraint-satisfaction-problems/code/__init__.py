"""Core Constraint Satisfaction Problem (CSP) engine for AI-007."""

from .backtracking import INFERENCE_MODES, solve_backtracking
from .csp_model import (
    CSP,
    Constraint,
    CSPSolution,
    SearchStats,
    binary_constraint,
    unary_constraint,
)
from .heuristics import VALUE_STRATEGIES, VARIABLE_STRATEGIES, order_domain_values, select_unassigned_variable
from .min_conflicts import solve_min_conflicts
from .propagation import ac3, enforce_unary_consistency, forward_check

__all__ = [
    "CSP",
    "CSPSolution",
    "Constraint",
    "INFERENCE_MODES",
    "SearchStats",
    "VALUE_STRATEGIES",
    "VARIABLE_STRATEGIES",
    "ac3",
    "binary_constraint",
    "enforce_unary_consistency",
    "forward_check",
    "order_domain_values",
    "select_unassigned_variable",
    "solve_backtracking",
    "solve_min_conflicts",
    "unary_constraint",
]
