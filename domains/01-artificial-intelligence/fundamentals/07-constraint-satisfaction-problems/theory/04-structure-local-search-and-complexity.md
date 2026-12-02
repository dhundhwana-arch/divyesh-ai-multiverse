# 04. Tree-Structured CSPs, Local Search (Min-Conflicts), Complexity & Applications

> **Epistemic Scope:** Tree-structured CSP tractability ($O(nd^2)$), Min-Conflicts ([Minton et al., 1992](https://ntrs.nasa.gov/citations/19930006097)), and NP-completeness of general CSPs are *Established Knowledge*.

## 1. Tree-Structured CSPs
When the constraint graph has **no cycles** (a tree), a CSP can be solved in polynomial time **$O(n \cdot d^2)$** without backtracking:
1. Pick any root and topologically order variables from root to leaves.
2. Make arcs consistent backward from leaves to root (directed arc consistency).
3. Assign values forward from root to leaves — guaranteed never to backtrack!

## 2. Local Search and Min-Conflicts (`code/min_conflicts.py`)
Instead of extending partial assignments, **Min-Conflicts** ([Minton et al., 1992](https://ntrs.nasa.gov/citations/19930006097)) starts with a *complete* (possibly conflicted) assignment and iteratively repairs one conflicted variable by picking the value minimizing constraint violations.
- **Strength:** Solves huge instances like $N$-Queens ($N=10^6$) in nearly constant time!
- **Limitation:** **Incomplete** — cannot prove unsatisfiability and can stall in local minima (hence requires a `max_steps` bound).

## 3. Complexity and Worst-Case Limitations
General binary CSP is **NP-complete** (3-Coloring reduces directly to CSP). In the worst case, even with MRV, LCV, and AC-3, heavily coupled instances near the phase-transition threshold require exponential time $O(d^n)$.

## 4. Real-World Applications & Failure Cases
- **Applications:** Exam/course timetabling (`examples/exam_timetabling.py`), airline crew & shift scheduling, VLSI/FPGA placement, radio frequency assignment, software package dependency resolution.
- **Failure Cases:** Over-constrained specifications (zero solutions without relaxing soft constraints), hidden implicit constraints omitted during modeling, or combinatorial blowup when continuous/optimization objectives are forced into pure discrete CSPs.
