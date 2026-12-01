"""Reusable input validation helpers for DIVYESH AI MULTIVERSE modules."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any


def ensure_finite_number(value: Any, name: str) -> float:
    """Validate that a value is a real, finite number (rejecting booleans)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number, got {type(value).__name__}.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{name} must be finite, got {value!r}.")
    return numeric


def ensure_probability(value: Any, name: str) -> float:
    """Validate that a value is a valid probability in the closed interval [0.0, 1.0]."""
    prob = ensure_finite_number(value, name)
    if prob < 0.0 or prob > 1.0:
        raise ValueError(f"{name} must be between 0.0 and 1.0 inclusive, got {prob}.")
    return prob


def ensure_positive_int(value: Any, name: str) -> int:
    """Validate that a value is a strictly positive integer (rejecting booleans)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer, got {type(value).__name__}.")
    if value <= 0:
        raise ValueError(f"{name} must be > 0, got {value}.")
    return value


def ensure_non_empty_sequence(value: Any, name: str) -> Sequence[Any]:
    """Validate that a value is a non-empty sequence (and not a string/bytes)."""
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise TypeError(f"{name} must be a sequence, got {type(value).__name__}.")
    if len(value) == 0:
        raise ValueError(f"{name} must not be empty.")
    return value


def ensure_non_empty_mapping(value: Any, name: str) -> Mapping[Any, Any]:
    """Validate that a value is a non-empty mapping."""
    if not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping, got {type(value).__name__}.")
    if len(value) == 0:
        raise ValueError(f"{name} must not be empty.")
    return value
