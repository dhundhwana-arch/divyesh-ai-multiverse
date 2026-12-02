"""Verify that core repository files, roadmap domains, and AI-001..AI-007 structures exist."""

from __future__ import annotations

import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FUNDAMENTALS = REPO_ROOT / "domains" / "01-artificial-intelligence" / "fundamentals"


class TestRepositoryIntegrity(unittest.TestCase):
    """Structural sanity checks for DIVYESH AI MULTIVERSE."""

    def test_required_root_files_exist(self) -> None:
        required = [
            "README.md",
            "ROADMAP.md",
            "CONTRIBUTING.md",
            "LICENSE",
            ".gitignore",
            ".editorconfig",
            "pyproject.toml",
            "requirements/ai-fundamentals.txt",
            "requirements/symbolic-ai.txt",
            "requirements/knowledge-representation.txt",
            "requirements/expert-systems.txt",
            "requirements/search-algorithms.txt",
            "requirements/adversarial-search.txt",
            "requirements/constraint-satisfaction-problems.txt",
            "scripts/run_all_tests.py",
            "scripts/run_ai_001_lab.py",
            "scripts/run_ai_002_lab.py",
            "scripts/run_ai_003_lab.py",
            "scripts/run_ai_004_lab.py",
            "scripts/run_ai_005_lab.py",
            "scripts/run_ai_006_lab.py",
            "scripts/run_ai_007_lab.py",
        ]
        for rel in required:
            with self.subTest(file=rel):
                path = REPO_ROOT / rel
                self.assertTrue(path.is_file(), f"Missing required file: {rel}")
                self.assertGreater(path.stat().st_size, 0, f"File is empty: {rel}")

    def test_roadmap_preserves_all_20_domains(self) -> None:
        roadmap = (REPO_ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        expected_domains = [
            "Artificial Intelligence & AI Agents",
            "Quantum Computing & Quantum Security",
            "Cybersecurity & Digital Trust",
            "Advanced Machine Learning & Deep Science",
            "Systems Engineering & Cloud Infrastructure",
            "Semiconductor & Computer Architecture",
            "Spatial Computing, AR/VR & Robotics",
            "Climate Tech & Energy-Efficient Computing",
            "Mathematics, Statistics & Theoretical Computer Science",
            "Next-Generation Software Engineering",
            "Data Engineering & Future Databases",
            "Emerging & Experimental Technologies",
            "Blockchain & Decentralized Systems",
            "Internet of Things & Edge Intelligence",
            "Web Technologies & Internet Architecture",
            "Operating Systems & Programming Languages",
            "Advanced Simulation & Digital Twins",
            "Bioinformatics & Computational Science",
            "Human-Computer Interaction & UX Engineering",
            "Technology Research & Innovation",
        ]
        for domain in expected_domains:
            with self.subTest(domain=domain):
                self.assertIn(domain, roadmap)

    def test_implemented_topic_structures_exist(self) -> None:
        subdirs = ["theory", "code", "projects", "experiments", "tests", "resources"]
        topics = (
            ("AI-001", FUNDAMENTALS / "01-artificial-intelligence-fundamentals"),
            ("AI-002", FUNDAMENTALS / "02-symbolic-ai"),
            ("AI-003", FUNDAMENTALS / "03-knowledge-representation"),
            ("AI-004", FUNDAMENTALS / "04-expert-systems"),
            ("AI-005", FUNDAMENTALS / "05-search-algorithms"),
            ("AI-006", FUNDAMENTALS / "06-adversarial-search-game-playing-agents"),
            ("AI-007", FUNDAMENTALS / "07-constraint-satisfaction-problems"),
        )
        for topic_name, topic_root in topics:
            for sub in subdirs:
                with self.subTest(topic=topic_name, subdir=sub):
                    self.assertTrue((topic_root / sub).is_dir())


if __name__ == "__main__":
    unittest.main()
