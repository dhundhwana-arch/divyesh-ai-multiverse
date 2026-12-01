# Contributing to DIVYESH AI MULTIVERSE

Thank you for your interest in contributing to **DIVYESH AI MULTIVERSE**. This repository is a long-term engineering and research project focused on technical rigor, reproducibility, and clear beginner-accessible explanations.

## Contribution Principles

1. **No Placeholders or Mockups:** Every file must serve a real purpose. Do not commit empty folders, stub algorithms, hardcoded answers disguised as computation, or fake API keys.
2. **Evidence & Source Discipline:** Every historical or technical claim must be grounded in authoritative sources (peer-reviewed papers, university textbooks, or official standards). Clearly separate established knowledge from current research, open questions, and speculation.
3. **Minimal Dependencies & Portability:** Prefer the Python 3.11+ standard library for core educational algorithms so projects run offline and remain compatible with low-RAM environments such as Android Termux.
4. **Tests Are Mandatory:** Every algorithm and project must include unit tests, input validation tests, edge-case tests, and reproducibility checks.

## Adding a New Topic

1. Check `ROADMAP.md` and confirm the next Topic ID.
2. Follow the directory layout documented in `docs/architecture/repository-architecture.md`:
   - `theory/` — technical documentation and math foundations
   - `code/` — cleanly typed, documented Python modules
   - `projects/` — practical interactive or applied project
   - `experiments/` — reproducible benchmarks or comparative scripts
   - `tests/` — automated test suite
   - `resources/` — verified references and learning paths
3. Run the complete test suite before opening a pull request:
   ```bash
   python3 scripts/run_all_tests.py
   ```
4. Never commit secrets, `.env` files, or third-party code without verifying license compatibility.
