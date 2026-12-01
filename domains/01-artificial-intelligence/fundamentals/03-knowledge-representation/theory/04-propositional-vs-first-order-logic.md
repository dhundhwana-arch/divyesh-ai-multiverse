# 04. Propositional Logic vs. First-Order Logic, Predicates, and Rules

> **Epistemic Scope:** Propositional logic, First-Order Logic (FOL), quantifiers, and Datalog/production rules are *Established Knowledge* ([Brachman & Levesque, 2004](https://shop.elsevier.com/books/knowledge-representation-and-reasoning/brachman/978-1-55860-932-7); [Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. Propositional Logic vs. First-Order Logic (FOL)

| Dimension | Propositional Logic (`AI-002`) | First-Order Logic (`AI-003` Theory & Subset) |
|---|---|---|
| Basic unit | Indivisible boolean atom (`passed_cs101`) | Predicates over objects (`RunsOn(kr_explorer, termux_tablet)`) |
| Generalization | Cannot express rules over arbitrary objects without enumerating every instance | Variables and quantifiers ($\forall x$, $\exists x$) generalize over entire classes |
| Complexity | Decidable (NP-complete for SAT; linear for Horn clauses) | Semi-decidable in general; decidable over finite domains |

## 2. Predicate Logic, Variables, Quantifiers, and Interpretation
An **interpretation** maps constants to domain objects and predicates to relations (sets of tuples) over a domain $D$:
- **Ground atomic predicate:** `RunsOn(kr_explorer, termux_tablet)`
- **Universal quantification ($\forall x \in D, P(x)$):** True iff *every* entity $x \in D$ satisfies $P(x)$; falsified by a single **counterexample**.
- **Existential quantification ($\exists x \in D, P(x)$):** True iff *at least one* entity $x \in D$ satisfies $P(x)$; proved by a **witness**.

## 3. Rule-Based Representation & Supported Educational Subset
`code/predicate_logic.py` implements a **finite-domain FOL subset**:
- Ground predicate storage (`PredicateStore`)
- Variable pattern matching (`RunsOn(?sys, termux_tablet)`)
- Finite-domain `FORALL` and `EXISTS` evaluation returning concrete witnesses or counterexamples
- Safe Datalog-style production rules (`RunsOn(?sys, ?node) AND SupportsOffline(?node) -> OfflineReady(?sys)`)

**Explicit Boundary:** This module does **not** implement general first-order resolution theorem proving, Skolemization, function symbols, or infinite Herbrand universes.
