# C. Core AI Concepts

> **Epistemic Scope:** All concepts below are *Established Knowledge* foundational to computer science and AI ([Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. Intelligent Agents
An **agent** is any system that perceives its environment through sensors and acts upon that environment through actuators. Formally, an agent implements a mapping from percept sequences to actions. See `code/intelligent_agent.py`.

## 2. Environment and Observations
Environments are classified along key properties:
- **Fully vs. Partially Observable:** Does the agent see the complete state?
- **Deterministic vs. Stochastic:** Does an action uniquely determine the next state?
- **Static vs. Dynamic:** Can the environment change while the agent deliberates?
- **Discrete vs. Continuous:** Are states, time steps, and actions finite/countable or continuous?

## 3. Actions and Rewards
An **action** changes the environment state. A **reward** (or utility signal) is a numerical feedback value measuring immediate desirability of a state or transition (e.g., `+10` for cleaning dirt, `-1` per step, `-2` for bumping into an obstacle in `code/intelligent_agent.py`).

## 4. State and State Transitions
A **state** captures all information needed to describe the world at a given instant. A **transition model** $T(s, a) \rightarrow s'$ (or probability distribution $P(s' \mid s, a)$) specifies how action $a$ transforms state $s$ into successor state $s'$.

## 5. Search and Planning
**Search** systematically explores reachable states from an initial state to a goal state (implemented in `code/uninformed_search.py` and `code/heuristic_search.py`). **Planning** structures actions with preconditions and effects to synthesize multi-step goal-directed sequences.

## 6. Knowledge Representation
Knowledge representation encodes domain facts and relationships in a structured, machine-processable form — such as facts and IF-THEN production rules (`code/rule_based_system.py`), graphs, constraints (`code/constraint_satisfaction.py`), or probability distributions.

## 7. Reasoning and Decision-Making
- **Logical/Symbolic Reasoning:** Deriving new facts from existing facts and rules (forward chaining).
- **Decision-Theoretic Reasoning:** Choosing the action that maximizes expected utility when outcomes are uncertain (`code/decision_under_uncertainty.py`).

## 8. Learning from Data
Instead of hand-coding every transition or rule, learning systems adjust internal parameters from observed examples or interaction feedback to minimize a loss function or maximize expected return ([Sutton & Barto, 2018](http://incompleteideas.net/book/the-book-2nd.html)). *(Dedicated ML implementations begin in later roadmap topics.)*

## 9. Uncertainty
Real-world environments feature sensor noise, incomplete observability, and stochastic dynamics. Probability theory quantifies belief over hidden states, and Bayes' theorem updates beliefs as new evidence arrives ([Pearl, 1988](https://shop.elsevier.com/books/probabilistic-reasoning-in-intelligent-systems/pearl/978-0-08-051489-5)).

## 10. Optimization
Many AI tasks reduce to finding a decision, path, or parameter vector that minimizes a cost function or maximizes an objective subject to constraints.

## 11. Evaluation
An AI system is only as trustworthy as its evaluation. Evaluation measures both **effectiveness** (accuracy, precision, recall, F1, path optimality, constraint satisfaction) and **efficiency** (nodes expanded, memory/frontier size, runtime). See `code/evaluation_framework.py`.
