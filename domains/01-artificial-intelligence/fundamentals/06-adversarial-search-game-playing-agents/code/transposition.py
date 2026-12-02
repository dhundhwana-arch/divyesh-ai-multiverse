"""Transposition table with safe cache keys and alpha-beta bound flags (AI-006).

Cache Policy:
    - Key: game.state_key(state) — includes BOTH the board state and side-to-move.
    - Depth check: an entry is reusable only if entry.depth >= remaining_depth.
    - Bound flags:
        * EXACT: exact minimax value within (alpha, beta)
        * LOWERBOUND: true value >= entry.value (caused a beta cutoff)
        * UPPERBOUND: true value <= entry.value (failed to raise alpha)
"""

from __future__ import annotations

from collections.abc import Hashable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TTEntry:
    """Single cached search evaluation entry."""

    depth: int
    value: float
    flag: str  # "EXACT", "LOWERBOUND", "UPPERBOUND"
    best_action: Any = None


class TranspositionTable:
    """In-memory transposition table for deterministic zero-sum game search."""

    def __init__(self) -> None:
        self._table: dict[Hashable, TTEntry] = {}
        self.hits: int = 0

    def lookup(
        self,
        key: Hashable,
        remaining_depth: int,
        alpha: float,
        beta: float,
    ) -> tuple[float | None, float, float, Any]:
        """Query the table; returns (cutoff_value_or_None, updated_alpha, updated_beta, best_action)."""
        entry = self._table.get(key)
        if entry is None or entry.depth < remaining_depth:
            return (None, alpha, beta, entry.best_action if entry else None)

        if entry.flag == "EXACT":
            self.hits += 1
            return (entry.value, alpha, beta, entry.best_action)
        if entry.flag == "LOWERBOUND":
            alpha = max(alpha, entry.value)
        elif entry.flag == "UPPERBOUND":
            beta = min(beta, entry.value)

        if alpha >= beta:
            self.hits += 1
            return (entry.value, alpha, beta, entry.best_action)
        return (None, alpha, beta, entry.best_action)

    def store(
        self,
        key: Hashable,
        remaining_depth: int,
        value: float,
        flag: str,
        best_action: Any = None,
    ) -> None:
        """Store entry using depth-preferred replacement."""
        if flag not in ("EXACT", "LOWERBOUND", "UPPERBOUND"):
            raise ValueError(f"Invalid TT flag {flag!r}.")
        existing = self._table.get(key)
        if existing is None or remaining_depth >= existing.depth:
            self._table[key] = TTEntry(
                depth=remaining_depth,
                value=value,
                flag=flag,
                best_action=best_action,
            )

    def __len__(self) -> int:
        return len(self._table)
