# Mathematical Foundations for AI-001

Every formula below follows a four-part structure: (1) variable definitions, (2) intuition, (3) small numerical example, and (4) direct link to the Python implementation in `code/`.

---

## 1. State-Space Representation

$$\mathcal{P} = (S, s_0, A, T, G, c)$$

1. **Variables:** $S$ = set of valid states; $s_0 \in S$ = initial state; $A(s)$ = actions available in state $s$; $T(s, a) \rightarrow s'$ = transition function; $G \subseteq S$ = goal states; $c(s, a, s') \ge 0$ = step cost.
2. **Intuition:** Formalizes any problem as moving between discrete configurations until reaching a goal.
3. **Numerical Example:** In a $3 \times 3$ grid, $s_0 = (0, 0)$, action $\text{RIGHT}$ gives $T((0,0), \text{RIGHT}) = (0, 1)$ with step cost $c = 1$.
4. **Python Link:** `GridEnvironment` in `code/intelligent_agent.py` and `WeightedGraph` in `code/uninformed_search.py`.

---

## 2. Search Trees and Branching Factor

$$N_{\text{nodes}} \le 1 + b + b^2 + \dots + b^d = \frac{b^{d+1} - 1}{b - 1} = O(b^d)$$

1. **Variables:** $b$ = branching factor (average actions per state); $d$ = depth of the shallowest goal node.
2. **Intuition:** Without pruning or heuristics, the number of reachable paths grows exponentially with depth.
3. **Numerical Example:** If $b = 3$ and $d = 4$, the tree has up to $(3^5 - 1)/2 = 121$ nodes.
4. **Python Link:** Frontier tracking (`peak_frontier_size`, `nodes_expanded`) in `code/uninformed_search.py`.

---

## 3. Path Cost Function $g(n)$

$$g(n) = \sum_{i=0}^{k-1} c(s_i, a_i, s_{i+1})$$

1. **Variables:** $n$ = node representing state $s_k$; $c(s_i, a_i, s_{i+1}) \ge 0$ = non-negative edge cost from $s_i$ to $s_{i+1}$.
2. **Intuition:** Measures the exact cumulative cost paid so far along the path from the start state to node $n$.
3. **Numerical Example:** Path $\text{Hub} \xrightarrow{5} \text{East} \xrightarrow{1} \text{Midtown} \xrightarrow{2} \text{Goal}$ has $g(\text{Goal}) = 5 + 1 + 2 = 8.0$.
4. **Python Link:** `ucs_search()` in `code/uninformed_search.py` and `g_score` in `code/heuristic_search.py`.

---

## 4. Heuristic Function $h(n)$ and A* Evaluation $f(n)$

$$f(n) = g(n) + h(n), \quad \text{admissible if } 0 \le h(n) \le h^*(n)$$

For a 4-directional unit-cost 2D grid, the Manhattan distance heuristic is:

$$h_{\text{Manhattan}}((r_1, c_1), (r_2, c_2)) = |r_1 - r_2| + |c_1 - c_2|$$

1. **Variables:** $g(n)$ = exact cost so far; $h(n)$ = estimated remaining cost to goal; $h^*(n)$ = true minimum remaining cost; $f(n)$ = estimated total path cost through $n$.
2. **Intuition:** By never overestimating remaining distance, an admissible heuristic guides A* toward the goal without discarding the true optimal path ([Hart, Nilsson, & Raphael, 1968](https://dblp.org/rec/journals/tssc/HartNR68)).
3. **Numerical Example:** From $(0, 0)$ to $(5, 5)$, $h_{\text{Manhattan}} = |0 - 5| + |0 - 5| = 10$. If $g = 2$ at $(1, 1)$ and $h = 8$, then $f = 2 + 8 = 10$.
4. **Python Link:** `a_star_search()` and `manhattan_distance()` in `code/heuristic_search.py`.

---

## 5. Basic Probability and Bayes' Theorem

$$P(s \mid e) = \frac{P(e \mid s) P(s)}{\sum_{s' \in S} P(e \mid s') P(s')}$$

1. **Variables:** $P(s)$ = prior probability of world state $s$; $P(e \mid s)$ = likelihood of observing evidence $e$ if state is $s$; $P(s \mid e)$ = posterior probability after observing $e$.
2. **Intuition:** Combines baseline belief with how strongly new sensor evidence supports each state, normalized so posterior probabilities sum to $1$.
3. **Numerical Example:** With $P(\text{rain}) = 0.30$, $P(\text{clear}) = 0.70$, $P(\text{alert} \mid \text{rain}) = 0.85$, $P(\text{alert} \mid \text{clear}) = 0.15$:
   $$P(\text{alert}) = 0.30(0.85) + 0.70(0.15) = 0.255 + 0.105 = 0.360$$
   $$P(\text{rain} \mid \text{alert}) = \frac{0.255}{0.360} \approx 0.7083, \quad P(\text{clear} \mid \text{alert}) = \frac{0.105}{0.360} \approx 0.2917$$
4. **Python Link:** `bayes_update()` in `code/decision_under_uncertainty.py`.

---

## 6. Expected Utility and Maximum Expected Utility (MEU)

$$EU(a \mid e) = \sum_{s \in S} P(s \mid e) \, U(a, s), \qquad a^* = \arg\max_{a \in A} EU(a \mid e)$$

1. **Variables:** $a \in A$ = candidate action; $U(a, s)$ = numerical utility of taking action $a$ when true state is $s$; $a^*$ = rational optimal action.
2. **Intuition:** Weights every possible outcome's payoff by how likely that outcome is, balancing high rewards against downside risk.
3. **Numerical Example:** Using the posteriors above ($0.7083$ rain, $0.2917$ clear):
   - $EU(\text{cover\_crops}) = 0.7083(80) + 0.2917(65) \approx 75.63$
   - $EU(\text{leave\_uncovered}) = 0.7083(-40) + 0.2917(100) \approx 0.83$
   - Therefore $a^* = \text{cover\_crops}$.
4. **Python Link:** `choose_best_action()` in `code/decision_under_uncertainty.py`.

---

## 7. Constraint Satisfaction Formulation

$$\text{CSP} = (X, D, C), \quad X = \{X_1, \dots, X_n\}, \quad D = \{D_1, \dots, D_n\}, \quad C = \{C_1, \dots, C_m\}$$

1. **Variables:** $X_i$ = decision variable; $D_i$ = finite set of allowed values for $X_i$; $C_j = (\text{scope}_j, \text{rel}_j)$ = constraint restricting valid value combinations.
2. **Intuition:** Finds an assignment $\{X_1 = v_1, \dots, X_n = v_n\}$ with $v_i \in D_i$ such that every constraint predicate evaluates to `True`.
3. **Numerical Example:** 4 exams with 3 time slots have $3^4 = 81$ total assignments; binary inequality constraints (`Algorithms != AI_Fundamentals`, etc.) prune invalid combinations immediately via forward checking.
4. **Python Link:** `CSPProblem`, `BinaryConstraint`, and `solve_csp()` in `code/constraint_satisfaction.py`.

---

## 8. Algorithmic Complexity Summary

| Algorithm | Time Complexity | Space Complexity | Optimal? | Python Implementation |
|---|---|---|---|---|
| Forward-Chaining Rules | $O(I \cdot R \cdot C)$ | $O(F + R)$ | N/A (policy) | `code/rule_based_system.py` |
| BFS | $O(V + E)$ | $O(V)$ | Unit costs only | `code/uninformed_search.py` |
| DFS (Graph) | $O(V + E)$ | $O(V)$ | No | `code/uninformed_search.py` |
| UCS (Dijkstra) | $O((V + E)\log V)$ | $O(V)$ | Yes ($c \ge 0$) | `code/uninformed_search.py` |
| A* Search | $O((V + E)\log V)$ (consistent $h$) | $O(V)$ | Yes (admissible $h$) | `code/heuristic_search.py` |
| CSP Backtracking + MRV | $O(d^n)$ worst case | $O(n \cdot d)$ | Satisficing | `code/constraint_satisfaction.py` |
| Bayes Update + MEU | $O(A \cdot S)$ | $O(A + S)$ | Yes (given model) | `code/decision_under_uncertainty.py` |
| Classification Evaluation | $O(N)$ | $O(1)$ | Exact metrics | `code/evaluation_framework.py` |
