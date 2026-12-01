# D. Knowledge Engineering

> **Epistemic Scope:** Knowledge engineering lifecycle practices and Gruber's formal definition of ontologies are *Established Knowledge* ([Gruber, 1993](https://tomgruber.org/writing/ontolingua-kaj-1993/); [Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. Knowledge Acquisition
Extracting explicit domain rules, edge cases, and definitions from domain experts, policy manuals, or formal standards. This manual translation step is historically known as the **knowledge acquisition bottleneck**.

## 2. Knowledge Representation & Rule Design
Good symbolic rule bases follow disciplined software engineering practices:
- Use clear, unambiguous atomic symbol names (`passed_discrete_math`, not `flag_2`).
- Keep rules modular and single-purpose so each rule carries a clear human-readable `explanation`.
- Separate base input facts (`source="transcript"`) from derived conclusions (`source="rule:R1"`).

## 3. Ontologies (Conceptual Introduction)
Thomas Gruber defined an **ontology** as *"an explicit specification of a conceptualization"* ([Gruber, 1993](https://tomgruber.org/writing/ontolingua-kaj-1993/)). An ontology standardizes classes, hierarchies (`is-a`), properties, and constraints so independent systems share consistent vocabulary. *(Formal ontology modeling and knowledge graphs are expanded in AI-003.)*

## 4. Knowledge Base Validation
Before deploying a symbolic system, engineers validate:
1. **Consistency:** No direct or derived contradictions (`detect_conflicts`).
2. **Acyclicity:** No unintended circular rule dependencies (`_find_rule_cycles`).
3. **Completeness & Regression Testing:** Known positive and negative query suites produce exact expected proofs (`code/symbolic_evaluation.py`).

## 5. Explainability and Traceability
Every conclusion in a well-engineered symbolic system traces back to exact rule IDs and asserted base facts, supporting regulatory audits and human oversight.
