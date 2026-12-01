"""High-level explained query engine over a KRModel (AI-003)."""

from __future__ import annotations

from collections.abc import Sequence

from .serialization import KRModel


class KRQueryEngine:
    """Provides human-readable explanations for entity, inheritance, graph, and predicate queries."""

    def __init__(self, model: KRModel) -> None:
        self.model = model

    def explain_entity(self, entity_id: str) -> str:
        ent = self.model.frames.get_entity(entity_id)
        ancestors = self.model.ontology.get_ancestors(ent.concept)
        attrs = self.model.frames.resolve_all_attributes(entity_id)
        outgoing = self.model.graph.query_triples(subject=entity_id)

        lines = [
            f"Entity: {ent.entity_id}",
            f"  Direct Concept : {ent.concept}",
            f"  Superclasses   : {' -> '.join(ancestors) if ancestors else '(root)'}",
            "  Effective Frame Attributes:",
        ]
        for key, res in attrs.items():
            lines.append(
                f"    - {key} = {res.value!r}  [{res.source}; path: {' -> '.join(res.inheritance_chain)}]"
            )
        lines.append("  Outgoing Semantic Relations:")
        if outgoing:
            for t in outgoing:
                lines.append(f"    - ({t.subject}) --[{t.relation}]--> ({t.obj})")
        else:
            lines.append("    - (none)")
        return "\n".join(lines)

    def explain_class_membership(self, entity_id: str, concept_name: str) -> str:
        ent = self.model.frames.get_entity(entity_id)
        is_member = self.model.ontology.is_subclass_of(ent.concept, concept_name)
        path = self.model.ontology.inheritance_path(ent.concept, concept_name)
        if is_member and path is not None:
            return (
                f"YES: '{entity_id}' is an instance of '{concept_name}'. "
                f"Explanation path: {entity_id} (instance_of) -> {' -> '.join(path)}."
            )
        return (
            f"NO: '{entity_id}' (concept '{ent.concept}') does not inherit from '{concept_name}'."
        )

    def explain_attribute(self, entity_id: str, attribute: str) -> str:
        res = self.model.frames.resolve_attribute(entity_id, attribute)
        if not res.found:
            return (
                f"NOT FOUND: Attribute '{attribute}' is not defined on '{entity_id}' "
                f"or its ancestors ({' -> '.join(res.inheritance_chain)})."
            )
        kind = "inherited default" if res.is_inherited else "local entity override"
        return (
            f"{entity_id}.{attribute} = {res.value!r} ({kind} from {res.source}; "
            f"lookup chain: {' -> '.join(res.inheritance_chain)})."
        )

    def explain_relation_path(self, start_id: str, target_id: str) -> str:
        path = self.model.graph.find_shortest_path(start_id, target_id)
        if path is None:
            return f"NO PATH: No directed semantic path exists from '{start_id}' to '{target_id}'."
        if len(path) == 0:
            return f"TRIVIAL PATH: '{start_id}' and '{target_id}' are the same entity (0 hops)."
        rendered = " -> ".join(f"{e.subject} -[{e.relation}]-> {e.obj}" for e in path)
        return f"PATH FOUND ({len(path)} hop(s)): {rendered}"

    def explain_predicate_query(self, predicate: str, pattern: Sequence[str]) -> str:
        matches = self.model.predicates.query_pattern(predicate, pattern)
        if not matches:
            return f"NO MATCHES for {predicate}({', '.join(pattern)})."
        lines = [f"MATCHES ({len(matches)}) for {predicate}({', '.join(pattern)}):"]
        for m in matches:
            lines.append(f"  - {m}")
        return "\n".join(lines)
