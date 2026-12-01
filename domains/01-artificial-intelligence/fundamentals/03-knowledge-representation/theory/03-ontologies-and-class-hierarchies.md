# 03. Ontologies, Concepts, Properties, and Class Hierarchies

> **Epistemic Scope:** Ontology specifications and W3C Semantic Web standards are *Established Knowledge* ([Gruber, 1993](https://tomgruber.org/writing/ontolingua-kaj-1993/); [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/); [Baader et al., Description Logic Handbook](https://www.cambridge.org/core/books/description-logic-handbook/F050683766E57EE9BB07BC01BB7A7069)).

## 1. What an Ontology Is
An **ontology** is *"an explicit specification of a conceptualization"* ([Gruber, 1993](https://tomgruber.org/writing/ontolingua-kaj-1993/)). It defines:
1. **Concepts (Classes):** Domain categories arranged in a directed acyclic `is-a` hierarchy.
2. **Properties / Relation Schemas:** Typed domain and range constraints (e.g., `runs_on : IntelligentSystem -> ComputeNode`) plus structural flags such as symmetry (`connected_to`).
3. **Axioms & Constraints:** Rules ensuring structural validity — most fundamentally, rejecting **hierarchy cycles** (`A is-a B` and `B is-a A`), unknown parent classes, and duplicate declarations.

## 2. Boundary: Educational Implementation vs. Full Description-Logic Reasoners
`code/ontology.py` implements a **closed-world, deterministic taxonomy and schema validator** with 3-color DFS cycle detection and shortest `is-a` path explanations. It does **not** implement a full OWL 2 / Description Logic tableaux reasoner (such as open-world inference, cardinality restrictions, or automatic classification of anonymous intersections/unions). That boundary is kept explicit so learners understand what the code actually proves versus what full DL reasoners add.
