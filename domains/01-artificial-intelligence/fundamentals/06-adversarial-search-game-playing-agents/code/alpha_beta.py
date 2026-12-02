"""Alpha-Beta pruning with deterministic move ordering, transposition table, and iterative deepening (AI-006)."""

from __future__ import annotations

import math
import time
from collections.abc import Callable, Sequence

from .game import A, MoveDecision, S, SearchStats, ZeroSumGame
from .transposition import TranspositionTable

MoveOrderFn = Callable[[Sequence[A]], list[A]]


def alpha_beta_search(
    game: ZeroSumGame[S, A],
    state: S,
    *,
    max_depth: int | None = None,
    move_order: MoveOrderFn[A] | None = None,
    use_transposition: bool = False,
    transposition_table: TranspositionTable | None = None,
    max_nodes: int = 600_000,
    algorithm_label: str = "Alpha-Beta",
) -> MoveDecision[A]:
    """Run Alpha-Beta pruning, returning the exact same backed-up value as Minimax."""
    if max_depth is not None and (isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0):
        raise ValueError("max_depth must be None or a non-negative integer.")
    if isinstance(max_nodes, bool) or not isinstance(max_nodes, int) or max_nodes <= 0:
        raise ValueError("max_nodes must be a positive integer.")

    t0 = time.perf_counter()
    tt = transposition_table if transposition_table is not None else (TranspositionTable() if use_transposition else None)
    initial_hits = tt.hits if tt is not None else 0

    nodes = 0
    term_leaves = 0
    heur_leaves = 0
    cutoffs = 0
    limit_hit = False

    effective_max = max_depth if max_depth is not None else 999

    def _ordered_actions(cur: S, tt_best: A | None) -> list[A]:
        acts = list(game.legal_actions(cur))
        if move_order is not None:
            acts = move_order(acts)
        if tt_best is not None and tt_best in acts:
            acts.remove(tt_best)
            acts.insert(0, tt_best)
        return acts

    def _ab(cur: S, remaining_depth: int, alpha: float, beta: float) -> float:
        nonlocal nodes, term_leaves, heur_leaves, cutoffs, limit_hit
        nodes += 1
        if game.is_terminal(cur):
            term_leaves += 1
            return game.terminal_utility(cur)
        if remaining_depth <= 0 or nodes >= max_nodes:
            if nodes >= max_nodes:
                limit_hit = True
            heur_leaves += 1
            return game.evaluate_heuristic(cur)

        alpha_orig = alpha
        beta_orig = beta
        key = game.state_key(cur) if tt is not None else None
        tt_best: A | None = None

        if tt is not None and key is not None:
            cached, alpha, beta, tt_best = tt.lookup(key, remaining_depth, alpha, beta)
            if cached is not None:
                return cached

        maximizing = game.is_maximizing_turn(cur)
        best_val = -math.inf if maximizing else math.inf
        best_act: A | None = None

        for act in _ordered_actions(cur, tt_best):
            val = _ab(game.apply_action(cur, act), remaining_depth - 1, alpha, beta)
            if maximizing:
                if val > best_val:
                    best_val = val
                    best_act = act
                if best_val > alpha:
                    alpha = best_val
                if alpha >= beta:
                    cutoffs += 1
                    break
            else:
                if val < best_val:
                    best_val = val
                    best_act = act
                if best_val < beta:
                    beta = best_val
                if alpha >= beta:
                    cutoffs += 1
                    break

        if tt is not None and key is not None and not limit_hit:
            if best_val <= alpha_orig:
                flag = "UPPERBOUND"
            elif best_val >= beta_orig:
                flag = "LOWERBOUND"
            else:
                flag = "EXACT"
            tt.store(key, remaining_depth, best_val, flag, best_act)

        return best_val

    if game.is_terminal(state):
        val = game.terminal_utility(state)
        stats = SearchStats(1, 1, 0, 0, 0, (time.perf_counter() - t0) * 1000.0)
        return MoveDecision(algorithm_label, None, val, max_depth, False, stats)

    if effective_max == 0:
        val = game.evaluate_heuristic(state)
        stats = SearchStats(1, 0, 1, 0, 0, (time.perf_counter() - t0) * 1000.0)
        return MoveDecision(algorithm_label, None, val, 0, True, stats)

    nodes += 1
    maximizing = game.is_maximizing_turn(state)
    alpha = -math.inf
    beta = math.inf
    best_val = -math.inf if maximizing else math.inf
    best_action: A | None = None

    root_tt_best = None
    if tt is not None:
        _, _, _, root_tt_best = tt.lookup(game.state_key(state), effective_max, alpha, beta)

    for act in _ordered_actions(state, root_tt_best):
        val = _ab(game.apply_action(state, act), effective_max - 1, alpha, beta)
        if maximizing:
            if val > best_val:
                best_val = val
                best_action = act
            if best_val > alpha:
                alpha = best_val
        else:
            if val < best_val:
                best_val = val
                best_action = act
            if best_val < beta:
                beta = best_val

    stats = SearchStats(
        nodes_visited=nodes,
        terminal_leaves=term_leaves,
        heuristic_leaves=heur_leaves,
        cutoffs=cutoffs,
        cache_hits=(tt.hits - initial_hits) if tt is not None else 0,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
        node_limit_hit=limit_hit,
    )
    return MoveDecision(
        algorithm=algorithm_label,
        action=best_action,
        value=best_val,
        depth_limit=max_depth,
        used_heuristic_eval=(heur_leaves > 0),
        stats=stats,
    )


def iterative_deepening_alpha_beta(
    game: ZeroSumGame[S, A],
    state: S,
    *,
    max_depth: int = 9,
    move_order: MoveOrderFn[A] | None = None,
) -> MoveDecision[A]:
    """Iterative Deepening Alpha-Beta reusing a shared TranspositionTable across depths 1..max_depth."""
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth <= 0:
        raise ValueError("max_depth must be a positive integer.")

    t0 = time.perf_counter()
    tt = TranspositionTable()
    total_nodes = total_term = total_heur = total_cutoffs = 0
    last_decision: MoveDecision[A] | None = None

    for depth in range(1, max_depth + 1):
        dec = alpha_beta_search(
            game,
            state,
            max_depth=depth,
            move_order=move_order,
            transposition_table=tt,
            algorithm_label=f"ID-AlphaBeta(d={depth})",
        )
        total_nodes += dec.stats.nodes_visited
        total_term += dec.stats.terminal_leaves
        total_heur += dec.stats.heuristic_leaves
        total_cutoffs += dec.stats.cutoffs
        last_decision = dec
        if not dec.used_heuristic_eval:
            break  # Full tree resolved to exact terminal leaves

    assert last_decision is not None
    agg_stats = SearchStats(
        nodes_visited=total_nodes,
        terminal_leaves=total_term,
        heuristic_leaves=total_heur,
        cutoffs=total_cutoffs,
        cache_hits=tt.hits,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
    )
    return MoveDecision(
        algorithm=f"ID-AlphaBeta(max={max_depth})",
        action=last_decision.action,
        value=last_decision.value,
        depth_limit=max_depth,
        used_heuristic_eval=last_decision.used_heuristic_eval,
        stats=agg_stats,
    )
