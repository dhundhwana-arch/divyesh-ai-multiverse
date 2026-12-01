# AI-003: Knowledge Representation

**Domain:** 01 — Artificial Intelligence & AI Agents  
**Subdomain:** AI Fundamentals  
**Status:** IMPLEMENTED & TESTED (Python 3.11+, zero external runtime dependencies)

## Overview

This topic implements a modular, offline-compatible **Knowledge Representation Lab** covering ontologies, frames with inherited default attributes, typed knowledge graphs, a clearly bounded finite-domain First-Order Logic (FOL) predicate subset, schema-validated JSON serialization, and explained query resolution.

> **Implementation Boundary:** This educational module implements closed-world taxonomy validation, frame inheritance, BFS graph traversal, and finite-domain predicate queries/Datalog rules. It does **not** implement general first-order resolution theorem proving or an OWL 2 Description Logic tableaux reasoner.

## Directory Structure

```text
03-knowledge-representation/
├── README.md
├── requirements.txt
├── theory/
│   ├── 01-what-is-knowledge-representation.md
│   ├── 02-semantic-networks-and-frames.md
│   ├── 03-ontologies-and-class-hierarchies.md
│   ├── 04-propositional-vs-first-order-logic.md
│   ├── 05-knowledge-graphs-and-traversal.md
│   └── 06-tradeoffs-examples-and-limitations.md
├── code/
│   ├── ontology.py          # Concepts, typed relations, DFS cycle detection, inheritance paths
│   ├── frames.py            # Frame instances, default inheritance, local overrides, provenance
│   ├── knowledge_graph.py   # Typed triples, domain/range checks, BFS shortest path & reachability
│   ├── predicate_logic.py   # Finite-domain FOL subset: predicates, ?vars, FORALL/EXISTS, Datalog rules
│   ├── serialization.py     # Schema-validated JSON import/export with idempotent round-trip
│   └── query_engine.py      # Human-readable explanations for entity, class, attribute & path queries
├── projects/
│   └── knowledge_representation_lab/
│       ├── cli.py
│       └── default_config.json
├── experiments/
│   └── compare_representation_queries.py
├── tests/
└── resources/
    └── references.md
```

## Run Commands

From the repository root (`divyesh-ai-multiverse/`):

```bash
# Run the complete AI-003 Knowledge Representation Lab
python3 scripts/run_ai_003_lab.py --mode all

# Run specific queries
python3 scripts/run_ai_003_lab.py --mode attribute --entity kr_explorer --attr explainable
python3 scripts/run_ai_003_lab.py --mode path --start kr_explorer --target gpu_cluster_01

# Run the representation query trade-off experiment
python3 domains/01-artificial-intelligence/fundamentals/03-knowledge-representation/experiments/compare_representation_queries.py

# Run all repository tests (Integrity + AI-001 + AI-002 + AI-003)
python3 scripts/run_all_tests.py
```
