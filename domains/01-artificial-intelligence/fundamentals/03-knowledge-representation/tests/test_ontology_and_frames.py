"""Tests for ontology class hierarchy, cycle detection, and frame attribute inheritance."""

from __future__ import annotations

import unittest

from code.frames import FrameInstance, FrameStore
from code.ontology import Concept, Ontology, RelationSchema


class TestOntologyAndFrames(unittest.TestCase):
    def _sample_ontology(self) -> Ontology:
        ont = Ontology()
        ont.add_concept(Concept("Thing", (), {"exists": True, "color": "unknown"}))
        ont.add_concept(Concept("Device", ("Thing",), {"powered": True, "color": "gray"}))
        ont.add_concept(Concept("EdgeDevice", ("Device",), {"portable": True}))
        return ont

    def test_hierarchy_and_inheritance_paths(self) -> None:
        ont = self._sample_ontology()
        self.assertTrue(ont.is_subclass_of("EdgeDevice", "Thing"))
        self.assertFalse(ont.is_subclass_of("Thing", "EdgeDevice"))
        self.assertEqual(ont.inheritance_path("EdgeDevice", "Thing"), ("EdgeDevice", "Device", "Thing"))

    def test_cycle_detection_and_rejection(self) -> None:
        ont = Ontology()
        ont.add_concept(Concept("A", ("B",)), allow_forward_parents=True)
        with self.assertRaises(ValueError):
            ont.add_concept(Concept("B", ("A",)), allow_forward_parents=True)
        with self.assertRaises(ValueError):
            Concept("SelfLoop", ("SelfLoop",))

    def test_duplicate_and_unknown_declarations_rejected(self) -> None:
        ont = self._sample_ontology()
        with self.assertRaises(ValueError):
            ont.add_concept(Concept("Device", ("Thing",)))
        with self.assertRaises(ValueError):
            ont.add_concept(Concept("Orphan", ("MissingParent",)))
        with self.assertRaises(ValueError):
            ont.add_relation(RelationSchema("bad_rel", "Thing", "MissingRange"))

    def test_frame_inheritance_and_overrides(self) -> None:
        ont = self._sample_ontology()
        store = FrameStore(ont)
        store.add_entity(FrameInstance("tablet_1", "EdgeDevice", {"color": "black"}))

        # Own override wins over ancestor default
        color_res = store.resolve_attribute("tablet_1", "color")
        self.assertTrue(color_res.found)
        self.assertEqual(color_res.value, "black")
        self.assertFalse(color_res.is_inherited)

        # Inherited from Device
        power_res = store.resolve_attribute("tablet_1", "powered")
        self.assertTrue(power_res.found)
        self.assertTrue(power_res.value)
        self.assertTrue(power_res.is_inherited)
        self.assertEqual(power_res.inheritance_chain, ("tablet_1", "EdgeDevice", "Device"))

        # Missing attribute handled cleanly
        missing = store.resolve_attribute("tablet_1", "nonexistent")
        self.assertFalse(missing.found)


if __name__ == "__main__":
    unittest.main()
