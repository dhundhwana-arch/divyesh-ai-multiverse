# 05. Algorithm Selection Guide and Common Failure Modes

## 1. Selecting the Right Algorithm

| Problem Profile | Recommended Algorithm | Why |
|---|---|---|
| Small/medium weighted graph, plenty of RAM | A* (`AI-001`) or UCS (`AI-001`) | Optimal with zero repeated-iteration overhead |
| Large state space, tight RAM, admissible heuristic | **IDA*** (`AI-005`) | Optimal in $O(d)$ linear memory |
| Large unit-cost reversible space, explicit single goal | **Bidirectional BFS** (`AI-005`) | Cuts $O(b^d)$ down to $O(b^{d/2})$ |
| Uninformed unit-cost space, unknown depth, tight RAM | **IDDFS** (`AI-005`) | Complete & hop-optimal in $O(bd)$ memory |
| Very large space where fast approximate path suffices | **Greedy Best-First** or **Beam Search** (`AI-005`) | Low latency / bounded $O(k)$ memory; accepts suboptimality |

## 2. Common Implementation Mistakes & Failure Modes
1. **Omitting cycle protection:** Causes infinite recursion in DLS/IDDFS/IDA* on cyclic grids.
2. **Using Bidirectional BFS on weighted graphs without care:** First meeting point is hop-optimal, not cost-optimal (`code/bidirectional_search.py` explicitly rejects weighted edges by default).
3. **Inadmissible heuristics:** Overestimating $h(n)$ breaks A*/IDA* optimality silently.
4. **Trusting `found=True` without path verification:** Bugs in parent pointers or path stitching can return illegal jumps; always verify with `validate_solution_path()`.
