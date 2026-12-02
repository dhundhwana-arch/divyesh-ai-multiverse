"""Min-Conflicts local search solver for CSPs (Minton et al., 1992) (AI-007)."""

from __future__ import annotations

import random
import time
from typing import Any

from .csp_model import CSP, CSPSolution, SearchStats


def solve_min_conflicts(
    csp: CSP,
    *,
    max_steps: int = 1_000,
    seed: int = 42,
) -> CSPSolution:
    """Iterative repair local search starting from a complete assignment.

    Note: Min-Conflicts is incomplete (cannot prove unsatisfiability) and may hit
    local minima, so max_steps strictly bounds execution.
    """
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps <= 0:
        raise ValueError("max_steps must be a positive integer.")

    t0 = time.perf_counter()
    rng = random.Random(seed)
    checks = [0]

    # Deterministic seeded complete initial assignment
    assignment: dict[str, Any] = {var: rng.choice(csp.domains[var]) for var in csp.variables}

    for step in range(1, max_steps + 1):
        conflicted = [
            var
            for var in csp.variables
            if csp.count_conflicts(var, assignment[var], assignment, counter=checks) > 0
        ]
        if not conflicted:
            return CSPSolution(
                solver=f"Min-Conflicts(seed={seed})",
                solved=True,
                assignment=assignment,
                stats=SearchStats(step, 0, checks[0], 0, (time.perf_counter() - t0) * 1000.0),
                notes=f"Converged in {step} repair step(s).",
            )

        var = rng.choice(conflicted)
        scored = [
            (csp.count_conflicts(var, val, assignment, counter=checks), val)
            for val in csp.domains[var]
        ]
        min_c = min(s[0] for s in scored)
        best_vals = [val for c, val in scored if c == min_c]
        assignment[var] = rng.choice(best_vals)

    return CSPSolution(
        solver=f"Min-Conflicts(seed={seed})",
        solved=False,
        assignment=assignment,
        stats=SearchStats(max_steps, 0, checks[0], 0, (time.perf_counter() - t0) * 1000.0),
        notes=f"Did not find conflict-free assignment within max_steps={max_steps}.",
    )
