#!/usr/bin/env python3
"""Reproducible experiment comparing Minimax, Alpha-Beta, move ordering, and depth limits."""

from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = TOPIC_ROOT.parents[3]
for p in (str(REPO_ROOT), str(TOPIC_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from code.alpha_beta import alpha_beta_search
from code.minimax import minimax_search
from code.tic_tac_toe import MOVE_ORDERINGS, TicTacToeGame, TicTacToeState


def run_experiment() -> None:
    game = TicTacToeGame()
    opening = game.initial_state
    midgame = TicTacToeState.from_string("X.. .O. ...", "X")

    print("AI-006 Reproducible Experiment: Minimax vs. Alpha-Beta, Move Ordering & Transposition Table")
    print("Primary metrics: nodes_visited, cutoffs, cache_hits, and exact value equivalence.")
    print("=" * 96)

    for label, state in (("Empty Opening (X to move)", opening), ("After 1.X0 2.O4 (X to move)", midgame)):
        print(f"\nPosition: {label}")
        runs = [
            minimax_search(game, state),
            alpha_beta_search(game, state, move_order=MOVE_ORDERINGS["reverse"], algorithm_label="AB(reverse)"),
            alpha_beta_search(game, state, move_order=MOVE_ORDERINGS["natural"], algorithm_label="AB(natural)"),
            alpha_beta_search(game, state, move_order=MOVE_ORDERINGS["center_corners_edges"], algorithm_label="AB(center_corners)"),
            alpha_beta_search(
                game,
                state,
                move_order=MOVE_ORDERINGS["center_corners_edges"],
                use_transposition=True,
                algorithm_label="AB(center_corners+TT)",
            ),
        ]
        ref_val = runs[0].value
        for r in runs:
            assert r.value == ref_val, f"Equivalence violation: {r.algorithm} got {r.value} != {ref_val}"
            s = r.stats
            print(
                f"  {r.algorithm:<23s} | move={r.action} | val={r.value:+.1f} | "
                f"nodes={s.nodes_visited:<7d} | cuts={s.cutoffs:<6d} | "
                f"tt_hits={s.cache_hits:<5d} | {s.runtime_ms:7.2f} ms"
            )
    print("=" * 96)


if __name__ == "__main__":
    run_experiment()
