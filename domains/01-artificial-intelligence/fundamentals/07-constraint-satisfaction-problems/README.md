# AI-007: Constraint Satisfaction Problems (CSPs)

**Domain:** 01 — Artificial Intelligence & AI Agents  
**Subdomain:** AI Fundamentals  
**Status:** IMPLEMENTED & TESTED (Python 3.11.2+, zero external runtime dependencies, Android Termux compatible)

## Overview

A complete, modular **Constraint Satisfaction Problems (CSPs)** module covering formal CSP modeling (unary, binary, and higher-order constraints), Backtracking search, **MRV**, **Degree**, and **LCV** heuristics, **Forward Checking**, Mackworth's **AC-3** arc consistency, **Min-Conflicts** local search, three runnable practical projects (**Map Coloring**, **9x9 Sudoku**, **Exam Timetabling**), exercises with explained solutions, and a reproducible 5+ configuration benchmark experiment.

## File Map

```text
07-constraint-satisfaction-problems/
├── README.md
├── requirements.txt
├── theory/
│   ├── 01-csp-foundations-and-formulation.md
│   ├── 02-backtracking-and-ordering-heuristics.md
│   ├── 03-inference-forward-checking-and-ac3.md
│   └── 04-structure-local-search-and-complexity.md
├── code/
│   ├── csp_model.py        # CSP, unary/binary/n-ary Constraints, validation, SearchStats
│   ├── heuristics.py       # MRV, Degree, MRV+Degree, LCV
│   ├── propagation.py      # Node consistency, Forward Checking, AC-3
│   ├── backtracking.py     # Configurable Backtracking & MAC solver
│   └── min_conflicts.py    # Bounded seeded Min-Conflicts local search
├── examples/
│   ├── map_coloring.py     # Australia Map Coloring (3-color & unsatisfiable 2-color)
│   ├── sudoku_csp.py       # 9x9 Sudoku CSP solved in 0 backtracks via AC-3 + MRV
│   └── exam_timetabling.py # University Exam Timetabling (unary + conflicts + rooms)
├── projects/csp_lab/cli.py # Unified CLI Lab
├── experiments/compare_csp_solvers.py
├── exercises/csp_exercises.md
├── solutions/csp_solutions.md
├── tests/
└── resources/references.md
```

## Run Commands

From the repository root (`divyesh-ai-multiverse/`):

```bash
# Run unified CSP Lab CLI
python3 scripts/run_ai_007_lab.py --mode all

# Run individual practical projects
python3 domains/01-artificial-intelligence/fundamentals/07-constraint-satisfaction-problems/examples/map_coloring.py
python3 domains/01-artificial-intelligence/fundamentals/07-constraint-satisfaction-problems/examples/sudoku_csp.py
python3 domains/01-artificial-intelligence/fundamentals/07-constraint-satisfaction-problems/examples/exam_timetabling.py

# Run 5+ configuration solver comparison experiment
python3 domains/01-artificial-intelligence/fundamentals/07-constraint-satisfaction-problems/experiments/compare_csp_solvers.py

# Run complete repository test suite (Integrity + AI-001..AI-007)
python3 scripts/run_all_tests.py
```
