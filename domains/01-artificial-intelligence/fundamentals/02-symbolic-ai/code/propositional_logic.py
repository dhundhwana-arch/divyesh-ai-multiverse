"""Propositional logic evaluator, truth tables, satisfiability, and entailment (AI-002).

Time Complexity:
    - evaluate: O(|E|) where |E| is the number of AST nodes.
    - truth_table / is_tautology / is_satisfiable / entails: O(2^k * |E|) where
      k is the number of distinct atomic symbols.
Space Complexity:
    O(2^k * k) when materializing a full truth table (guarded at k <= 12).
"""

from __future__ import annotations

import itertools
from collections.abc import Mapping, Sequence

from .symbolic_expression import (
    And,
    Expr,
    Iff,
    Implies,
    Not,
    Or,
    Symbol,
    extract_symbols,
    parse_expression,
)

MAX_TRUTH_TABLE_VARS = 12


def _coerce_expr(expr: Expr | str) -> Expr:
    if isinstance(expr, Expr):
        return expr
    if isinstance(expr, str):
        return parse_expression(expr)
    raise TypeError(f"Expected Expr or str, got {type(expr).__name__}.")


def evaluate(expr: Expr | str, assignment: Mapping[str, bool]) -> bool:
    """Evaluate a propositional expression under a boolean truth assignment."""
    node = _coerce_expr(expr)
    if not isinstance(assignment, Mapping):
        raise TypeError("assignment must be a mapping of symbol -> bool.")

    def _eval(cur: Expr) -> bool:
        if isinstance(cur, Symbol):
            if cur.name not in assignment:
                raise ValueError(f"Missing truth value for symbol {cur.name!r}.")
            val = assignment[cur.name]
            if not isinstance(val, bool):
                raise TypeError(
                    f"Truth value for symbol {cur.name!r} must be bool, got {type(val).__name__}."
                )
            return val
        if isinstance(cur, Not):
            return not _eval(cur.operand)
        if isinstance(cur, And):
            return _eval(cur.left) and _eval(cur.right)
        if isinstance(cur, Or):
            return _eval(cur.left) or _eval(cur.right)
        if isinstance(cur, Implies):
            return (not _eval(cur.antecedent)) or _eval(cur.consequent)
        if isinstance(cur, Iff):
            return _eval(cur.left) == _eval(cur.right)
        raise TypeError(f"Unsupported expression node: {type(cur).__name__}")

    return _eval(node)


def truth_table(expr: Expr | str) -> list[tuple[dict[str, bool], bool]]:
    """Compute the complete deterministic truth table for an expression."""
    node = _coerce_expr(expr)
    symbols = sorted(extract_symbols(node))
    if len(symbols) > MAX_TRUTH_TABLE_VARS:
        raise ValueError(
            f"Expression has {len(symbols)} variables; truth table generation is capped "
            f"at {MAX_TRUTH_TABLE_VARS} variables to prevent exponential memory exhaustion."
        )

    rows: list[tuple[dict[str, bool], bool]] = []
    for values in itertools.product((False, True), repeat=len(symbols)):
        model = dict(zip(symbols, values))
        rows.append((model, evaluate(node, model)))
    return rows


def is_satisfiable(expr: Expr | str) -> bool:
    """Return True if at least one truth assignment makes expr True."""
    return any(result for _, result in truth_table(expr))


def is_tautology(expr: Expr | str) -> bool:
    """Return True if every truth assignment makes expr True."""
    return all(result for _, result in truth_table(expr))


def is_contradiction(expr: Expr | str) -> bool:
    """Return True if no truth assignment makes expr True."""
    return not is_satisfiable(expr)


def are_logically_equivalent(expr_a: Expr | str, expr_b: Expr | str) -> bool:
    """Return True if expr_a <-> expr_b is a tautology."""
    a = _coerce_expr(expr_a)
    b = _coerce_expr(expr_b)
    return is_tautology(Iff(a, b))


def entails(premises: Sequence[Expr | str], conclusion: Expr | str) -> bool:
    """Check semantic entailment (premises |= conclusion) via model checking.

    Returns True iff every truth assignment satisfying all premises also
    satisfies the conclusion.
    """
    if not premises:
        return is_tautology(conclusion)
    parsed_premises = [_coerce_expr(p) for p in premises]
    parsed_conclusion = _coerce_expr(conclusion)

    combined = parsed_premises[0]
    for p in parsed_premises[1:]:
        combined = And(combined, p)
    return is_tautology(Implies(combined, parsed_conclusion))


if __name__ == "__main__":
    formula = "(P -> Q) <-> (NOT P OR Q)"
    print(f"Formula      : {formula}")
    print(f"Tautology?   : {is_tautology(formula)}")
    print(f"Modus Ponens : {entails(['P', 'P -> Q'], 'Q')}")
