"""Executable educational implementations for AI-002: Symbolic AI."""

from .backward_chaining import BackwardChainResult, backward_chain
from .contradiction_detector import ConflictReport, detect_conflicts
from .forward_chaining import ForwardChainResult, forward_chain
from .inference_trace import InferenceStep, InferenceTrace
from .knowledge_base import Fact, HornRule, KnowledgeBase, Literal, format_literal
from .propositional_logic import (
    are_logically_equivalent,
    entails,
    evaluate,
    is_contradiction,
    is_satisfiable,
    is_tautology,
    truth_table,
)
from .symbolic_evaluation import QueryCase, SymbolicEvalReport, evaluate_engine
from .symbolic_expression import (
    And,
    Expr,
    Iff,
    Implies,
    Not,
    Or,
    Symbol,
    extract_symbols,
    parse_expression,
)

__all__ = [
    "And",
    "BackwardChainResult",
    "ConflictReport",
    "Expr",
    "Fact",
    "ForwardChainResult",
    "HornRule",
    "Iff",
    "Implies",
    "InferenceStep",
    "InferenceTrace",
    "KnowledgeBase",
    "Literal",
    "Not",
    "Or",
    "QueryCase",
    "Symbol",
    "SymbolicEvalReport",
    "are_logically_equivalent",
    "backward_chain",
    "detect_conflicts",
    "entails",
    "evaluate",
    "evaluate_engine",
    "extract_symbols",
    "format_literal",
    "forward_chain",
    "is_contradiction",
    "is_satisfiable",
    "is_tautology",
    "parse_expression",
    "truth_table",
]
