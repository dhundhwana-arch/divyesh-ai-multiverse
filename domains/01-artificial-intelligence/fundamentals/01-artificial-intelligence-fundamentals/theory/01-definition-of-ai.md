# A. Definition of Artificial Intelligence

> **Epistemic Scope:** Definitions of AI, Machine Learning, Deep Learning, and Narrow AI reflect *Established Knowledge* ([Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)). Claims regarding AGI and ASI timelines are *Speculation About Future Technology*.

## 1. What Artificial Intelligence Means

Artificial Intelligence (AI) is the branch of computer science concerned with designing and analyzing computational systems — called **intelligent agents** — that perceive an environment, represent knowledge or uncertainty, and select actions to achieve defined goals ([Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

Historically, AI has been framed along four dimensions:
1. **Thinking humanly** (cognitive modeling).
2. **Acting humanly** (behavioral tests such as [Turing's 1950 Imitation Game](https://academic.oup.com/mind/article/LIX/236/433/986238)).
3. **Thinking rationally** (formal logic and inference).
4. **Acting rationally** (maximizing expected performance or utility given available observations and computational bounds — the dominant modern engineering paradigm).

## 2. Problems AI Attempts to Solve

AI targets problems where writing a fixed, step-by-step recipe is infeasible or brittle because the state space is large, inputs are noisy, or rules interact in complex ways:
- **Search and pathfinding** across huge state graphs (e.g., routing, logistics).
- **Constraint satisfaction and scheduling** under competing requirements.
- **Reasoning under uncertainty** when sensors or forecasts are imperfect.
- **Perception and pattern recognition** in images, audio, and text.
- **Sequential decision-making** where actions affect future states and rewards.

## 3. How AI Differs from Ordinary Software

| Dimension | Ordinary Deterministic Software | Artificial Intelligence System |
|---|---|---|
| Behavior specification | Explicit step-by-step instructions written by a programmer | Goal, objective function, constraints, knowledge base, or training objective |
| Handling unseen inputs | Fails or hits fallback branch if a case was not coded | Searches, infers, or generalizes statistically over novel states |
| Output certainty | Typically exact and predictable | May be approximate, probabilistic, or heuristic-guided |
| Evaluation | Pass/fail functional correctness | Optimality, accuracy, calibration, robustness, latency, and safety |

## 4. Relationship Between AI, Machine Learning, Deep Learning, and AI Agents

```text
Artificial Intelligence (broadest field: search, logic, CSPs, probability, planning, learning)
 └── Machine Learning (systems that improve performance from data)
      └── Deep Learning (multi-layer neural networks learning hierarchical representations)

AI Agents (architectural paradigm: perception -> reasoning/learning -> action loop in an environment;
           may use symbolic rules, search, ML, deep learning, or hybrids)
```

- **AI** includes non-learning methods (such as A* search, rule engines, and CSP solvers — all implemented in `AI-001`).
- **Machine Learning (ML)** is a subset of AI focused on statistical induction from data (planned for future topics, not implemented in `AI-001`).
- **Deep Learning (DL)** is a subset of ML using multi-layer neural networks trained via backpropagation ([Rumelhart, Hinton, & Williams, 1986](https://www.cs.toronto.edu/~hinton/backprop.html)).
- **AI Agents** combine perception, state tracking, and action selection inside an environment loop.

## 5. Narrow AI, AGI, and ASI

| Category | Definition | Current Status | Key Limitations |
|---|---|---|---|
| **Narrow AI (Weak AI)** | Systems designed for a bounded task or domain (search, scheduling, translation, image classification). | **Established & deployed** worldwide. | Brittle outside training or model assumptions; lacks general common sense. |
| **Artificial General Intelligence (AGI)** | Hypothetical system matching or exceeding human-level flexibility across virtually all cognitive tasks. | **Open research question / Speculation.** No verified AGI exists today. | Lacks a universally agreed benchmark, reliable causal reasoning, and continual learning. |
| **Artificial Superintelligence (ASI)** | Hypothetical intelligence vastly exceeding human cognitive capabilities across every domain. | **Pure speculation.** | No empirical basis or validated engineering path exists. |

## 6. What AI Can and Cannot Reliably Do

**What AI can reliably do today:**
- Solve well-formulated search, routing, and constraint problems optimally or near-optimally.
- Compute exact Bayesian updates and expected-utility decisions for small, well-specified models.
- Recognize statistical patterns in large, clean datasets within the training distribution.

**What AI cannot reliably do today:**
- Guarantee correctness under distribution shift or adversarial inputs without formal verification.
- Possess genuine human consciousness, moral agency, or lived common sense.
- Replace human accountability in high-stakes legal, medical, or safety-critical decisions ([NIST AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf)).
