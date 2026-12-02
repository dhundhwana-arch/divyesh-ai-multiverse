# 01. Search as Problem Solving & State Spaces vs. Search Trees

> **Epistemic Scope:** Formal search problem definitions and complexity properties are *Established Knowledge* ([Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. AI-001 vs. AI-005 Scope Boundary
- **Already implemented in AI-001 (`01-artificial-intelligence-fundamentals`):** BFS, DFS, Uniform-Cost Search, and A* on explicit string adjacency graphs.
- **Newly implemented in AI-005 (`05-search-algorithms`):** A domain-independent `SearchProblem[S]` abstraction (`code/problem.py`), two richer state-space environments (`WeightedGridProblem` and `SlidingPuzzleProblem`), heuristic verification tools (`code/heuristics.py`), and **six new search algorithms**: Depth-Limited Search (DLS), Iterative Deepening DFS (IDDFS), Bidirectional BFS, Greedy Best-First Search, IDA*, and Beam Search.

## 2. Formal Problem Formulation
A deterministic search problem consists of:
1. **Initial state** $s_0$
2. **Actions** $A(s)$ available in state $s$
3. **Transition model** $T(s, a) \rightarrow s'$
4. **Goal test** $\text{is\_goal}(s)$
5. **Path cost** $g(n) = \sum c(s_i, a_i, s_{i+1})$ with $c \ge 0$

## 3. State-Space Graphs vs. Search Trees
- The **state-space graph** contains each distinct world state once as a vertex (e.g., at most $9!/2 = 181,440$ reachable states for a solvable 8-puzzle).
- The **search tree** unwinds paths from $s_0$: without repeated-state or active-path cycle protection, even a tiny cyclic graph produces an infinite search tree.

## 4. Four Evaluation Criteria
- **Completeness:** Guaranteed to find a solution if one exists?
- **Optimality:** Guaranteed to find a lowest-cost solution?
- **Time Complexity:** Nodes expanded/generated as a function of branching factor $b$ and depth $d$.
- **Space Complexity:** Peak frontier / recursion stack size stored in memory.
