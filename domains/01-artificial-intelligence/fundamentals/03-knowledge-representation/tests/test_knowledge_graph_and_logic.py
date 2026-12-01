"""Tests for KnowledgeGraph validation/traversal and finite-domain FOL predicates."""

from __future__ import annotations

import unittest

from code.frames import FrameInstance, FrameStore
from code.knowledge_graph import KnowledgeGraph
from code.ontology import Concept, Ontology, RelationSchema
from code.predicate_logic import PredicateStore


class TestKnowledgeGraphAndPredicateLogic(unittest.TestCase):
    def setUp(self) -> None:
        self.ont = Ontology()
        self.ont.add_concept(Concept("Node", ()))
        self.ont.add_concept(Concept("Server", ("Node",)))
        self.ont.add_concept(Concept("App", ()))
        self.ont.add_relation(RelationSchema("runs_on", "App", "Node"))
        self.ont.add_relation(RelationSchema("connects", "Node", "Node", symmetric=True))

        self.frames = FrameStore(self.ont)
        self.frames.add_entity(FrameInstance("app_1", "App"))
        self.frames.add_entity(FrameInstance("edge_1", "Node"))
        self.frames.add_entity(FrameInstance("srv_1", "Server"))

        self.kg = KnowledgeGraph(self.ont, self.frames)
        self.kg.add_triple("app_1", "runs_on", "edge_1")
        self.kg.add_triple("edge_1", "connects", "srv_1")

    def test_graph_traversal_and_symmetric_edges(self) -> None:
        path = self.kg.find_shortest_path("app_1", "srv_1")
        self.assertIsNotNone(path)
        assert path is not None
        self.assertEqual(len(path), 2)
        self.assertEqual(path[0].relation, "runs_on")
        self.assertEqual(path[1].relation, "connects")

        # Symmetric relation enables reverse lookup
        rev = self.kg.query_triples(subject="srv_1", relation="connects", obj="edge_1")
        self.assertEqual(len(rev), 1)

        reach = self.kg.reachable_entities("app_1", max_depth=2)
        self.assertEqual(reach, {"edge_1": 1, "srv_1": 2})

    def test_invalid_triples_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.kg.add_triple("edge_1", "runs_on", "app_1")  # domain/range type mismatch
        with self.assertRaises(ValueError):
            self.kg.add_triple("unknown_ent", "runs_on", "edge_1")
        with self.assertRaises(ValueError):
            self.kg.add_triple("app_1", "unknown_rel", "edge_1")
        with self.assertRaises(ValueError):
            self.kg.add_triple("app_1", "runs_on", "edge_1")  # duplicate triple

    def test_predicate_pattern_quantifiers_and_rules(self) -> None:
        ps = PredicateStore()
        ps.add_fact("RunsOn", "app_1", "edge_1")
        ps.add_fact("OfflineCapable", "edge_1")

        matches = ps.query_pattern("RunsOn", ("?a", "edge_1"))
        self.assertEqual(matches, [{"?a": "app_1"}])

        derived = ps.apply_production_rule(
            "derive_offline_app",
            [("RunsOn", ("?a", "?n")), ("OfflineCapable", ("?n",))],
            ("OfflineApp", ("?a",)),
        )
        self.assertEqual(len(derived), 1)
        self.assertTrue(ps.has_fact("OfflineApp", "app_1"))

        q_all = ps.evaluate_forall(["app_1", "app_2"], lambda x: ps.has_fact("OfflineApp", x))
        self.assertFalse(q_all.holds)
        self.assertEqual(q_all.witness_or_counterexample, "app_2")

        q_ex = ps.evaluate_exists(["app_1", "app_2"], lambda x: ps.has_fact("OfflineApp", x))
        self.assertTrue(q_ex.holds)
        self.assertEqual(q_ex.witness_or_counterexample, "app_1")


if __name__ == "__main__":
    unittest.main()
