"""Minimax search with configurable depth limit and node budget (AI-006)."""

from __future__ import annotations

import math
import time

from .game import A, MoveDecision, S, SearchStats, ZeroSumGame


def minimax_search(
    game: ZeroSumGame[S, A],
    state: S,
    *,
    max_depth: int | None = None,
    max_nodes: int = 600_000,
) -> MoveDecision[A]:
    """Compute optimal move under full or depth-limited Minimax."""
    if max_depth is not None and (isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0):
        raise ValueError("max_depth must be None or a non-negative integer.")
    if isinstance(max_nodes, bool) or not isinstance(max_nodes, int) or max_nodes <= 0:
        raise ValueError("max_nodes must be a positive integer.")

    t0 = time.perf_counter()
    nodes = 0
    term_leaves = 0
    heur_leaves = 0
    limit_hit = False

    def _value(cur: S, depth: int) -> float:
        nonlocal nodes, term_leaves, heur_leaves, limit_hit
        nodes += 1
        if game.is_terminal(cur):
            term_leaves += 1
            return game.terminal_utility(cur)
        if (max_depth is not None and depth >= max_depth) or nodes >= max_nodes:
            if nodes >= max_nodes:
                limit_hit = True
            heur_leaves += 1
            return game.evaluate_heuristic(cur)

        maximizing = game.is_maximizing_turn(cur)
        best = -math.inf if maximizing else math.inf
        for act in game.legal_actions(cur):
            v = _value(game.apply_action(cur, act), depth + 1)
            if maximizing:
                if v > best:
                    best = v
            else:
                if v < best:
                    best = v
        return best

    if game.is_terminal(state):
        val = game.terminal_utility(state)
        stats = SearchStats(1, 1, 0, 0, 0, (time.perf_counter() - t0) * 1000.0)
        return MoveDecision("Minimax", None, val, max_depth, False, stats)

    if max_depth == 0:
        val = game.evaluate_heuristic(state)
        stats = SearchStats(1, 0, 1, 0, 0, (time.perf_counter() - t0) * 1000.0)
        return MoveDecision("Minimax", None, val, 0, True, stats)

    nodes += 1
    maximizing = game.is_maximizing_turn(state)
    best_val = -math.inf if maximizing else math.inf
    best_action: A | None = None

    for act in game.legal_actions(state):
        v = _value(game.apply_action(state, act), 1)
        # Strict > / < preserves deterministic tie-breaking by first legal action
        if maximizing:
            if v > best_val:
                best_val = v
                best_action = act
        else:
            if v < best_val:
                best_val = v
                best_action = act

    stats = SearchStats(
        nodes_visited=nodes,
        terminal_leaves=term_leaves,
        heuristic_leaves=heur_leaves,
        cutoffs=0,
        cache_hits=0,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
        node_limit_hit=limit_hit,
    )
    return MoveDecision(
        algorithm="Minimax",
        action=best_action,
        value=best_val,
        depth_limit=max_depth,
        used_heuristic_eval=(heur_leaves > 0),
        stats=stats,
    )
