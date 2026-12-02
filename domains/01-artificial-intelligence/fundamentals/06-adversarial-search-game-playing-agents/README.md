# AI-006: Adversarial Search & Game-Playing Agents

**Domain:** 01 — Artificial Intelligence & AI Agents  
**Subdomain:** AI Fundamentals  
**Status:** IMPLEMENTED & TESTED (Python 3.11+, zero external runtime dependencies)

## Overview

Implements a reusable zero-sum adversarial search framework (`ZeroSumGame`) with 3x3 Tic-Tac-Toe, exact and depth-limited **Minimax**, **Alpha-Beta pruning**, deterministic **move ordering**, a bound-aware **Transposition Table**, and **Iterative Deepening Alpha-Beta**.

## Run Commands

From the repository root (`divyesh-ai-multiverse/`):

```bash
# Run AI-006 Game Playing Lab (Minimax vs Alpha-Beta, ordering, depth limits)
python3 scripts/run_ai_006_lab.py --mode all

# Run the reproducible adversarial search comparison experiment
python3 domains/01-artificial-intelligence/fundamentals/06-adversarial-search-game-playing-agents/experiments/compare_adversarial_search.py

# Run complete isolated repository test suite (Integrity + AI-001..AI-006)
python3 scripts/run_all_tests.py
```
