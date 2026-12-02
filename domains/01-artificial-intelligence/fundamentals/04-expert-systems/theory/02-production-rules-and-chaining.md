# 02. Production Rules, Rule Matching, and Chaining Strategies

> **Epistemic Scope:** Production systems, Rete pattern matching, and forward/backward chaining are *Established Knowledge* ([Forgy, 1982](https://www.osti.gov/etdeweb/biblio/5363922); [Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. IF–THEN Production Rules
A production rule pairs conjunctive antecedent **conditions** (`fact_key op expected`) with a **conclusion** (`conclusion_key = conclusion_value`), plus metadata (`priority`, `rule_confidence`, and `explanation`). In `code/rule_model.py`, supported operators are `==`, `!=`, `<`, `<=`, `>`, `>=`, and `in`.

## 2. Forward Chaining vs. Backward Chaining
- **Forward Chaining (`ExpertSystemEngine.forward_chain`):** Repeatedly collects all matching unfired rules into an **agenda** (conflict set), picks one via conflict resolution, asserts its conclusion into Working Memory, and stops at fixed point or when the target goal is reached.
- **Backward Chaining (`ExpertSystemEngine.backward_chain`):** Starts from a goal (`recommended_action`), finds rules that conclude it, recursively solves unknown premises, and invokes an optional `ask_callback` to query the user only for missing facts relevant to the active proof path.

*(Note: Production shells with thousands of rules use incremental pattern matchers such as Charles Forgy's **Rete** network ([Forgy, 1982](https://www.osti.gov/etdeweb/biblio/5363922)). This educational lab uses direct linear rule matching for clarity and transparency.)*
