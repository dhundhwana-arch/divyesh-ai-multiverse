# 04. Iterative Deepening and Transposition Tables

## 1. Transposition Tables & Safe Cache Keys (`code/transposition.py`)
Different move orders often reach the exact same board position (a **transposition**). A **Transposition Table (TT)** caches evaluated subtrees keyed by `game.state_key(state) = (state, is_maximizing_turn)` — including side-to-move so identical boards with different active players never collide.

Because Alpha-Beta prunes branches, stored values carry explicit **bound flags**:
- `EXACT`: true minimax value inside $(\alpha, \beta)$.
- `LOWERBOUND`: value caused a $\beta$-cutoff (true value $\ge$ stored value).
- `UPPERBOUND`: failed to raise $\alpha$ (true value $\le$ stored value).

## 2. Iterative Deepening Alpha-Beta (`code/alpha_beta.py`)
`iterative_deepening_alpha_beta()` searches depths $1, 2, \dots, d_{\max}$ while reusing the shared `TranspositionTable` to try previously best moves first, improving cutoffs and providing an anytime best move if a time budget expires.
