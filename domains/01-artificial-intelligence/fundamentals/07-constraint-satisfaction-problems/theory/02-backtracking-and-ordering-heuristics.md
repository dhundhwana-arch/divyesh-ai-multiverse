# 02. Backtracking Search and Ordering Heuristics (MRV, Degree, LCV)

## 1. Backtracking Search (`code/backtracking.py`)
Plain depth-first search over assignments would test $d^n$ leaves. **Backtracking search** assigns one variable at a time and checks consistency *immediately* after each assignment, pruning an entire subtree as soon as any constraint fails:

```text
function BACKTRACK(assignment, domains):
  if assignment is complete: return assignment
  var = SELECT_UNASSIGNED_VARIABLE(assignment, domains)
  for value in ORDER_DOMAIN_VALUES(var, assignment, domains):
    if consistent(var=value, assignment):
      assignment[var] = value
      result = BACKTRACK(assignment, domains)
      if result != failure: return result
      remove var from assignment
  return failure
```

- **Worst-Case Complexity:** Time $O(d^n)$, Space $O(n)$ (recursion stack) without domain copies, or $O(n^2 d)$ when copying domains per level.

## 2. Variable Ordering: MRV and Degree Heuristic (`code/heuristics.py`)
- **Minimum Remaining Values (MRV / Fail-First):** Choose the unassigned variable with the *fewest* legal values left in its domain. Failing early shrinks the search tree dramatically.
- **Degree Heuristic:** Break MRV ties by choosing the variable involved in the largest number of constraints with currently unassigned neighbors (e.g., `SA` with 5 neighbors in Australia Map Coloring).

## 3. Value Ordering: Least Constraining Value (LCV)
Once a variable is chosen, **LCV** tries the value that rules out the *fewest* choices for neighboring unassigned variables (`order_domain_values`). Intuition: **fail-first on variables** (every variable must be assigned anyway), **succeed-first on values** (we only need one valid value!).

## 4. Common Mistakes
- Using MRV without domain reduction (forward checking or AC-3): if domains never shrink during search, MRV sees unchanged domain sizes! (Visible in `experiments/compare_csp_solvers.py` on 8-Queens.)
