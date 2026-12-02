# 05. Extensions, Limitations, and Game-Playing vs. General AI

## 1. Implemented vs. Conceptual Methods
- **Implemented & Tested in AI-006:** Minimax, depth-limited Minimax, Alpha-Beta pruning, deterministic move ordering, Transposition Table with bound flags, Iterative Deepening Alpha-Beta, and 3x3 Tic-Tac-Toe.
- **Conceptual Only (Not Implemented in AI-006):**
  - **Stochastic games** (dice/chance nodes): **Expectimax**, which backs up probability-weighted expected values at chance nodes.
  - **Imperfect-information games** (Poker, Bridge): belief-state reasoning and game-theoretic mixed strategies (Nash equilibria / Counterfactual Regret Minimization).
  - **Multiplayer non-zero-sum games:** vector utilities ($Max^n$) and coalition/cooperation dynamics.
  - **Monte Carlo Tree Search (MCTS):** selective asymmetric tree expansion guided by rollout simulations and UCB/UCT ([Browne et al., 2012](https://repository.essex.ac.uk/4117/)).

## 2. Game-Playing Agents vs. General-Purpose AI
An exact Tic-Tac-Toe agent plays optimal zero-sum moves inside a 9-square closed world, but it cannot transfer its rules, perceive open-ended environments, or handle real-world ambiguity. Game-playing search is a foundational algorithmic building block, not general intelligence.
