# 03. Informed Search: Greedy Best-First Search and IDA*

> **Epistemic Scope:** IDA* ([Korf, 1985](https://academiccommons.columbia.edu/doi/10.7916/D8HQ46X1)) and heuristic search analysis ([Pearl, 1984](https://amturing.acm.org/bib/pearl_2658896.cfm); [Hart, Nilsson, & Raphael, 1968](https://dblp.org/rec/journals/tssc/HartNR68)) are *Established Knowledge*.

## 1. Greedy Best-First Search (GBFS)
Expands the frontier state with minimum $h(n)$, ignoring path cost $g(n)$ (`code/informed_advanced.py`).
- **Strength:** Often reaches a goal quickly with few expansions.
- **Weakness:** **Not optimal** — as demonstrated in `experiments/compare_advanced_search.py`, GBFS marches straight through a high-cost mud corridor (`cost = 9/cell`) because it looks closer in Manhattan distance, paying far more than the optimal detour.

## 2. Iterative Deepening A* (IDA*)
Introduced by Richard Korf ([Korf, 1985](https://academiccommons.columbia.edu/doi/10.7916/D8HQ46X1)), IDA* replaces IDDFS's depth cutoff with an **$f$-cost threshold** ($f(n) = g(n) + h(n)$):
1. Initialize `bound = h(start)`.
2. Run depth-first search pruning any branch where $f(n) > \text{bound}$, recording the smallest pruned $f$-value.
3. If goal is not found, update `bound` to that minimum exceeded $f$-value and repeat.

- **Guarantees:** Optimal with an admissible heuristic, while using only **$O(d)$ linear stack memory** (unlike A*'s $O(b^d)$ open/closed tables).
- **Trade-off:** On graphs with many distinct real-valued edge weights or high transposition overlap, IDA* re-expands states across iterations.
