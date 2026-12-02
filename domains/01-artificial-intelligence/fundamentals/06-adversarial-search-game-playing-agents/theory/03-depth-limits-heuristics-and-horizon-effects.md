# 03. Depth-Limited Search, Evaluation Functions, and Horizon Effects

## 1. Exact Terminal Utility vs. Heuristic Leaf Evaluation
For games larger than Tic-Tac-Toe (such as Chess or Go), searching to terminal leaves is intractable. **Depth-limited search** stops at `max_depth` and calls a **heuristic evaluation function** $E(s)$ (`ZeroSumGame.evaluate_heuristic`).
- In `code/tic_tac_toe.py`, heuristic scores are strictly bounded in `[-0.9, +0.9]` so a heuristic guess never equals or overrides an exact terminal win/loss (`+1.0` / `-1.0`).

## 2. Evaluation Design Pitfalls & the Horizon Effect
- **Horizon Effect:** A depth-limited agent cannot see a forced loss or tactical capture occurring just beyond `max_depth`, so it may make delaying moves that push disaster past its search horizon without actually preventing it.
- **Mitigations (conceptual):** Quiescence search (extending tactical/unstable positions) and iterative deepening.
