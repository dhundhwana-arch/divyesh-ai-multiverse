"""Frame-based entity representation with inherited default attributes (AI-003).

Inspired by Marvin Minsky's Frames (1974): each entity is an instance of an
ontology Concept. Slot lookups check the instance's own attributes first
(allowing specific overrides), then walk the concept's deterministic superclass
chain to resolve inherited default values with full provenance.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from .ontology import Ontology, _validate_identifier


@dataclass(frozen=True)
class FrameInstance:
    """Typed entity record with optional own attribute overrides."""

    entity_id: str
    concept: str
    own_attributes: Mapping[str, Any] = field(default_factory=dict)
    description: str = ""

    def __post_init__(self) -> None:
        _validate_identifier(self.entity_id, "entity_id")
        _validate_identifier(self.concept, "concept")
        if not isinstance(self.own_attributes, Mapping):
            raise TypeError("own_attributes must be a mapping.")


@dataclass(frozen=True)
class AttributeResolution:
    """Provenance-rich result of resolving an attribute on a frame entity."""

    entity_id: str
    attribute: str
    found: bool
    value: Any
    source: str
    is_inherited: bool
    inheritance_chain: tuple[str, ...]


class FrameStore:
    """Registry of typed FrameInstances linked to an Ontology."""

    def __init__(self, ontology: Ontology) -> None:
        if not isinstance(ontology, Ontology):
            raise TypeError("ontology must be an Ontology instance.")
        self._ontology = ontology
        self._entities: dict[str, FrameInstance] = {}

    def add_entity(self, instance: FrameInstance) -> None:
        if not isinstance(instance, FrameInstance):
            raise TypeError("instance must be a FrameInstance.")
        if instance.entity_id in self._entities:
            raise ValueError(f"Duplicate entity declaration: {instance.entity_id!r}.")
        if not self._ontology.has_concept(instance.concept):
            raise ValueError(
                f"Entity {instance.entity_id!r} references unknown concept {instance.concept!r}."
            )
        self._entities[instance.entity_id] = instance

    def has_entity(self, entity_id: str) -> bool:
        return entity_id in self._entities

    def get_entity(self, entity_id: str) -> FrameInstance:
        if entity_id not in self._entities:
            raise KeyError(f"Unknown entity: {entity_id!r}.")
        return self._entities[entity_id]

    @property
    def entities(self) -> tuple[FrameInstance, ...]:
        return tuple(self._entities[k] for k in sorted(self._entities))

    def instances_of(self, concept_name: str, *, include_subclasses: bool = True) -> tuple[str, ...]:
        """Return sorted entity IDs belonging to concept_name."""
        if not self._ontology.has_concept(concept_name):
            raise KeyError(f"Unknown concept: {concept_name!r}.")
        matches: list[str] = []
        for eid in sorted(self._entities):
            ent = self._entities[eid]
            if include_subclasses:
                if self._ontology.is_subclass_of(ent.concept, concept_name):
                    matches.append(eid)
            elif ent.concept == concept_name:
                matches.append(eid)
        return tuple(matches)

    def resolve_attribute(self, entity_id: str, attribute: str) -> AttributeResolution:
        """Resolve a single slot on entity_id with override and inheritance provenance."""
        ent = self.get_entity(entity_id)
        if attribute in ent.own_attributes:
            return AttributeResolution(
                entity_id=entity_id,
                attribute=attribute,
                found=True,
                value=ent.own_attributes[attribute],
                source=f"entity:{entity_id} (own override)",
                is_inherited=False,
                inheritance_chain=(entity_id,),
            )

        chain = (ent.concept,) + self._ontology.get_ancestors(ent.concept)
        for idx, cname in enumerate(chain):
            concept = self._ontology.get_concept(cname)
            if attribute in concept.default_attributes:
                return AttributeResolution(
                    entity_id=entity_id,
                    attribute=attribute,
                    found=True,
                    value=concept.default_attributes[attribute],
                    source=f"concept:{cname} (default)",
                    is_inherited=True,
                    inheritance_chain=(entity_id,) + chain[: idx + 1],
                )

        return AttributeResolution(
            entity_id=entity_id,
            attribute=attribute,
            found=False,
            value=None,
            source="not_found",
            is_inherited=False,
            inheritance_chain=(entity_id,) + chain,
        )

    def resolve_all_attributes(self, entity_id: str) -> dict[str, AttributeResolution]:
        """Resolve every own and inherited attribute available on entity_id."""
        ent = self.get_entity(entity_id)
        keys: set[str] = set(ent.own_attributes.keys())
        for cname in (ent.concept,) + self._ontology.get_ancestors(ent.concept):
            keys.update(self._ontology.get_concept(cname).default_attributes.keys())
        return {k: self.resolve_attribute(entity_id, k) for k in sorted(keys)}
