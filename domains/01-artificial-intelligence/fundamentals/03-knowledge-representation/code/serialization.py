"""Schema-validated JSON import and export for Knowledge Representation models (AI-003)."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .frames import FrameInstance, FrameStore
from .knowledge_graph import KnowledgeGraph
from .ontology import Concept, Ontology, RelationSchema
from .predicate_logic import PredicateStore


@dataclass
class KRModel:
    """Container bundling Ontology, FrameStore, KnowledgeGraph, and PredicateStore."""

    name: str
    ontology: Ontology
    frames: FrameStore
    graph: KnowledgeGraph
    predicates: PredicateStore


REQUIRED_TOP_KEYS = ("concepts", "relations", "entities", "triples")


def import_kr_model(data: Mapping[str, Any]) -> KRModel:
    """Validate JSON-compatible dictionary schema and construct a complete KRModel."""
    if not isinstance(data, Mapping):
        raise TypeError("KR model data must be a JSON object/mapping.")
    for key in REQUIRED_TOP_KEYS:
        if key not in data or not isinstance(data[key], list):
            raise ValueError(f"KR schema error: required list field {key!r} is missing or invalid.")

    ontology = Ontology()
    # Two-phase load allows concepts in any JSON order while still rejecting unknown parents & cycles.
    for item in data["concepts"]:
        if not isinstance(item, Mapping) or "name" not in item:
            raise ValueError(f"Invalid concept entry: {item!r}")
        ontology.add_concept(
            Concept(
                name=str(item["name"]),
                parents=tuple(str(p) for p in item.get("parents", [])),
                default_attributes=dict(item.get("default_attributes", {})),
                description=str(item.get("description", "")),
            ),
            allow_forward_parents=True,
        )
    ontology.validate_hierarchy()

    for rel in data["relations"]:
        if not isinstance(rel, Mapping):
            raise ValueError(f"Invalid relation entry: {rel!r}")
        ontology.add_relation(
            RelationSchema(
                name=str(rel["name"]),
                domain_concept=str(rel["domain_concept"]),
                range_concept=str(rel["range_concept"]),
                symmetric=bool(rel.get("symmetric", False)),
                description=str(rel.get("description", "")),
            )
        )

    frames = FrameStore(ontology)
    for ent in data["entities"]:
        if not isinstance(ent, Mapping):
            raise ValueError(f"Invalid entity entry: {ent!r}")
        frames.add_entity(
            FrameInstance(
                entity_id=str(ent["entity_id"]),
                concept=str(ent["concept"]),
                own_attributes=dict(ent.get("own_attributes", {})),
                description=str(ent.get("description", "")),
            )
        )

    graph = KnowledgeGraph(ontology, frames)
    for tri in data["triples"]:
        if not isinstance(tri, Mapping):
            raise ValueError(f"Invalid triple entry: {tri!r}")
        graph.add_triple(str(tri["subject"]), str(tri["relation"]), str(tri["obj"]))

    predicates = PredicateStore()
    for p in data.get("predicates", []):
        if not isinstance(p, Mapping) or "predicate" not in p or "args" not in p:
            raise ValueError(f"Invalid predicate entry: {p!r}")
        predicates.add_fact(str(p["predicate"]), *(str(a) for a in p["args"]))

    return KRModel(
        name=str(data.get("name", "Unnamed KR Model")),
        ontology=ontology,
        frames=frames,
        graph=graph,
        predicates=predicates,
    )


def export_kr_model(model: KRModel) -> dict[str, Any]:
    """Serialize a KRModel into a deterministic JSON-compatible dictionary."""
    return {
        "name": model.name,
        "concepts": [
            {
                "name": c.name,
                "parents": list(c.parents),
                "default_attributes": dict(sorted(c.default_attributes.items())),
                "description": c.description,
            }
            for c in model.ontology.concepts
        ],
        "relations": [
            {
                "name": r.name,
                "domain_concept": r.domain_concept,
                "range_concept": r.range_concept,
                "symmetric": r.symmetric,
                "description": r.description,
            }
            for r in model.ontology.relations
        ],
        "entities": [
            {
                "entity_id": e.entity_id,
                "concept": e.concept,
                "own_attributes": dict(sorted(e.own_attributes.items())),
                "description": e.description,
            }
            for e in model.frames.entities
        ],
        "triples": [
            {"subject": t.subject, "relation": t.relation, "obj": t.obj}
            for t in model.graph.triples
            if (not model.ontology.get_relation(t.relation).symmetric) or (t.subject <= t.obj)
        ],
        "predicates": [
            {"predicate": f.predicate, "args": list(f.args)}
            for f in model.predicates.facts
        ],
    }


def import_from_json(path: Path) -> KRModel:
    if not path.is_file():
        raise FileNotFoundError(f"KR JSON file not found: {path}")
    return import_kr_model(json.loads(path.read_text(encoding="utf-8")))


def export_to_json(model: KRModel, path: Path) -> None:
    path.write_text(json.dumps(export_kr_model(model), indent=2) + "\n", encoding="utf-8")
