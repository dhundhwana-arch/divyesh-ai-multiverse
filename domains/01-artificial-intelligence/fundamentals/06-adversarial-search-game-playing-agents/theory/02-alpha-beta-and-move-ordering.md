# 02. Alpha-Beta Pruning and Move Ordering

> **Epistemic Scope:** Alpha-Beta equivalence and $O(b^{d/2})$ optimal-ordering complexity are *Established Knowledge* ([Knuth & Moore, 1975](https://kodu.ut.ee/~ahto/eio/2011.07.11/ab.pdf)).

## 1. Alpha, Beta, and Cutoff Conditions
Alpha-Beta (`code/alpha_beta.py`) computes the **exact same backed-up value as Minimax** while skipping subtrees that cannot influence the final decision:
- **$\alpha$:** Best (highest) value MAX is already guaranteed along the path from the root.
- **$\beta$:** Best (lowest) value MIN is already guaranteed along the path from the root.
- **Cutoff condition:** Whenever $\alpha \ge \beta$, the remaining sibling moves at the current node are pruned immediately.

## 2. Why Move Ordering Matters
Move ordering **never changes the exact minimax value**, only how early cutoffs trigger:
- **Worst-case ordering:** No pruning occurs — complexity remains $O(b^d)$.
- **Optimal ordering:** Effective branching factor drops from $b$ to $\approx \sqrt{b}$ ($O(b^{d/2})$), roughly doubling searchable depth ([Knuth & Moore, 1975](https://kodu.ut.ee/~ahto/eio/2011.07.11/ab.pdf)).

In Tic-Tac-Toe (`code/tic_tac_toe.py`), ordering center and corners before edges (`center_corners_edges`) prunes dramatically more nodes than `reverse` or `natural` ordering.
