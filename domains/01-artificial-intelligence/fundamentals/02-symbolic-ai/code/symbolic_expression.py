"""Symbolic expression representation and recursive-descent parser (AI-002).

Supports propositional logic expressions with immutable AST nodes:
    Symbol, Not (~, !, NOT), And (&, ^, AND), Or (|, OR),
    Implies (->, IMPLIES), Iff (<->, IFF)

Operator precedence (highest to lowest):
    1. Parentheses (...)
    2. NOT (~, !, NOT) — right-associative unary
    3. AND (&, ^, AND) — left-associative
    4. OR (|, OR) — left-associative
    5. IMPLIES (->, IMPLIES) — right-associative
    6. IFF (<->, IFF) — left-associative

Time Complexity:
    O(N) for tokenizing, parsing, formatting, and symbol extraction on an
    expression of length N characters.
Space Complexity:
    O(N) for the token list and AST nodes.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_TOKEN_SPEC = re.compile(
    r"\s*(?:"
    r"(?P<LPAREN>\()|"
    r"(?P<RPAREN>\))|"
    r"(?P<IFF><->|\bIFF\b)|"
    r"(?P<IMPLIES>->|\bIMPLIES\b)|"
    r"(?P<NOT>~|!|\bNOT\b)|"
    r"(?P<AND>&|\^|\bAND\b)|"
    r"(?P<OR>\||\bOR\b)|"
    r"(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)|"
    r"(?P<UNKNOWN>\S)"
    r")",
    re.IGNORECASE,
)


class Expr:
    """Base class for immutable symbolic logic expressions."""


@dataclass(frozen=True)
class Symbol(Expr):
    """Atomic propositional symbol (e.g., 'passed_cs101')."""

    name: str

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not _IDENT_RE.match(self.name):
            raise ValueError(
                f"Invalid symbol name {self.name!r}. "
                "Symbols must start with a letter or underscore and contain only alphanumerics/underscores."
            )

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Not(Expr):
    """Logical negation: NOT operand."""

    operand: Expr

    def __str__(self) -> str:
        if isinstance(self.operand, Symbol):
            return f"NOT {self.operand}"
        return f"NOT ({self.operand})"


@dataclass(frozen=True)
class And(Expr):
    """Logical conjunction: left AND right."""

    left: Expr
    right: Expr

    def __str__(self) -> str:
        return f"({self.left} AND {self.right})"


@dataclass(frozen=True)
class Or(Expr):
    """Logical disjunction: left OR right."""

    left: Expr
    right: Expr

    def __str__(self) -> str:
        return f"({self.left} OR {self.right})"


@dataclass(frozen=True)
class Implies(Expr):
    """Material implication: antecedent -> consequent."""

    antecedent: Expr
    consequent: Expr

    def __str__(self) -> str:
        return f"({self.antecedent} -> {self.consequent})"


@dataclass(frozen=True)
class Iff(Expr):
    """Biconditional equivalence: left <-> right."""

    left: Expr
    right: Expr

    def __str__(self) -> str:
        return f"({self.left} <-> {self.right})"


def tokenize(text: str) -> list[tuple[str, str]]:
    """Tokenize a propositional expression string into (kind, lexeme) pairs."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Expression must be a non-empty string.")

    tokens: list[tuple[str, str]] = []
    pos = 0
    while pos < len(text):
        match = _TOKEN_SPEC.match(text, pos)
        if not match:
            break
        kind = match.lastgroup
        lexeme = match.group(kind) if kind else ""
        if kind == "UNKNOWN":
            raise ValueError(f"Unexpected token {lexeme!r} at position {match.start()}.")
        if kind:
            tokens.append((kind, lexeme))
        pos = match.end()

    if not tokens:
        raise ValueError("Expression contains no valid tokens.")
    return tokens


class _Parser:
    def __init__(self, tokens: list[tuple[str, str]]) -> None:
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> tuple[str, str] | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected_kind: str | None = None) -> tuple[str, str]:
        tok = self.peek()
        if tok is None:
            raise ValueError("Unexpected end of expression.")
        if expected_kind is not None and tok[0] != expected_kind:
            raise ValueError(f"Expected {expected_kind}, got {tok[1]!r} ({tok[0]}).")
        self.pos += 1
        return tok

    def parse(self) -> Expr:
        expr = self._parse_iff()
        if self.peek() is not None:
            raise ValueError(f"Unexpected trailing token {self.peek()[1]!r}.")
        return expr

    def _parse_iff(self) -> Expr:
        left = self._parse_implies()
        while (tok := self.peek()) is not None and tok[0] == "IFF":
            self.consume("IFF")
            right = self._parse_implies()
            left = Iff(left, right)
        return left

    def _parse_implies(self) -> Expr:
        left = self._parse_or()
        if (tok := self.peek()) is not None and tok[0] == "IMPLIES":
            self.consume("IMPLIES")
            right = self._parse_implies()  # right-associative
            return Implies(left, right)
        return left

    def _parse_or(self) -> Expr:
        left = self._parse_and()
        while (tok := self.peek()) is not None and tok[0] == "OR":
            self.consume("OR")
            right = self._parse_and()
            left = Or(left, right)
        return left

    def _parse_and(self) -> Expr:
        left = self._parse_not()
        while (tok := self.peek()) is not None and tok[0] == "AND":
            self.consume("AND")
            right = self._parse_not()
            left = And(left, right)
        return left

    def _parse_not(self) -> Expr:
        if (tok := self.peek()) is not None and tok[0] == "NOT":
            self.consume("NOT")
            return Not(self._parse_not())
        return self._parse_primary()

    def _parse_primary(self) -> Expr:
        tok = self.peek()
        if tok is None:
            raise ValueError("Expected symbol or '(' but reached end of expression.")
        if tok[0] == "LPAREN":
            self.consume("LPAREN")
            expr = self._parse_iff()
            self.consume("RPAREN")
            return expr
        if tok[0] == "IDENT":
            _, name = self.consume("IDENT")
            return Symbol(name)
        raise ValueError(f"Unexpected token {tok[1]!r} where operand was expected.")


def parse_expression(text: str) -> Expr:
    """Parse a propositional logic string into an immutable Expr AST."""
    return _Parser(tokenize(text)).parse()


def extract_symbols(expr: Expr) -> frozenset[str]:
    """Return the set of all atomic symbol names appearing in expr."""
    if isinstance(expr, Symbol):
        return frozenset({expr.name})
    if isinstance(expr, Not):
        return extract_symbols(expr.operand)
    if isinstance(expr, (And, Or, Iff)):
        return extract_symbols(expr.left) | extract_symbols(expr.right)
    if isinstance(expr, Implies):
        return extract_symbols(expr.antecedent) | extract_symbols(expr.consequent)
    raise TypeError(f"Unsupported expression node: {type(expr).__name__}")


if __name__ == "__main__":
    sample = "(passed_cs101 AND passed_math101) -> eligible_for_ai"
    ast = parse_expression(sample)
    print(f"Input   : {sample}")
    print(f"AST     : {ast!r}")
    print(f"Pretty  : {ast}")
    print(f"Symbols : {sorted(extract_symbols(ast))}")
