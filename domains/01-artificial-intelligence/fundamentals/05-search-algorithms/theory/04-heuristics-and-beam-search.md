# 04. Heuristic Design, Validation, and Memory-Bounded Beam Search

## 1. Admissibility, Consistency, and Dominance
- **Admissible:** $0 \le h(s) \le h^*(s)$ for every state $s$ (never overestimates true optimal remaining cost). Required for A* and IDA* optimality.
- **Consistent (Monotonic):** $h(u) \le c(u, v) + h(v)$ for every transition $(u, v)$. Implies admissibility and guarantees $f$-values are non-decreasing along any path.
- **Dominance:** Given two admissible heuristics $h_1, h_2$, $h_2$ **dominates** $h_1$ if $h_2(s) \ge h_1(s)$ everywhere (strictly greater on at least one state). On the 8-puzzle, Manhattan distance dominates Misplaced Tiles and expands strictly fewer nodes.

`code/heuristics.py` empirically audits admissibility and consistency on finite reversible spaces using exact reverse-Dijkstra goal distances $h^*(s)$.

## 2. Beam Search and Memory-Bounded Trade-Offs
**Beam Search** (`code/beam_search.py`) keeps only the best $k$ (`beam_width`) states at each depth layer:
- **Space Complexity:** Strictly bounded by $O(k)$ active frontier states per level.
- **Sacrificed Guarantees:** Because pruned states are discarded permanently, Beam Search is **neither complete nor optimal** when $k$ is too small — it can discard the only path leading around an obstacle or a cheap detour.
