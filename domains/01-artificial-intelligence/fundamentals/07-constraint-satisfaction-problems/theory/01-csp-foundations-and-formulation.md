# 01. CSP Foundations: Variables, Domains, Constraints, Graphs & Optimization

> **Epistemic Scope:** Formal CSP definitions, constraint networks, and optimization distinctions are *Established Knowledge* ([Dechter, 2003](https://shop.elsevier.com/books/constraint-processing/dechter/978-1-55860-890-0); [Russell & Norvig, AIMA 4th ed.](https://aima.cs.berkeley.edu/)).

## 1. What a CSP Is and Why AI Uses It
In classical search (`AI-005`), states are opaque black boxes. A **Constraint Satisfaction Problem (CSP)** exposes the internal factored structure of a state as a set of **variables** with **domains** and explicit **constraints**. Exposing this structure lets general-purpose solvers prune millions of dead-end assignments before exploring them.

## 2. Formal Definition: Variables, Domains, and Constraints
A finite-domain CSP is a triple $\mathcal{P} = (X, D, C)$ where:
- $X = \{X_1, \dots, X_n\}$ is a finite set of variables.
- $D = \{D_1, \dots, D_n\}$ assigns each variable $X_i$ a non-empty finite domain $D_i$.
- $C = \{C_1, \dots, C_m\}$ is a set of constraints; each $C_j = (\text{scope}_j, \text{rel}_j)$ specifies allowed value tuples for variables in $\text{scope}_j$.

Implemented in `code/csp_model.py` (`CSP`, `Constraint`).

## 3. Unary, Binary, and Higher-Order Constraints
- **Unary (arity 1):** Restricts a single variable (e.g., `OS_Lab != Mon_AM` in `examples/exam_timetabling.py`). Eliminated upfront via **node consistency** (`enforce_unary_consistency`).
- **Binary (arity 2):** Relates two variables (e.g., `WA != NT` in `examples/map_coloring.py`).
- **Higher-order (arity $\ge 3$):** Relates 3+ variables simultaneously (e.g., `AllDifferent(X1..X9)` or `X + Y = Z`). Supported directly in `Constraint(scope=..., predicate=...)`.

## 4. Hard vs. Soft Constraints & Satisfaction vs. Optimization
- **Hard constraints** must all be satisfied for an assignment to be valid (`CSP.validate_solution`).
- **Soft constraints** express preferences or costs when violated (e.g., preferring morning classes over late afternoon).
- **Constraint Satisfaction (CSP)** asks for *any* assignment satisfying all hard constraints. **Constraint Optimization (COP)** minimizes/maximizes an objective over valid assignments.

## 5. Constraint Graph and Constraint Network
In a binary CSP, the **constraint graph** places variables as vertices and binary constraints as edges (`CSP.neighbors()`). In Australia Map Coloring, `SA` has degree 5 (highest connectivity), making it a critical hub.

## 6. Common Mistakes
- Forgetting to check empty domains before starting search.
- Encoding symmetric binary constraints only in one direction during arc consistency.
