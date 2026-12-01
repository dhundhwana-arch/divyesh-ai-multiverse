# DIVYESH AI MULTIVERSE

**Developer:** Divyesh Bambhaniya  
**GitHub Owner:** `dhundhwana-arch`  
**License:** MIT

**DIVYESH AI MULTIVERSE** is a long-term, open-source technology research and engineering repository spanning 20 foundational and frontier computing domains. Each topic combines verified theory, mathematical foundations, minimal-dependency executable Python code, reproducible experiments, automated tests, and practical projects.

> **Current Implementation Scope:** **AI-001 (Artificial Intelligence Fundamentals)** and **AI-002 (Symbolic AI)** under Domain 01 are implemented and verified. See [`ROADMAP.md`](ROADMAP.md) for the complete 20-domain master inventory.

## Quickstart

### Requirements
- **Python 3.11 or newer** (`python3 --version`)
- **Zero external runtime dependencies** (uses Python standard library only — runs offline on Linux, macOS, Windows, and Android Termux without API keys or GPUs).

### Installation & Environment Setup

```bash
cd divyesh-ai-multiverse
python3 --version  # Python 3.11+ required
```

### Single-Command Launchers & Tests

```bash
# Run AI-001 Interactive AI Concepts Explorer
python3 scripts/run_ai_001_lab.py
python3 scripts/run_ai_001_lab.py --demo all

# Run AI-002 Symbolic AI Reasoning Laboratory
python3 scripts/run_ai_002_lab.py
python3 scripts/run_ai_002_lab.py --mode all

# Run the complete repository test suite (Repository Integrity + AI-001 + AI-002)
python3 scripts/run_all_tests.py
```

## Implemented Topics (Domain 01 — AI Fundamentals)

1. **[AI-001: Artificial Intelligence Fundamentals](domains/01-artificial-intelligence/fundamentals/01-artificial-intelligence-fundamentals/README.md)** — Theory (A–F + Math), 7 core algorithms, Interactive AI Concepts Explorer CLI, and 6x6 grid search experiment.
2. **[AI-002: Symbolic AI](domains/01-artificial-intelligence/fundamentals/02-symbolic-ai/README.md)** — Theory (A–E), 8 symbolic reasoning modules (expression parser, propositional logic evaluator, KB, forward/backward chaining, contradiction/cycle detector, trace/explanation builder, evaluation framework), Symbolic AI Reasoning Laboratory CLI, and chaining comparison experiment.

## Documentation & Standards

- [`ROADMAP.md`](ROADMAP.md) — Complete 20-domain inventory and implementation status.
- [`docs/architecture/repository-architecture.md`](docs/architecture/repository-architecture.md) — Monorepo design and scaling rules.
- [`docs/research/evidence-and-epistemic-standards.md`](docs/research/evidence-and-epistemic-standards.md) — Source hierarchy and epistemic labeling.
- [`docs/standards/engineering-and-documentation-standards.md`](docs/standards/engineering-and-documentation-standards.md) — Code, testing, and documentation guidelines.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — Contribution guidelines.
