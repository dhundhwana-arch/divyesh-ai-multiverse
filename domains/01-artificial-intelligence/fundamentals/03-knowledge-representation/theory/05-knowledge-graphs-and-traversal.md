# 05. Knowledge Graphs and Graph Traversal

> **Epistemic Scope:** RDF triple modeling and graph traversal algorithms are *Established Knowledge* ([W3C RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/); [Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. Knowledge Graphs as Typed Triples
Modern **Knowledge Graphs** represent structured facts as directed triples `(subject, relation, object)` — the same core data model standardized in [W3C RDF 1.1](https://www.w3.org/TR/rdf11-concepts/).

In `code/knowledge_graph.py`, every triple is validated at insertion time against:
1. Entity existence in `FrameStore`.
2. Relation declaration in `Ontology`.
3. Subclass compatibility with the relation's `domain_concept` and `range_concept`.

## 2. Traversal Operations
- **Direct triple filtering (`query_triples`):** Pattern queries by subject, relation, or object.
- **Shortest semantic path (`find_shortest_path`):** Breadth-First Search (BFS) finding the minimum-hop chain of labeled edges between two entities (e.g., `kr_explorer -[runs_on]-> termux_tablet -[connected_to]-> lab_gateway -[connected_to]-> gpu_cluster_01`).
- **Bounded reachability (`reachable_entities`):** Multi-hop neighborhood discovery up to `max_depth`.
