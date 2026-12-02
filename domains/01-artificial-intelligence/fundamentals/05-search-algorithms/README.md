# AI-005: Search Algorithms

**Domain:** 01 — Artificial Intelligence & AI Agents  
**Subdomain:** AI Fundamentals  
**Status:** IMPLEMENTED & TESTED (Python 3.11+, zero external runtime dependencies)

## Overview

Building conceptually beyond AI-001's introductory BFS, DFS, UCS, and A* graph routines (without duplicating or modifying AI-001), **AI-005** provides a reusable domain-independent `SearchProblem[S]` framework, two educational environments (`WeightedGridProblem` and `SlidingPuzzleProblem`), empirical heuristic validators, and six newly implemented search algorithms:
- **Depth-Limited Search (DLS)** & **Iterative Deepening DFS (IDDFS)**
- **Bidirectional BFS** (for reversible unit-cost spaces, with explicit assumption checks)
- **Greedy Best-First Search (GBFS)** & **Iterative Deepening A* (IDA*)**
- **Memory-Bounded Beam Search** (`beam_width` configurable)

## Run Commands

From the repository root (`divyesh-ai-multiverse/`):

```bash
# Run AI-005 Search Algorithms Lab (grid, puzzle, heuristic audits)
python3 scripts/run_ai_005_lab.py --mode all

# Run the reproducible multi-scenario comparison experiment
python3 domains/01-artificial-intelligence/fundamentals/05-search-algorithms/experiments/compare_advanced_search.py

# Run complete isolated repository test suite (Integrity + AI-001..AI-005)
python3 scripts/run_all_tests.py
```
