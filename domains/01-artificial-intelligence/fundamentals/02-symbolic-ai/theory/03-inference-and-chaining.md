# C. Inference

> **Epistemic Scope:** Modus Ponens, forward/backward chaining, Robinson's resolution principle, and termination guarantees on propositional Horn clauses are *Established Knowledge* ([Robinson, 1965](https://dblp.org/rec/journals/jacm/Robinson65); [Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. Modus Ponens
The foundational deductive rule of rule-based inference:

$$\frac{P_1, \; P_2, \; \dots, \; P_k, \quad (P_1 \land P_2 \land \dots \land P_k) \rightarrow Q}{Q}$$

If all premises of a rule are known to be true, the conclusion $Q$ may be soundly derived.

## 2. Forward Chaining (Data-Driven Inference)
Starts from known base facts and repeatedly applies Modus Ponens to fire rules whose premises are satisfied, adding new conclusions until a fixed point is reached or a target goal is derived (`code/forward_chaining.py`).
- **Best when:** You want all consequences of new observations (monitoring, alerting, event-driven control).
- **Trade-off:** May derive facts unrelated to a specific query.

## 3. Backward Chaining (Goal-Driven Inference)
Starts from a query literal $G$ and works backward: if $G$ is already a known fact, succeed; otherwise find rules concluding $G$ and recursively prove all of their premises (`code/backward_chaining.py`).
- **Best when:** Answering targeted queries in a large KB with many irrelevant branches (as demonstrated empirically in `experiments/compare_chaining_strategies.py`).

## 4. Resolution and Unification (Conceptual Introduction)
- **Resolution** ([Robinson, 1965](https://dblp.org/rec/journals/jacm/Robinson65)) is a sound and refutation-complete inference rule for general clauses (not just Horn rules):
  $$\frac{(A \lor B), \quad (\neg B \lor C)}{A \lor C}$$
  Propositional resolution entailment can be verified via `entails(['P OR Q', 'NOT P OR R'], 'Q OR R')` in `code/propositional_logic.py`.
- **Unification** extends pattern matching to First-Order Logic by finding a variable substitution $\theta$ that makes two predicates identical (e.g., unifying `Passed(x, CS101)` with `Passed(Alice, CS101)` via $\theta = \{x / \text{Alice}\}$).

## 5. Inference Traces, Contradictions, and Cyclic Rules
- **Inference Traces (`code/inference_trace.py`):** Logging every fired rule and its premises allows reconstructing an exact `WHY` proof tree.
- **Contradictions (`code/contradiction_detector.py`):** In classical logic, an inconsistent KB ($P \land \neg P$) entails *every* statement (principle of explosion). Auditing both direct fact conflicts and derived conflicts before trusting conclusions is essential.
- **Termination & Cyclic Rules:** Rules such as $X \rightarrow Y$ and $Y \rightarrow X$ cause infinite recursion in naive backward chaining. Tracking an active `visiting` goal set (`code/backward_chaining.py`) and firing each rule at most once (`code/forward_chaining.py`) guarantees deterministic termination.
