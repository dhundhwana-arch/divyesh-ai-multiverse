"""Comprehensive tests for Tic-Tac-Toe, Minimax, Alpha-Beta, move ordering, and TT."""

from __future__ import annotations

import unittest

from code.alpha_beta import alpha_beta_search, iterative_deepening_alpha_beta
from code.minimax import minimax_search
from code.tic_tac_toe import MOVE_ORDERINGS, TicTacToeGame, TicTacToeState


class TestAdversarialSearch(unittest.TestCase):
    def setUp(self) -> None:
        self.game = TicTacToeGame()

    def test_terminal_states_and_illegal_actions(self) -> None:
        x_win = TicTacToeState.from_string("XXX OO. ...", "O")
        self.assertTrue(self.game.is_terminal(x_win))
        self.assertEqual(self.game.terminal_utility(x_win), 1.0)
        self.assertEqual(self.game.legal_actions(x_win), ())
        with self.assertRaises(ValueError):
            self.game.apply_action(x_win, 5)

        draw = TicTacToeState.from_string("XOX XOO OXO", "X")
        self.assertTrue(self.game.is_terminal(draw))
        self.assertEqual(self.game.terminal_utility(draw), 0.0)

        non_term = self.game.initial_state
        self.assertFalse(self.game.is_terminal(non_term))
        with self.assertRaises(ValueError):
            self.game.terminal_utility(non_term)

        s1 = self.game.apply_action(non_term, 4)
        with self.assertRaises(ValueError):
            self.game.apply_action(s1, 4)  # occupied square
        with self.assertRaises(ValueError):
            self.game.apply_action(s1, 9)  # out of bounds

    def test_tactical_forced_win_and_forced_block(self) -> None:
        # Immediate win for X at square 2
        win_state = TicTacToeState.from_string("XX. OO. ...", "X")
        dec_m = minimax_search(self.game, win_state)
        dec_ab = alpha_beta_search(self.game, win_state)
        self.assertEqual(dec_m.action, 2)
        self.assertEqual(dec_m.value, 1.0)
        self.assertEqual(dec_ab.value, dec_m.value)

        # Forced block for X at square 2
        block_state = TicTacToeState.from_string("OO. .X. ...", "X")
        dec_block = alpha_beta_search(self.game, block_state)
        self.assertEqual(dec_block.action, 2)
        self.assertEqual(dec_block.value, 0.0)

    def test_alpha_beta_matches_minimax_and_prunes_nodes(self) -> None:
        state = TicTacToeState.from_string("X.. .O. ...", "X")
        m = minimax_search(self.game, state)
        ab_nat = alpha_beta_search(self.game, state, move_order=MOVE_ORDERINGS["natural"])
        ab_cce = alpha_beta_search(self.game, state, move_order=MOVE_ORDERINGS["center_corners_edges"])
        ab_tt = alpha_beta_search(
            self.game,
            state,
            move_order=MOVE_ORDERINGS["center_corners_edges"],
            use_transposition=True,
        )

        self.assertEqual(m.value, ab_nat.value)
        self.assertEqual(m.value, ab_cce.value)
        self.assertEqual(m.value, ab_tt.value)
        self.assertLess(ab_nat.stats.nodes_visited, m.stats.nodes_visited)
        self.assertGreater(ab_nat.stats.cutoffs, 0)
        self.assertGreater(ab_tt.stats.cache_hits, 0)
        self.assertLess(ab_tt.stats.nodes_visited, ab_cce.stats.nodes_visited)

    def test_depth_limit_uses_heuristic_and_iterative_deepening_converges(self) -> None:
        state = TicTacToeState.from_string("X.O .X. ...", "O")
        shallow = alpha_beta_search(self.game, state, max_depth=2)
        self.assertTrue(shallow.used_heuristic_eval)
        self.assertGreater(shallow.stats.heuristic_leaves, 0)
        self.assertGreater(shallow.value, -1.0)
        self.assertLess(shallow.value, 1.0)

        id_dec = iterative_deepening_alpha_beta(self.game, state, max_depth=6)
        exact = minimax_search(self.game, state)
        self.assertEqual(id_dec.value, exact.value)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            minimax_search(self.game, self.game.initial_state, max_depth=-1)
        with self.assertRaises(ValueError):
            alpha_beta_search(self.game, self.game.initial_state, max_nodes=0)
        with self.assertRaises(ValueError):
            TicTacToeState.from_string("XXX", "X")


if __name__ == "__main__":
    unittest.main()
