"""Typed Knowledge Graph / Semantic Network with validated triples and traversal (AI-003).

Every edge is a directed labeled triple ``(subject, relation, obj)`` validated
against the Ontology's RelationSchema (domain and range concepts) and FrameStore.

Time Complexity:
    - add_triple: O(H) where H is ontology hierarchy height for type validation.
    - find_shortest_path (BFS): O(V + E).
    - reachable_entities: O(V + E) bounded by max_depth.
Space Complexity:
    O(V + E) for adjacency lists and triple index.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from .frames import FrameStore
from .ontology import Ontology


@dataclass(frozen=True)
class Triple:
    """Directed labeled semantic-network edge."""

    subject: str
    relation: str
    obj: str


class KnowledgeGraph:
    """Schema-validated semantic network / knowledge graph."""

    def __init__(self, ontology: Ontology, frames: FrameStore) -> None:
        self._ontology = ontology
        self._frames = frames
        self._triples: set[Triple] = set()
        self._outgoing: dict[str, list[Triple]] = {}

    def add_triple(self, subject: str, relation: str, obj: str) -> Triple:
        """Validate entity existence and relation domain/range types, then add triple."""
        if not self._frames.has_entity(subject):
            raise ValueError(f"Unknown subject entity: {subject!r}.")
        if not self._frames.has_entity(obj):
            raise ValueError(f"Unknown object entity: {obj!r}.")
        if not self._ontology.has_relation(relation):
            raise ValueError(f"Unknown relation: {relation!r}.")

        schema = self._ontology.get_relation(relation)
        subj_ent = self._frames.get_entity(subject)
        obj_ent = self._frames.get_entity(obj)

        if not self._ontology.is_subclass_of(subj_ent.concept, schema.domain_concept):
            raise ValueError(
                f"Type error for relation {relation!r}: subject {subject!r} "
                f"(concept {subj_ent.concept!r}) is not a {schema.domain_concept!r}."
            )
        if not self._ontology.is_subclass_of(obj_ent.concept, schema.range_concept):
            raise ValueError(
                f"Type error for relation {relation!r}: object {obj!r} "
                f"(concept {obj_ent.concept!r}) is not a {schema.range_concept!r}."
            )

        triple = Triple(subject=subject, relation=relation, obj=obj)
        if triple in self._triples:
            raise ValueError(f"Duplicate triple declaration: {triple}.")

        self._insert_raw(triple)
        if schema.symmetric and subject != obj:
            rev = Triple(subject=obj, relation=relation, obj=subject)
            if rev not in self._triples:
                self._insert_raw(rev)
        return triple

    def _insert_raw(self, triple: Triple) -> None:
        self._triples.add(triple)
        self._outgoing.setdefault(triple.subject, []).append(triple)
        self._outgoing[triple.subject].sort(key=lambda t: (t.relation, t.obj))

    @property
    def triples(self) -> tuple[Triple, ...]:
        return tuple(sorted(self._triples, key=lambda t: (t.subject, t.relation, t.obj)))

    def query_triples(
        self,
        *,
        subject: str | None = None,
        relation: str | None = None,
        obj: str | None = None,
    ) -> tuple[Triple, ...]:
        """Filter triples by any combination of subject, relation, and object."""
        return tuple(
            t
            for t in self.triples
            if (subject is None or t.subject == subject)
            and (relation is None or t.relation == relation)
            and (obj is None or t.obj == obj)
        )

    def find_shortest_path(self, start: str, target: str) -> tuple[Triple, ...] | None:
        """Find the shortest directed path of triples from start to target via BFS."""
        if not self._frames.has_entity(start):
            raise KeyError(f"Unknown entity: {start!r}.")
        if not self._frames.has_entity(target):
            raise KeyError(f"Unknown entity: {target!r}.")
        if start == target:
            return ()

        queue: deque[tuple[str, tuple[Triple, ...]]] = deque([(start, ())])
        visited: set[str] = {start}

        while queue:
            cur, path = queue.popleft()
            for edge in self._outgoing.get(cur, ()):
                if edge.obj == target:
                    return path + (edge,)
                if edge.obj not in visited:
                    visited.add(edge.obj)
                    queue.append((edge.obj, path + (edge,)))
        return None

    def reachable_entities(
        self,
        start: str,
        *,
        relation: str | None = None,
        max_depth: int = 3,
    ) -> dict[str, int]:
        """Return entities reachable from start within max_depth hops (mapping entity -> hop count)."""
        if not self._frames.has_entity(start):
            raise KeyError(f"Unknown entity: {start!r}.")
        if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0:
            raise ValueError("max_depth must be a non-negative integer.")

        distances: dict[str, int] = {start: 0}
        queue: deque[tuple[str, int]] = deque([(start, 0)])

        while queue:
            cur, depth = queue.popleft()
            if depth >= max_depth:
                continue
            for edge in self._outgoing.get(cur, ()):
                if relation is not None and edge.relation != relation:
                    continue
                if edge.obj not in distances:
                    distances[edge.obj] = depth + 1
                    queue.append((edge.obj, depth + 1))

        distances.pop(start, None)
        return dict(sorted(distances.items(), key=lambda kv: (kv[1], kv[0])))
