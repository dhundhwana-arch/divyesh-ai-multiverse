# 03. Inference, Forward Checking, and Arc Consistency (AC-3)

> **Epistemic Scope:** Mackworth's AC-3 algorithm and Maintaining Arc Consistency (MAC) are *Established Knowledge* ([Mackworth, 1977](https://www.cs.ubc.ca/~mack/Publications/b2hd-AI77.html); [Dechter, 2003](https://shop.elsevier.com/books/constraint-processing/dechter/978-1-55860-890-0)).

## 1. Forward Checking (`code/propagation.py:forward_check`)
Whenever variable $X$ is assigned value $v$, Forward Checking inspects every unassigned binary neighbor $Y$ and deletes values from $D_Y$ incompatible with $X = v$. If any $D_Y$ becomes empty (**domain wipeout**), backtrack immediately.
- **Limitation:** Forward Checking looks only 1 hop ahead; it does not propagate reductions from $Y$ to $Y$'s neighbors $Z$.

## 2. Arc Consistency and Mackworth's AC-3 (`code/propagation.py:ac3`)
A directed arc $(X_i, X_j)$ is **arc-consistent** iff for every $x \in D_i$ there exists at least one $y \in D_j$ satisfying the binary constraint between $X_i$ and $X_j$.

**AC-3** maintains a queue of directed arcs: whenever revising $(X_i, X_j)$ removes a value from $D_i$, all neighbor arcs $(X_k, X_i)$ ($k \ne j$) are re-queued so reductions cascade across the entire constraint network.
- **Worked Example:** If $D_X = \{1\}$, $D_Y = \{1, 2\}$, $D_Z = \{1, 2\}$ with $X \ne Y$ and $Y \ne Z$: revising $(Y, X)$ reduces $D_Y \to \{2\}$; re-queuing $(Z, Y)$ then reduces $D_Z \to \{1\}$ automatically!
- **Complexity:** For $e$ binary constraints and max domain size $d$, each of the $2e$ directed arcs is re-queued at most $d$ times and revising takes $O(d^2)$, giving **$O(e \cdot d^3)$** worst-case time.

## 3. Inference Inside Backtracking (MAC)
Running AC-3 after every variable assignment (**Maintaining Arc Consistency**, `inference="ac3"` in `code/backtracking.py`) detects multi-hop contradictions immediately — solving our 9x9 Sudoku benchmark in **81 nodes and 0 backtracks**.
