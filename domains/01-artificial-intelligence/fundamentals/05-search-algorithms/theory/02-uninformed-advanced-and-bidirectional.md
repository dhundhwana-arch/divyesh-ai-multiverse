# 02. Uninformed Search: Depth-Limited, Iterative Deepening, and Bidirectional Search

> **Epistemic Scope:** IDDFS asymptotic optimality ([Korf, 1985](https://academiccommons.columbia.edu/doi/10.7916/D8HQ46X1)) and Bidirectional Search ([Pohl, 1971](http://iiif.library.cmu.edu/file/Newell_box00093_fld06522_doc0001/Newell_box00093_fld06522_doc0001.pdf)) are *Established Knowledge*.

## 1. Depth-Limited Search (DLS)
Runs depth-first search up to a fixed `depth_limit` $\ell$ (`code/uninformed_advanced.py`). Crucially, DLS distinguishes:
- `"found"`: goal reached within depth $\ell$.
- `"cutoff"`: search hit $\ell$ without finding a goal (a deeper solution may still exist).
- `"failure"`: entire reachable space was exhausted within depth $\ell$ (no solution exists).

## 2. Iterative Deepening Depth-First Search (IDDFS)
Runs DLS repeatedly for $\ell = 0, 1, 2, \dots$ until a goal is found ([Korf, 1985](https://academiccommons.columbia.edu/doi/10.7916/D8HQ46X1)).
- **Completeness & Optimality:** Complete and optimal for unit step costs (like BFS).
- **Space Complexity:** $O(b \cdot d)$ — linear in depth, avoiding BFS's $O(b^d)$ memory blowup!
- **Time Overhead:** Re-expanding shallow levels adds only a small constant factor when branching factor $b \ge 2$.

## 3. Bidirectional BFS
Searches simultaneously forward from $s_0$ and backward from the explicit goal state $s_g$, reducing $O(b^d)$ to $O(b^{d/2})$ ([Pohl, 1971](http://iiif.library.cmu.edu/file/Newell_box00093_fld06522_doc0001/Newell_box00093_fld06522_doc0001.pdf)).
- **Documented Assumptions (`code/bidirectional_search.py`):** Requires a single explicit `goal_state`, reversible `predecessors()`, and unit step costs (`step_cost == 1.0`) for cost optimality.
