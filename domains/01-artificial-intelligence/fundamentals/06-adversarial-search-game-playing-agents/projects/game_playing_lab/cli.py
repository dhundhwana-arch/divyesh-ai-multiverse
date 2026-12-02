"""CLI for the AI-006 Game Playing Lab."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from code.alpha_beta import alpha_beta_search, iterative_deepening_alpha_beta
from code.minimax import minimax_search
from code.tic_tac_toe import MOVE_ORDERINGS, TicTacToeGame, TicTacToeState
from shared.python.formatting import format_banner, format_section

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "default_config.json"


def _fmt(dec) -> str:
    s = dec.stats
    return (
        f"  {dec.algorithm:<26s} | move={str(dec.action):<4s} | val={dec.value:+.3f} | "
        f"nodes={s.nodes_visited:<7d} | term={s.terminal_leaves:<6d} | heur={s.heuristic_leaves:<4d} | "
        f"cuts={s.cutoffs:<5d} | tt_hits={s.cache_hits:<5d}"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="game-playing-lab",
        description="Game Playing Lab — Minimax, Alpha-Beta, Move Ordering & TT (AI-006)",
    )
    parser.add_argument(
        "--mode",
        choices=("compare", "ordering", "depth", "all"),
        default="all",
        help="Experiment/demo mode (default: all).",
    )
    parser.add_argument("--config", type=Path, default=None, help="Optional JSON positions file.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = json.loads((args.config or DEFAULT_CONFIG_PATH).read_text(encoding="utf-8"))
    game = TicTacToeGame()
    positions = cfg["positions"]

    print(
        format_banner(
            "ADVERSARIAL SEARCH & GAME-PLAYING LAB",
            f"DIVYESH AI MULTIVERSE — Topic AI-006 | Mode: {args.mode}",
        )
    )

    if args.mode in ("compare", "all"):
        print(format_section("1. MINIMAX vs ALPHA-BETA vs ALPHA-BETA+TT ON TEST POSITIONS"))
        for pos in positions:
            state = TicTacToeState.from_string(pos["board"], pos["turn"])
            print(f"\nPosition: {pos['name']} (turn={pos['turn']}) — {pos['description']}")
            m = minimax_search(game, state)
            ab = alpha_beta_search(game, state, algorithm_label="Alpha-Beta(natural)")
            ab_tt = alpha_beta_search(
                game,
                state,
                move_order=MOVE_ORDERINGS["center_corners_edges"],
                use_transposition=True,
                algorithm_label="Alpha-Beta(CCE+TT)",
            )
            print(_fmt(m))
            print(_fmt(ab))
            print(_fmt(ab_tt))
            assert m.value == ab.value == ab_tt.value, "Value mismatch between Minimax and Alpha-Beta!"

    if args.mode in ("ordering", "all"):
        print(format_section("2. MOVE ORDERING EFFECT ON EMPTY BOARD (EXACT VALUE = 0.0)"))
        empty = game.initial_state
        for name, fn in MOVE_ORDERINGS.items():
            dec = alpha_beta_search(game, empty, move_order=fn, algorithm_label=f"AB({name})")
            print(_fmt(dec))

    if args.mode in ("depth", "all"):
        print(format_section("3. DEPTH-LIMITED HEURISTIC SEARCH vs FULL EXACT SEARCH (midgame_tactical)"))
        mid = TicTacToeState.from_string("X.O .X. ...", "O")
        for d in (1, 2, 4, None):
            label = f"AB(depth={d})" if d is not None else "AB(full_exact)"
            dec = alpha_beta_search(game, mid, max_depth=d, algorithm_label=label)
            print(_fmt(dec))
        id_dec = iterative_deepening_alpha_beta(game, mid, max_depth=7, move_order=MOVE_ORDERINGS["center_corners_edges"])
        print(_fmt(id_dec))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
