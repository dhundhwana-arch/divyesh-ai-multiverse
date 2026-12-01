# D. AI Problem-Solving Approaches

Different problems call for different AI paradigms. Choosing the right paradigm is a core engineering skill.

| Approach | Core Mechanism | Best Suited For | Main Limitation | AI-001 Module |
|---|---|---|---|---|
| **Rule-Based Systems** | Explicit IF-THEN rules over working memory | Transparent policies, safety interlocks, small domain logic | Hard to scale; brittle outside written rules | `code/rule_based_system.py` |
| **Uninformed Search** | Systematic graph traversal (BFS, DFS, UCS) without domain hints | Small/medium exact state graphs where no heuristic exists | Exponential blowup on large state spaces | `code/uninformed_search.py` |
| **Heuristic Search** | Informed traversal (A*) using $f(n)=g(n)+h(n)$ | Shortest-path routing, puzzles, navigation with admissible $h(n)$ | Requires designing an admissible heuristic; memory-intensive | `code/heuristic_search.py` |
| **Constraint Satisfaction (CSP)** | Variables, domains, and constraint propagation (MRV + forward checking) | Timetabling, exam scheduling, resource allocation, map coloring | Worst-case NP-complete ($O(d^n)$) | `code/constraint_satisfaction.py` |
| **Planning** | Action schemas with preconditions and effects | Multi-step robotics, logistics, automated workflows | Modeling complex continuous worlds is difficult | Conceptual foundation in `code/intelligent_agent.py` |
| **Probabilistic Reasoning** | Bayes' theorem and Expected Utility maximization | Noisy sensors, weather/forecast decisions, risk management | Requires calibrated priors and likelihoods | `code/decision_under_uncertainty.py` |
| **Optimization-Based** | Objective minimization/maximization (linear, convex, gradient, metaheuristics) | Resource allocation, parameter fitting, trajectory optimization | Local optima in non-convex landscapes | Demonstrated via cost/utility optimization |
| **Learning-Based** | Inducing models from datasets or interaction rewards | Perception (vision, speech, NLP) where rules cannot be hand-coded | Data-hungry, opaque, vulnerable to distribution shift | Planned for future ML topics |

## Key Engineering Principle
Do not default to a heavy neural network when an exact search algorithm, CSP solver, or rule engine solves the problem deterministically, transparently, and at a fraction of the compute cost.
