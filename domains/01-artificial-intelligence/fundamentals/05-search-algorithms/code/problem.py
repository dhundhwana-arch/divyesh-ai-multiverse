"""Domain-independent search problem abstractions and path verification (AI-005)."""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from collections.abc import Hashable, Sequence
from dataclasses import dataclass
from typing import Generic, TypeVar

S = TypeVar("S", bound=Hashable)


@dataclass(frozen=True)
class Transition(Generic[S]):
    """A single state transition produced by taking an action."""

    action: str
    next_state: S
    step_cost: float = 1.0

    def __post_init__(self) -> None:
        if isinstance(self.step_cost, bool) or not isinstance(self.step_cost, (int, float)) or not math.isfinite(self.step_cost):
            raise ValueError(f"step_cost must be finite, got {self.step_cost!r}.")
        if self.step_cost < 0.0:
            raise ValueError(f"step_cost must be non-negative, got {self.step_cost}.")


class SearchProblem(ABC, Generic[S]):
    """Abstract interface for deterministic state-space search problems."""

    @property
    @abstractmethod
    def initial_state(self) -> S:
        """Return the starting state."""

    @abstractmethod
    def is_goal(self, state: S) -> bool:
        """Return True iff state satisfies the goal test."""

    @abstractmethod
    def successors(self, state: S) -> Sequence[Transition[S]]:
        """Return deterministic ordered transitions from state."""


class ReversibleSearchProblem(SearchProblem[S], ABC):
    """Search problem with a single explicit goal state and reversible predecessor transitions."""

    @property
    @abstractmethod
    def goal_state(self) -> S:
        """Return the unique explicit goal state."""

    @abstractmethod
    def predecessors(self, state: S) -> Sequence[Transition[S]]:
        """Return transitions (action_forward, prev_state, step_cost) leading INTO state."""


@dataclass(frozen=True)
class SearchResult(Generic[S]):
    """Uniform result object returned by every AI-005 search algorithm."""

    algorithm: str
    status: str  # "found", "failure", "cutoff", "expansion_limit"
    path: tuple[S, ...]
    actions: tuple[str, ...]
    total_cost: float
    expanded_states: int
    generated_states: int
    max_frontier_size: int
    runtime_ms: float
    notes: str = ""

    @property
    def found(self) -> bool:
        return self.status == "found"

    @property
    def path_length(self) -> int:
        return max(0, len(self.path) - 1)


def validate_solution_path(problem: SearchProblem[S], result: SearchResult[S]) -> tuple[bool, str]:
    """Independently verify that a returned path is legal, reaches a goal, and matches total_cost."""
    if not result.found:
        return (False, f"Result status is {result.status!r}, not 'found'.")
    if not result.path:
        return (False, "Path is empty.")
    if result.path[0] != problem.initial_state:
        return (False, f"Path starts at {result.path[0]!r}, expected {problem.initial_state!r}.")
    if not problem.is_goal(result.path[-1]):
        return (False, f"Path ends at {result.path[-1]!r}, which is not a goal state.")
    if len(result.actions) != len(result.path) - 1:
        return (False, "Action count does not match path length - 1.")

    computed_cost = 0.0
    for u, act, v in zip(result.path, result.actions, result.path[1:]):
        matched = [t for t in problem.successors(u) if t.action == act and t.next_state == v]
        if not matched:
            return (False, f"Illegal transition: {u!r} --{act}--> {v!r}.")
        computed_cost += float(matched[0].step_cost)

    if abs(computed_cost - result.total_cost) > 1e-6:
        return (False, f"Reported cost {result.total_cost} != actual cost {computed_cost}.")
    return (True, "Valid path and exact cost verified.")
