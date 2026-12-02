# AI-004: Expert Systems

**Domain:** 01 — Artificial Intelligence & AI Agents  
**Subdomain:** AI Fundamentals  
**Status:** IMPLEMENTED & TESTED (Python 3.11+, zero external runtime dependencies)

## Overview

This topic implements a complete, offline-compatible **Expert Systems Lab** using only the Python 3.11+ standard library. It separates a declarative IF–THEN rule base from a deterministic inference engine supporting forward chaining, backward chaining, three conflict-resolution strategies (`priority`, `specificity`, `recency`), interactive consultations, `WHY`/`HOW` explanations, and knowledge-base validation.

> **Educational Boundary:** The included troubleshooting domain is strictly technical and educational (not medical, legal, or financial advice). Heuristic confidence scores in `[0.0, 1.0]` are educational indicators, not calibrated Bayesian probabilities.

## Run Commands

From the repository root (`divyesh-ai-multiverse/`):

```bash
# Run all non-interactive demonstrations (forward, backward, simulated consultation, audit)
python3 scripts/run_ai_004_lab.py --mode all

# Run an interactive consultation (supports typing 'why' at any prompt)
python3 scripts/run_ai_004_lab.py --mode interactive

# Test different conflict resolution strategies
python3 scripts/run_ai_004_lab.py --mode forward --strategy specificity

# Run the conflict-resolution comparison experiment
python3 domains/01-artificial-intelligence/fundamentals/04-expert-systems/experiments/compare_conflict_resolution.py

# Run all repository tests (Integrity + AI-001 + AI-002 + AI-003 + AI-004)
python3 scripts/run_all_tests.py
```
