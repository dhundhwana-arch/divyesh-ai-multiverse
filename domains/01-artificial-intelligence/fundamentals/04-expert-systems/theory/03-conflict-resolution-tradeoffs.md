# 03. Conflict Resolution Strategies and Trade-Offs

When multiple rules match Working Memory simultaneously, the **conflict resolution** policy deterministically picks which rule fires first (`code/conflict_resolution.py`):

| Strategy | Selection Criterion | Strength | Trade-Off / Risk |
|---|---|---|---|
| **Priority (Salience)** | Highest explicit numeric `priority` | Direct author control over safety-critical overrides | Manual priorities become hard to maintain in large rule bases |
| **Specificity** | Most antecedent conditions (`len(conditions)`) | Automatically prefers narrow exceptions over broad defaults | Can be skewed if redundant conditions are added to a rule |
| **Recency** | Highest logical timestamp among matched facts | Keeps reasoning focused on the newest user observations | Sensitive to the order in which facts were entered |

Run `experiments/compare_conflict_resolution.py` to see all three strategies select different first conclusions on the exact same rule base and facts.
