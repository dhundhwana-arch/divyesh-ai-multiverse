"""Structured Working Memory storing facts, recency timestamps, and confidence scores (AI-004).

Educational Uncertainty Note:
    Each Fact carries a bounded confidence score in [0.0, 1.0]. This is a
    simplified MYCIN-inspired heuristic certainty indicator for educational
    demonstration — NOT a calibrated Bayesian probability.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any


def validate_confidence(score: float) -> float:
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score):
        raise ValueError(f"confidence must be a finite number, got {score!r}.")
    val = float(score)
    if val < 0.0 or val > 1.0:
        raise ValueError(f"confidence must be in [0.0, 1.0], got {val}.")
    return val


@dataclass(frozen=True)
class Fact:
    """Single attribute-value fact stored in Working Memory."""

    key: str
    value: Any
    confidence: float = 1.0
    source: str = "user"
    timestamp: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.key, str) or not self.key.strip():
            raise ValueError("Fact.key must be a non-empty string.")
        validate_confidence(self.confidence)
        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("Fact.source must be a non-empty string.")
        if isinstance(self.timestamp, bool) or not isinstance(self.timestamp, int) or self.timestamp < 0:
            raise ValueError("Fact.timestamp must be a non-negative integer.")


class WorkingMemory:
    """Deterministic working memory tracking active facts and logical clock recency."""

    def __init__(self) -> None:
        self._facts: dict[str, Fact] = {}
        self._clock: int = 0

    def assert_fact(
        self,
        key: str,
        value: Any,
        *,
        confidence: float = 1.0,
        source: str = "user",
    ) -> Fact:
        self._clock += 1
        fact = Fact(
            key=key,
            value=value,
            confidence=validate_confidence(confidence),
            source=source,
            timestamp=self._clock,
        )
        self._facts[key] = fact
        return fact

    def has_fact(self, key: str) -> bool:
        return key in self._facts

    def get_fact(self, key: str) -> Fact | None:
        return self._facts.get(key)

    def get_value(self, key: str) -> Any:
        fact = self._facts.get(key)
        return fact.value if fact is not None else None

    @property
    def facts(self) -> tuple[Fact, ...]:
        return tuple(self._facts[k] for k in sorted(self._facts))

    def clone(self) -> WorkingMemory:
        copy = WorkingMemory()
        copy._facts = dict(self._facts)
        copy._clock = self._clock
        return copy
