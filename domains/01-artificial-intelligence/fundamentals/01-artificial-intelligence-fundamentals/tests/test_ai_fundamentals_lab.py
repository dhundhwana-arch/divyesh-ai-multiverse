"""Tests for the AI Fundamentals Laboratory CLI project."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from projects.ai_fundamentals_lab.cli import main
from projects.ai_fundamentals_lab.demos import load_config


class TestAIFundamentalsLabCLI(unittest.TestCase):
    def test_list_flag(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--list"])
        self.assertEqual(code, 0)
        output = buf.getvalue()
        self.assertIn("rule-based", output)
        self.assertIn("heuristic-search", output)

    def test_run_all_demos_deterministic(self) -> None:
        buf1 = io.StringIO()
        with redirect_stdout(buf1):
            code1 = main(["--demo", "all"])
        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            code2 = main(["--demo", "all"])
        self.assertEqual(code1, 0)
        self.assertEqual(code2, 0)
        self.assertIn("RULE-BASED AI SYSTEM", buf1.getvalue())
        self.assertIn("EVALUATION FRAMEWORK", buf1.getvalue())
        self.assertIn("Best action: cover_crops", buf1.getvalue())

    def test_custom_config_override(self) -> None:
        cfg = load_config()
        cfg["rule_based_system"] = {
            "temperature_c": 22.0,
            "soil_moisture_pct": 60.0,
            "humidity_pct": 50.0,
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            custom_path = Path(tmpdir) / "custom.json"
            custom_path.write_text(json.dumps(cfg), encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = main(["--demo", "rule-based", "--config", str(custom_path)])
            self.assertEqual(code, 0)
            self.assertIn("nominal", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
