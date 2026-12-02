"""Tests for consultation Q&A, WHY/HOW explanations, JSON loading, and CLI modes."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

from code.config_loader import load_expert_system_from_dict, load_expert_system_json
from code.working_memory import WorkingMemory
from projects.expert_systems_lab.cli import DEFAULT_CONFIG_PATH, main


class TestConsultationExplanationsAndCLI(unittest.TestCase):
    def test_consultation_asks_missing_facts_and_generates_why_and_how(self) -> None:
        cfg = load_expert_system_json(DEFAULT_CONFIG_PATH)
        captured_why: list[str] = []

        def callback(key: str, prompt: str, why_text: str):
            captured_why.append(why_text)
            if key in cfg.sample_consultation_answers:
                return (cfg.sample_consultation_answers[key], 0.9)
            return None

        res = cfg.engine.backward_chain(WorkingMemory(), "recommended_action", ask_callback=callback)
        self.assertTrue(res.established)
        self.assertEqual(res.value, "cd_to_repo_root_and_rerun")
        self.assertGreater(len(captured_why), 0)
        self.assertIn("recommended_action", captured_why[0])

        how_text = res.explanations.explain_how("recommended_action", res.working_memory)
        self.assertIn("R6_action_cd_repo", how_text)
        self.assertIn("R2_wrong_working_dir", how_text)

    def test_invalid_json_config_rejected(self) -> None:
        with self.assertRaises(ValueError):
            load_expert_system_from_dict({"name": "broken"})

    def test_cli_all_mode_runs_cleanly(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--mode", "all"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("EXPERT SYSTEMS LAB", out)
        self.assertIn("Valid Knowledge Base    : True", out)
        self.assertIn("cd_to_repo_root_and_rerun", out)


if __name__ == "__main__":
    unittest.main()
