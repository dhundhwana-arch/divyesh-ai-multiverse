# 06. Representation Trade-Offs, Practical Examples, and Limitations

> **Epistemic Scope:** The expressiveness vs. tractability trade-off is a foundational principle of Knowledge Representation ([Brachman & Levesque, 2004](https://shop.elsevier.com/books/knowledge-representation-and-reasoning/brachman/978-1-55860-932-7)).

## 1. Core Engineering Trade-Offs
1. **Expressiveness vs. Inference Cost:** Richer logics (full FOL, expressive OWL profiles) capture subtle constraints but make reasoning undecidable or exponentially slow. Restricted formalisms (propositional Horn clauses, finite-domain Datalog, acyclic frame hierarchies) run in predictable polynomial time.
2. **Uncertainty:** Classical frames, ontologies, and crisp triples treat facts as `True`/`False`. Representing noisy sensors or ambiguous real-world probabilities requires probabilistic graphical models or hybrid approaches.
3. **Inconsistency:** Duplicate declarations, type violations, and cyclic hierarchies corrupt downstream queries; strict schema validation (`code/ontology.py`, `code/serialization.py`) catches these defects at load time.
4. **Maintainability:** Sharing defaults via ontology inheritance reduces duplication, but deep hierarchies require explicit provenance traces (`code/query_engine.py`) so engineers can debug where a value came from.

## 2. Practical Examples & Limitations
- **Well-suited:** Enterprise asset catalogs, software dependency graphs, university curriculum schemas, configuration validation, and explainable metadata governance.
- **Poorly suited:** Unstructured perception (images, audio, raw prose), rapidly shifting ambiguous concepts without stable schemas, or high-uncertainty statistical forecasting.
