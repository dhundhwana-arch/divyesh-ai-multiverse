# Engineering and Documentation Standards

## Python Engineering Standards

- **Target Runtime:** Python 3.11 or newer.
- **Type Hints:** Annotate function parameters, return values, and dataclass fields using standard typing constructs (`from __future__ import annotations`).
- **Docstrings:** Every module, class, and public function includes a clear docstring stating purpose, inputs, outputs, raised exceptions, and algorithmic complexity where applicable.
- **Input Validation & Error Handling:** Validate untrusted or user-supplied inputs explicitly and raise descriptive `ValueError` or `TypeError` exceptions rather than failing silently.
- **Determinism:** Use explicit tie-breaking rules and fixed random seeds whenever randomness is involved so experiments and tests are reproducible.
- **No Fake Computation:** Never hardcode expected outputs or call an external LLM API to mimic a classical algorithm.

## Testing Standards

Every implemented module must have tests covering:
- Core functional correctness on known small examples.
- Input validation and error handling for invalid inputs.
- Boundary and edge cases (empty inputs, unreachable goals, conflicting constraints, zero probabilities).
- Reproducibility across repeated runs.

## Documentation Standards

- Write in clear, direct English.
- Introduce intuition and a small worked numerical example before generalizing.
- Connect every mathematical formula directly to the Python file and function implementing it.
- Keep example outputs grounded in actual program execution.
