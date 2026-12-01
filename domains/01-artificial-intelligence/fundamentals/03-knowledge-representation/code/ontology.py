"""Lightweight ontology & class hierarchy with cycle detection (AI-003).

Represents concepts (classes), superclass (`is-a`) links, default frame slots,
and typed binary relation schemas. Enforces acyclicity and validates duplicate
or unknown declarations.

Scope Boundary:
    This is an educational taxonomy and schema validator, NOT a full OWL 2 /
    Description Logic tableaux reasoner (no open-world reasoning or automatic
    subsumption classification of complex anonymous class expressions).
"""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any


def _validate_identifier(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string.")
    if any(ch.isspace() for ch in value):
        raise ValueError(f"{label} {value!r} must not contain whitespace.")
    return value


@dataclass(frozen=True)
class Concept:
    """A named class/concept in an ontology with optional parents and default slots."""

    name: str
    parents: tuple[str, ...] = ()
    default_attributes: Mapping[str, Any] = field(default_factory=dict)
    description: str = ""

    def __post_init__(self) -> None:
        _validate_identifier(self.name, "Concept name")
        if self.name in self.parents:
            raise ValueError(f"Concept {self.name!r} cannot be its own parent.")
        if len(set(self.parents)) != len(self.parents):
            raise ValueError(f"Concept {self.name!r} has duplicate parents.")
        for p in self.parents:
            _validate_identifier(p, "Parent concept name")
        if not isinstance(self.default_attributes, Mapping):
            raise TypeError("default_attributes must be a mapping.")


@dataclass(frozen=True)
class RelationSchema:
    """Typed binary relation specification with domain and range concepts."""

    name: str
    domain_concept: str
    range_concept: str
    symmetric: bool = False
    description: str = ""

    def __post_init__(self) -> None:
        _validate_identifier(self.name, "Relation name")
        _validate_identifier(self.domain_concept, "domain_concept")
        _validate_identifier(self.range_concept, "range_concept")
        if not isinstance(self.symmetric, bool):
            raise TypeError("symmetric must be a bool.")


class Ontology:
    """Directed acyclic concept hierarchy and typed relation schema registry."""

    def __init__(self) -> None:
        self._concepts: dict[str, Concept] = {}
        self._relations: dict[str, RelationSchema] = {}

    def add_concept(self, concept: Concept, *, allow_forward_parents: bool = False) -> None:
        """Register a concept, rejecting duplicates, unknown parents, or cycles."""
        if not isinstance(concept, Concept):
            raise TypeError("concept must be a Concept instance.")
        if concept.name in self._concepts:
            raise ValueError(f"Duplicate concept declaration: {concept.name!r}.")
        if not allow_forward_parents:
            for parent in concept.parents:
                if parent not in self._concepts:
                    raise ValueError(
                        f"Concept {concept.name!r} references unknown parent {parent!r}."
                    )
        self._concepts[concept.name] = concept
        cycles = self.detect_cycles()
        if cycles:
            del self._concepts[concept.name]
            raise ValueError(
                f"Adding concept {concept.name!r} introduces an ontology hierarchy cycle: {cycles[0]}"
            )

    def validate_hierarchy(self) -> None:
        """Verify all parent references exist and the concept graph is acyclic."""
        for name, concept in self._concepts.items():
            for parent in concept.parents:
                if parent not in self._concepts:
                    raise ValueError(f"Concept {name!r} references unknown parent {parent!r}.")
        cycles = self.detect_cycles()
        if cycles:
            raise ValueError(f"Ontology hierarchy contains cycle(s): {cycles}")

    def detect_cycles(self) -> tuple[tuple[str, ...], ...]:
        """Detect directed cycles in the child -> parent hierarchy using 3-color DFS."""
        state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done
        path: list[str] = []
        cycles: set[tuple[str, ...]] = set()

        def dfs(node: str) -> None:
            state[node] = 1
            path.append(node)
            concept = self._concepts.get(node)
            if concept is not None:
                for parent in concept.parents:
                    if parent not in self._concepts:
                        continue
                    if state.get(parent, 0) == 1:
                        idx = path.index(parent)
                        cycles.add(tuple(path[idx:] + [parent]))
                    elif state.get(parent, 0) == 0:
                        dfs(parent)
            path.pop()
            state[node] = 2

        for cname in sorted(self._concepts):
            if state.get(cname, 0) == 0:
                dfs(cname)
        return tuple(sorted(cycles))

    def add_relation(self, schema: RelationSchema) -> None:
        """Register a typed binary relation whose domain and range concepts exist."""
        if not isinstance(schema, RelationSchema):
            raise TypeError("schema must be a RelationSchema instance.")
        if schema.name in self._relations:
            raise ValueError(f"Duplicate relation declaration: {schema.name!r}.")
        if schema.domain_concept not in self._concepts:
            raise ValueError(
                f"Relation {schema.name!r} references unknown domain concept {schema.domain_concept!r}."
            )
        if schema.range_concept not in self._concepts:
            raise ValueError(
                f"Relation {schema.name!r} references unknown range concept {schema.range_concept!r}."
            )
        self._relations[schema.name] = schema

    def has_concept(self, name: str) -> bool:
        return name in self._concepts

    def get_concept(self, name: str) -> Concept:
        if name not in self._concepts:
            raise KeyError(f"Unknown concept: {name!r}.")
        return self._concepts[name]

    def has_relation(self, name: str) -> bool:
        return name in self._relations

    def get_relation(self, name: str) -> RelationSchema:
        if name not in self._relations:
            raise KeyError(f"Unknown relation: {name!r}.")
        return self._relations[name]

    @property
    def concepts(self) -> tuple[Concept, ...]:
        return tuple(self._concepts[k] for k in sorted(self._concepts))

    @property
    def relations(self) -> tuple[RelationSchema, ...]:
        return tuple(self._relations[k] for k in sorted(self._relations))

    def get_ancestors(self, concept_name: str) -> tuple[str, ...]:
        """Return all ancestor concepts in deterministic breadth-first inheritance order."""
        if concept_name not in self._concepts:
            raise KeyError(f"Unknown concept: {concept_name!r}.")
        visited: set[str] = {concept_name}
        order: list[str] = []
        queue: deque[str] = deque(self._concepts[concept_name].parents)
        while queue:
            cur = queue.popleft()
            if cur in visited:
                continue
            visited.add(cur)
            order.append(cur)
            queue.extend(self._concepts[cur].parents)
        return tuple(order)

    def is_subclass_of(self, child: str, ancestor: str) -> bool:
        """Return True if child is identical to or inherits from ancestor."""
        if child not in self._concepts:
            raise KeyError(f"Unknown concept: {child!r}.")
        if ancestor not in self._concepts:
            raise KeyError(f"Unknown concept: {ancestor!r}.")
        return child == ancestor or ancestor in self.get_ancestors(child)

    def inheritance_path(self, child: str, ancestor: str) -> tuple[str, ...] | None:
        """Return shortest is-a chain from child to ancestor, or None if unrelated."""
        if child not in self._concepts or ancestor not in self._concepts:
            return None
        if child == ancestor:
            return (child,)
        queue: deque[tuple[str, tuple[str, ...]]] = deque([(child, (child,))])
        visited: set[str] = {child}
        while queue:
            cur, path = queue.popleft()
            for parent in self._concepts[cur].parents:
                if parent == ancestor:
                    return path + (parent,)
                if parent not in visited:
                    visited.add(parent)
                    queue.append((parent, path + (parent,)))
        return None
