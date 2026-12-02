"""Integration test for the AI-005 Search Algorithms Lab CLI."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

from projects.search_algorithms_lab.cli import main


class TestSearchAlgorithmsLabCLI(unittest.TestCase):
    def test_cli_all_mode_executes_and_validates_paths(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--mode", "all"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("SEARCH ALGORITHMS LAB", out)
        self.assertIn("IDA*", out)
        self.assertIn("Bidirectional-BFS", out)
        self.assertIn("admissible=True, consistent=True", out)


if __name__ == "__main__":
    unittest.main()
