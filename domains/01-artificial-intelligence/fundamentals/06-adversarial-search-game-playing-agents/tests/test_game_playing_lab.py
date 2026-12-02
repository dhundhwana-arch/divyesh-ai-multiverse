"""Integration test for the AI-006 Game Playing Lab CLI."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

from projects.game_playing_lab.cli import main


class TestGamePlayingLabCLI(unittest.TestCase):
    def test_cli_all_mode_runs_and_matches_values(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--mode", "all"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("ADVERSARIAL SEARCH & GAME-PLAYING LAB", out)
        self.assertIn("Alpha-Beta(CCE+TT)", out)
        self.assertIn("ID-AlphaBeta", out)


if __name__ == "__main__":
    unittest.main()
