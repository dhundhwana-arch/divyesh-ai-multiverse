# DIVYESH AI MULTIVERSE

**Developer:** Divyesh Bambhaniya  
**GitHub Owner:** `dhundhwana-arch`  
**License:** MIT

**DIVYESH AI MULTIVERSE** is a long-term, open-source technology research and engineering repository spanning 20 foundational and frontier computing domains. Each topic combines verified theory, mathematical foundations, minimal-dependency executable Python code, reproducible experiments, automated tests, and practical projects.

> **Current Implementation Scope:** **AI-001 (Artificial Intelligence Fundamentals)**, **AI-002 (Symbolic AI)**, **AI-003 (Knowledge Representation)**, and **AI-004 (Expert Systems)** under Domain 01 are implemented and verified. See [`ROADMAP.md`](ROADMAP.md) for the complete 20-domain master inventory.

## Quickstart

- **Python 3.11 or newer** (`python3 --version`)
- **Zero external runtime dependencies** (Python standard library only — offline and Android Termux compatible).

```bash
cd divyesh-ai-multiverse

# Run Labs
python3 scripts/run_ai_001_lab.py --demo all
python3 scripts/run_ai_002_lab.py --mode all
python3 scripts/run_ai_003_lab.py --mode all
python3 scripts/run_ai_004_lab.py --mode all

# Run complete isolated test suite (Integrity + AI-001..AI-004)
python3 scripts/run_all_tests.py
```

## Implemented Topics (Domain 01 — AI Fundamentals)

1. **[AI-001: Artificial Intelligence Fundamentals](domains/01-artificial-intelligence/fundamentals/01-artificial-intelligence-fundamentals/README.md)** — Theory (A–F + Math), 7 core algorithms, Interactive AI Concepts Explorer CLI, and search benchmark.
2. **[AI-002: Symbolic AI](domains/01-artificial-intelligence/fundamentals/02-symbolic-ai/README.md)** — Theory (A–E), 8 symbolic reasoning modules, Symbolic AI Reasoning Laboratory CLI, and chaining benchmark.
3. **[AI-003: Knowledge Representation](domains/01-artificial-intelligence/fundamentals/03-knowledge-representation/README.md)** — Theory (6 lessons), ontology & cycle validation, frames, typed knowledge graph traversal, finite-domain FOL subset, JSON serialization, and Knowledge Representation Lab CLI.
4. **[AI-004: Expert Systems](domains/01-artificial-intelligence/fundamentals/04-expert-systems/README.md)** — Theory (6 lessons), production rule engine, forward/backward chaining, conflict resolution (`priority`, `specificity`, `recency`), consultation sessions, `WHY`/`HOW` explanations, KB validator, Expert Systems Lab CLI, and conflict resolution experiment.

## Documentation & Standards

- [`ROADMAP.md`](ROADMAP.md) — Complete 20-domain inventory and implementation status.
- [`docs/architecture/repository-architecture.md`](docs/architecture/repository-architecture.md) — Monorepo design and scaling rules.
- [`docs/research/evidence-and-epistemic-standards.md`](docs/research/evidence-and-epistemic-standards.md) — Source hierarchy and epistemic labeling.
- [`docs/standards/engineering-and-documentation-standards.md`](docs/standards/engineering-and-documentation-standards.md) — Code, testing, and documentation guidelines.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — Contribution guidelines.
