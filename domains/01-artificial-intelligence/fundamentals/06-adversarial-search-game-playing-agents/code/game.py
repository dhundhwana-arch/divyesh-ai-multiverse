"""Abstract interface for two-player, deterministic, zero-sum, perfect-information games (AI-006)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Hashable, Sequence
from dataclasses import dataclass
from typing import Generic, TypeVar

S = TypeVar("S", bound=Hashable)
A = TypeVar("A", bound=Hashable)


class ZeroSumGame(ABC, Generic[S, A]):
    """Interface for deterministic, two-player, zero-sum, perfect-information games."""

    @property
    @abstractmethod
    def initial_state(self) -> S:
        """Return the starting game state."""

    @abstractmethod
    def is_maximizing_turn(self, state: S) -> bool:
        """Return True if it is MAX's turn to move, False if MIN's turn."""

    @abstractmethod
    def legal_actions(self, state: S) -> Sequence[A]:
        """Return deterministic ordered legal actions from state."""

    @abstractmethod
    def apply_action(self, state: S, action: A) -> S:
        """Validate action and return the next immutable game state."""

    @abstractmethod
    def is_terminal(self, state: S) -> bool:
        """Return True iff the game has ended in state."""

    @abstractmethod
    def terminal_utility(self, state: S) -> float:
        """Return exact terminal utility from MAX's perspective (raises ValueError if non-terminal)."""

    @abstractmethod
    def evaluate_heuristic(self, state: S) -> float:
        """Return heuristic score for a non-terminal cutoff leaf (strictly bounded inside terminal range)."""

    def state_key(self, state: S) -> Hashable:
        """Return a safe hashable transposition-table key uniquely identifying state and side to move."""
        return (state, self.is_maximizing_turn(state))


@dataclass(frozen=True)
class SearchStats:
    """Telemetry recorded during an adversarial search call."""

    nodes_visited: int
    terminal_leaves: int
    heuristic_leaves: int
    cutoffs: int
    cache_hits: int
    runtime_ms: float
    node_limit_hit: bool = False


@dataclass(frozen=True)
class MoveDecision(Generic[A]):
    """Chosen move, backed-up value, and telemetry from an adversarial search."""

    algorithm: str
    action: A | None
    value: float
    depth_limit: int | None
    used_heuristic_eval: bool
    stats: SearchStats
