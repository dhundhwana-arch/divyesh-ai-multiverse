"""Executable Knowledge Representation components for AI-003."""

from .frames import AttributeResolution, FrameInstance, FrameStore
from .knowledge_graph import KnowledgeGraph, Triple
from .ontology import Concept, Ontology, RelationSchema
from .predicate_logic import (
    PredicateFact,
    PredicateRuleDerivation,
    PredicateStore,
    QuantifierResult,
)
from .query_engine import KRQueryEngine
from .serialization import (
    KRModel,
    export_kr_model,
    export_to_json,
    import_from_json,
    import_kr_model,
)

__all__ = [
    "AttributeResolution",
    "Concept",
    "FrameInstance",
    "FrameStore",
    "KRModel",
    "KRQueryEngine",
    "KnowledgeGraph",
    "Ontology",
    "PredicateFact",
    "PredicateRuleDerivation",
    "PredicateStore",
    "QuantifierResult",
    "RelationSchema",
    "Triple",
    "export_kr_model",
    "export_to_json",
    "import_from_json",
    "import_kr_model",
]
