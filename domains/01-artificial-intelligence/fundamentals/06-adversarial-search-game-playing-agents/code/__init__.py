"""Adversarial search & zero-sum game-playing framework (AI-006)."""

from .alpha_beta import alpha_beta_search, iterative_deepening_alpha_beta
from .game import MoveDecision, SearchStats, ZeroSumGame
from .minimax import minimax_search
from .tic_tac_toe import (
    MOVE_ORDERINGS,
    TicTacToeGame,
    TicTacToeState,
    order_center_corners_edges,
    order_natural,
    order_reverse,
)
from .transposition import TTEntry, TranspositionTable

__all__ = [
    "MOVE_ORDERINGS",
    "MoveDecision",
    "SearchStats",
    "TTEntry",
    "TicTacToeGame",
    "TicTacToeState",
    "TranspositionTable",
    "ZeroSumGame",
    "alpha_beta_search",
    "iterative_deepening_alpha_beta",
    "minimax_search",
    "order_center_corners_edges",
    "order_natural",
    "order_reverse",
]
