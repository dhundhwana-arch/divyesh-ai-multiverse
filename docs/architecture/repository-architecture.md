# Repository Architecture

**DIVYESH AI MULTIVERSE** is organized as a modular monorepo designed to scale across 20 technology domains without coupling unrelated topics or bloating dependencies.

## Design Goals

1. **Domain Isolation:** Each domain lives under `domains/<nn>-<domain-slug>/` and contains isolated topic packages with their own theory, code, projects, experiments, tests, and dependency files.
2. **Zero-Friction Local Execution:** Core educational topics use Python 3.11+ standard library modules by default, ensuring compatibility across Linux, macOS, Windows, and Android Termux without cloud accounts or GPUs.
3. **Shared Utilities Without Hidden Magic:** Only generic, well-tested helpers (such as input validation and CLI formatting) live in `shared/python/`. Algorithmic logic remains self-contained inside each topic's `code/` directory so learners can read a single file to understand an algorithm completely.
4. **Uniform Verification:** A single root test runner (`scripts/run_all_tests.py`) discovers and runs both repository-level integrity tests and topic-level unit tests.

## Directory Layout

```text
divyesh-ai-multiverse/
├── README.md                          # Project overview, setup, and quickstart
├── ROADMAP.md                         # 20-domain master inventory and status
├── CONTRIBUTING.md                    # Contribution and review guidelines
├── LICENSE                            # MIT License
├── pyproject.toml                     # Python 3.11+ project metadata
├── requirements/                      # Topic-level dependency manifests
├── docs/
│   ├── architecture/                  # Repository structure and design decisions
│   ├── research/                      # Epistemic and citation standards
│   └── standards/                     # Coding, testing, and documentation rules
├── domains/
│   └── 01-artificial-intelligence/    # Domain 01 (active)
│       └── fundamentals/
│           └── 01-artificial-intelligence-fundamentals/  # Topic AI-001
├── shared/
│   └── python/                        # Shared validation and CLI formatting helpers
├── scripts/                           # Single-command launchers for labs and tests
├── tests/                             # Cross-repository structural integrity tests
└── .github/workflows/                 # Continuous integration workflow
```

## Scaling to Future Topics

When **AI-002** or Domain 02 is started, a new topic folder is added under its corresponding domain and subdomain without altering existing topic modules. Shared utilities in `shared/python/` remain backward-compatible.
