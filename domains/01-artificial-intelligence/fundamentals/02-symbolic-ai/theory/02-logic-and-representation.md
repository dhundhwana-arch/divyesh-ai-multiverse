# B. Logic and Representation

> **Epistemic Scope:** Propositional logic, truth tables, entailment, and first-order logic syntax/semantics are *Established Knowledge* ([Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. Syntax vs. Semantics
- **Syntax** defines which symbol sequences are well-formed formulas (implemented by the recursive-descent parser in `code/symbolic_expression.py`).
- **Semantics** defines the truth value of every well-formed formula under a given interpretation or model $M$ (implemented in `code/propositional_logic.py`).

## 2. Propositional Logic and Logical Connectives

Given atomic propositions $P, Q \in \{\text{False}, \text{True}\}$:

| $P$ | $Q$ | $\neg P$ (`NOT`) | $P \land Q$ (`AND`) | $P \lor Q$ (`OR`) | $P \rightarrow Q$ (`IMPLIES`) | $P \leftrightarrow Q$ (`IFF`) |
|---|---|---|---|---|---|---|
| F | F | T | F | F | T | T |
| F | T | T | F | T | T | F |
| T | F | F | F | T | F | F |
| T | T | F | T | T | T | T |

Note that material implication $P \rightarrow Q$ is logically equivalent to $\neg P \lor Q$; it is false **only** when $P$ is true and $Q$ is false.

## 3. Satisfiability, Tautology, Contradiction, and Equivalence
- **Satisfiable:** True under at least one truth assignment (`is_satisfiable`).
- **Tautology (Valid):** True under *every* truth assignment, e.g., $P \lor \neg P$ (`is_tautology`).
- **Contradiction (Unsatisfiable):** False under every truth assignment, e.g., $P \land \neg P$ (`is_contradiction`).
- **Logical Equivalence ($A \equiv B$):** $A \leftrightarrow B$ is a tautology, e.g., De Morgan's Law $\neg(P \land Q) \equiv (\neg P \lor \neg Q)$ (`are_logically_equivalent`).
- **Semantic Entailment ($\text{KB} \models \alpha$):** Every model satisfying all sentences in $\text{KB}$ also satisfies $\alpha$ (`entails`).

## 4. Predicates, Relations, and First-Order Logic (Conceptual Introduction)
Propositional logic treats each fact as an indivisible atom (e.g., `passed_alice_cs101`). **First-Order Logic (FOL)** increases expressive power by introducing:
- **Constants** naming objects (`Alice`, `CS101`).
- **Predicates and Relations** expressing properties or relationships (`Passed(Alice, CS101)`, `Prereq(CS101, CS201)`).
- **Variables and Quantifiers:** Universal ($\forall x$) and Existential ($\exists x$), e.g.:
  $$\forall s \, (\text{Passed}(s, \text{CS101}) \land \text{Passed}(s, \text{Math101}) \rightarrow \text{FoundationsComplete}(s))$$

*(Full FOL unification and ontology engines are built progressively in upcoming Knowledge Representation topics starting with AI-003.)*
