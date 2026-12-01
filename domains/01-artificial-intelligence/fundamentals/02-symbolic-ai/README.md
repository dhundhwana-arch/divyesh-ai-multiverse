# AI-002: Symbolic AI

**Domain:** 01 — Artificial Intelligence & AI Agents  
**Subdomain:** AI Fundamentals  
**Status:** IMPLEMENTED & TESTED (Python 3.11+, zero external runtime dependencies)

## Overview

This module builds a complete, deterministic, glass-box **Symbolic AI** engine from scratch using only the Python 3.11+ standard library. It demonstrates how explicit symbols, propositional logic, knowledge bases, forward/backward chaining, contradiction auditing, and proof-tree explanations work — without using Machine Learning or external LLM APIs.

## Directory Structure

```text
02-symbolic-ai/
├── README.md
├── requirements.txt
├── theory/
│   ├── 01-symbolic-ai-fundamentals.md
│   ├── 02-logic-and-representation.md
│   ├── 03-inference-and-chaining.md
│   ├── 04-knowledge-engineering.md
│   └── 05-practical-applications.md
├── code/
│   ├── symbolic_expression.py      # Immutable AST + recursive-descent parser
│   ├── propositional_logic.py      # Evaluator, truth tables, SAT, equivalence, entailment
│   ├── knowledge_base.py           # Signed facts, Horn rules, sentences, JSON loader
│   ├── inference_trace.py          # Chronological trace + WHY proof-tree builder
│   ├── forward_chaining.py         # Data-driven Modus Ponens engine
│   ├── backward_chaining.py        # Goal-driven recursive engine with cycle detection
│   ├── contradiction_detector.py   # Direct/derived contradictions, rule conflicts, cycles
│   └── symbolic_evaluation.py      # Query accuracy & chaining efficiency benchmarks
├── projects/
│   └── symbolic_ai_lab/            # Interactive University Prerequisite Expert System CLI
├── experiments/
│   └── compare_chaining_strategies.py
├── tests/
└── resources/
    └── references.md
```

## Running the Symbolic AI Reasoning Laboratory

From the repository root (`divyesh-ai-multiverse/`):

```bash
# Interactive expert system CLI
python3 scripts/run_ai_002_lab.py

# Non-interactive full run (forward, backward, consistency audit, evaluation)
python3 scripts/run_ai_002_lab.py --mode all

# Query a specific goal or inject a contradictory fact to test auditing
python3 scripts/run_ai_002_lab.py --mode backward --query eligible_for_capstone
python3 scripts/run_ai_002_lab.py --mode audit --add-fact academic_probation=true

# Run the Forward vs. Backward Chaining benchmark experiment
python3 domains/01-artificial-intelligence/fundamentals/02-symbolic-ai/experiments/compare_chaining_strategies.py
```

## Running Tests

```bash
python3 scripts/run_all_tests.py
```
