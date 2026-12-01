"""Tests for JSON serialization, schema validation, explanations, and CLI execution."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

from code.query_engine import KRQueryEngine
from code.serialization import export_kr_model, import_from_json, import_kr_model
from projects.knowledge_representation_lab.cli import DEFAULT_CONFIG_PATH, main


class TestSerializationAndCLI(unittest.TestCase):
    def test_json_roundtrip_and_query_explanations(self) -> None:
        model = import_from_json(DEFAULT_CONFIG_PATH)
        exported = export_kr_model(model)
        reloaded = import_kr_model(exported)

        engine = KRQueryEngine(reloaded)
        mem = engine.explain_class_membership("kr_explorer", "IntelligentSystem")
        self.assertIn("YES:", mem)
        self.assertIn("KnowledgeBaseSystem -> SymbolicSystem -> IntelligentSystem", mem)

        attr = engine.explain_attribute("kr_explorer", "explainable")
        self.assertIn("True", attr)
        self.assertIn("SymbolicSystem", attr)

        path = engine.explain_relation_path("kr_explorer", "gpu_cluster_01")
        self.assertIn("PATH FOUND (3 hop(s))", path)

    def test_invalid_json_schema_rejected(self) -> None:
        with self.assertRaises(ValueError):
            import_kr_model({"concepts": []})  # missing required top keys

    def test_cli_all_mode_executes_cleanly(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--mode", "all"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("KNOWLEDGE REPRESENTATION LAB", out)
        self.assertIn("Hierarchy Cycles Detected: none", out)
        self.assertIn("Round-trip schema validation passed: True", out)


if __name__ == "__main__":
    unittest.main()
