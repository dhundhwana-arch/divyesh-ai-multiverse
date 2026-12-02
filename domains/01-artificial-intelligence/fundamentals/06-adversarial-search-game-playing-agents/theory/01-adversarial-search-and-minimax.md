# 01. Adversarial Search, Zero-Sum Games, and Minimax

> **Epistemic Scope:** Game-tree formulation and Minimax backup are *Established Knowledge* ([Shannon, 1950](https://www.computerhistory.org/chess/doc-431614f453dde/); [Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. How Adversarial Search Differs from Single-Agent Search
In single-agent search (`AI-005`), the environment is passive: the agent picks every transition along a path to a goal. In **adversarial search** (`AI-006`), an opponent actively chooses moves that *oppose* your objective.

## 2. Two-Player, Deterministic, Zero-Sum, Perfect-Information Games
Formally specified in `code/game.py` (`ZeroSumGame`):
- **States** $S$ and **initial state** $s_0$
- **Players:** `MAX` (seeks highest utility) and `MIN` (seeks lowest utility; zero-sum means $\text{utility}_{\text{MIN}} = -\text{utility}_{\text{MAX}}$)
- **Legal actions** $A(s)$ and **deterministic transition model** $T(s, a) \rightarrow s'$
- **Terminal test** $\text{is\_terminal}(s)$ and **exact terminal utility** $U(s) \in \{-1.0, 0.0, +1.0\}$

## 3. Minimax Value Backup
$$\text{Minimax}(s) = \begin{cases} U(s) & \text{if } \text{is\_terminal}(s) \\ \max_{a \in A(s)} \text{Minimax}(T(s, a)) & \text{if } \text{player}(s) = \text{MAX} \\ \min_{a \in A(s)} \text{Minimax}(T(s, a)) & \text{if } \text{player}(s) = \text{MIN} \end{cases}$$

Implemented in `code/minimax.py`. On an empty 3x3 Tic-Tac-Toe board, full Minimax visits 549,946 nodes to prove the exact game-theoretic value is `0.0` (draw under optimal play).
