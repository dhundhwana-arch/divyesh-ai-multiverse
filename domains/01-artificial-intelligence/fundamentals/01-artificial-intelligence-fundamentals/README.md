# AI-001: Artificial Intelligence Fundamentals

**Domain:** 01 — Artificial Intelligence & AI Agents  
**Subdomain:** AI Fundamentals  
**Status:** Implemented & Verified (Python 3.11+, zero external runtime dependencies)

## Learning Objectives

After completing this topic, you will be able to:
1. Define Artificial Intelligence accurately and distinguish Narrow AI, Machine Learning, Deep Learning, AI Agents, AGI, and ASI.
2. Trace the historical evolution of AI from Turing (1950) and Dartmouth (1956) to modern Transformers.
3. Implement and analyze seven foundational AI components in clean Python: rule-based inference, grid-world intelligent agents, uninformed search (BFS/DFS/UCS), A* heuristic search, CSP solving (MRV + forward checking), Bayesian expected-utility decision-making, and quantitative evaluation.
4. Apply mathematical formulations (state spaces, cost/heuristic functions, Bayes' theorem, expected utility, complexity) directly to code.
5. Evaluate AI systems responsibly using the [NIST AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf) dimensions.

## Topic Structure

```text
01-artificial-intelligence-fundamentals/
├── README.md                 # This guide
├── requirements.txt          # Zero external runtime dependencies
├── theory/                   # 7 detailed theory & math chapters (A–F + Math)
├── code/                     # 7 executable, typed, validated Python modules
├── projects/
│   └── ai_fundamentals_lab/  # Interactive CLI Concepts Explorer + JSON config
├── experiments/              # Reproducible 6x6 grid search benchmark
├── tests/                    # 8 unittest suites (unit, validation, edge, reproducibility)
└── resources/                # Verified authoritative references & learning path
```

## Code Walkthrough

1. `code/rule_based_system.py` — Forward-chaining production engine with priority conflict resolution and rule-firing trace (Smart Greenhouse Advisor).
2. `code/intelligent_agent.py` — Deterministic 2D `GridEnvironment` with `SimpleReflexCleaningAgent` and `ModelBasedCleaningAgent`.
3. `code/uninformed_search.py` — Graph-based `bfs_search`, `dfs_search`, and `ucs_search` with non-negative weight validation and frontier metrics.
4. `code/heuristic_search.py` — `a_star_search` with `g(n)`, `h(n)`, and `f(n)` step-by-step expansion trace plus Manhattan/Euclidean heuristics.
5. `code/constraint_satisfaction.py` — Backtracking CSP solver with Minimum Remaining Values (MRV) and forward checking (University Exam Scheduling).
6. `code/decision_under_uncertainty.py` — `bayes_update` and `choose_best_action` (Maximum Expected Utility for harvest weather planning).
7. `code/evaluation_framework.py` — Binary classification metrics (confusion matrix, accuracy, precision, recall, F1) and search benchmark aggregation.

## Running the Project & Experiments

From the repository root (`divyesh-ai-multiverse/`):

```bash
# Interactive CLI Explorer
python3 scripts/run_ai_001_lab.py

# Non-interactive full demo run (deterministic)
python3 scripts/run_ai_001_lab.py --demo all

# Run a single concept with a custom JSON config
python3 scripts/run_ai_001_lab.py --demo heuristic-search --config path/to/config.json

# Run the search algorithm comparison experiment
python3 domains/01-artificial-intelligence/fundamentals/01-artificial-intelligence-fundamentals/experiments/compare_search_algorithms.py
```

## Testing Instructions

Run all repository and AI-001 tests with a single command from the repository root:

```bash
python3 scripts/run_all_tests.py
```

## Troubleshooting

- **`ModuleNotFoundError`:** Always invoke commands from the repository root (`divyesh-ai-multiverse/`) using `python3 scripts/run_ai_001_lab.py` or `python3 scripts/run_all_tests.py`, which automatically configure `sys.path`.
- **Android Termux:** Extract or clone the repository inside native Termux storage (`~/projects/divyesh-ai-multiverse`), not `/sdcard/`, to avoid Android filesystem permission errors. Ensure Python 3.11+ is installed (`pkg install python`).

## Further Research Directions

- Extending deterministic search to stochastic Markov Decision Processes (MDPs).
- Studying adversarial search (Minimax and Alpha-Beta pruning) in **AI-002**.
- Exploring formal verification and neuro-symbolic integration for safety-critical domains.
