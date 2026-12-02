# 05. Knowledge-Base Validation, Contradictions, and Maintenance

As rule bases grow, maintenance becomes the primary engineering risk. `code/validator.py` checks three core failure modes before deployment:
1. **Contradictory Rules:** Two rules with identical conditions asserting different values for the same conclusion key.
2. **Dependency Cycles:** Circular rule chains (`x -> y -> x`) that cause infinite loops without active-goal cycle detection.
3. **Unreachable Rules:** Rules referencing condition keys that are neither askable/input facts nor concluded by any other rule.

Missing knowledge (gaps where no rule matches a valid case) is surfaced cleanly as `established=False` rather than fabricating an answer.
