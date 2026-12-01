"""Tests for the Symbolic AI Reasoning Laboratory CLI project."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

from projects.symbolic_ai_lab.cli import main


class TestSymbolicAILabCLI(unittest.TestCase):
    def test_all_modes_run_cleanly(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--mode", "all"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("FORWARD CHAINING", out)
        self.assertIn("BACKWARD CHAINING", out)
        self.assertIn("Consistent Knowledge Base : True", out)
        self.assertIn("Proved          : True", out)

    def test_fact_override_triggers_contradiction_detection(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--mode", "audit", "--add-fact", "academic_probation=true"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("Consistent Knowledge Base : False", out)
        self.assertIn("academic_probation", out)

    def test_unprovable_query(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--mode", "backward", "--query", "eligible_for_honors_research"])
        self.assertEqual(code, 0)
        self.assertIn("Proved          : False", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
