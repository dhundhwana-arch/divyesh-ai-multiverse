# 01. What Knowledge Representation Is and Why AI Systems Need It

> **Epistemic Scope:** Foundational definitions of Knowledge Representation and Reasoning (KRR) are *Established Knowledge* ([Brachman & Levesque, 2004](https://shop.elsevier.com/books/knowledge-representation-and-reasoning/brachman/978-1-55860-932-7); [Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. Definition
**Knowledge Representation (KR)** is the study of how to encode information about a domain in a formal, structured symbol system so an intelligent agent can store, query, validate, and reason over it.

An AI system needs explicit knowledge representation whenever it must:
- Answer structured queries beyond raw string matching.
- Share domain vocabulary unambiguously across modules or teams.
- Enforce type constraints and detect contradictions before acting.
- Explain *why* a conclusion holds using auditable derivation or inheritance paths.

## 2. Facts, Entities, Attributes, Relations, and Structured Knowledge
- **Entity (Individual):** A specific object in the world (e.g., `termux_tablet`, `kr_explorer`).
- **Concept (Class):** A category grouping entities with shared properties (e.g., `EdgeDevice`, `SymbolicSystem`).
- **Attribute (Slot / Property):** A key-value feature describing an entity or concept default (e.g., `portable = True`, `ram_gb = 8`).
- **Relation:** A typed link connecting two entities (e.g., `(kr_explorer, runs_on, termux_tablet)`).
- **Fact:** An asserted ground statement — either an attribute value, a graph triple, or a predicate fact (`RunsOn(kr_explorer, termux_tablet)`).

Separating **schema** (concepts and relation types in `code/ontology.py`) from **instances** (entities and triples in `code/frames.py` and `code/knowledge_graph.py`) prevents invalid links such as asserting that a hardware node `runs_on` a software app.
