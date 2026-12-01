"""Bayesian belief updating and Expected Utility decision-making (AI-001).

Implements:
1. Bayes' theorem for discrete states given sensor or forecast evidence:
       P(s | e) = (P(e | s) * P(s)) / sum_{s'} (P(e | s') * P(s'))
2. Maximum Expected Utility (MEU) action selection:
       EU(a) = sum_{s} P(s | e) * U(a, s)
       a* = argmax_a EU(a)

Time Complexity:
    - bayes_update: O(S) where S is the number of discrete world states.
    - choose_best_action: O(A * S) where A is the number of actions and S is the number of states.
Space Complexity:
    O(A + S) to store posterior probabilities and expected utilities.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

PROBABILITY_TOLERANCE = 1e-6


@dataclass(frozen=True)
class DecisionOption:
    """Candidate action with utility values across each possible world state."""

    action: str
    utilities_by_state: Mapping[str, float]

    def __post_init__(self) -> None:
        if not self.action or not self.action.strip():
            raise ValueError("DecisionOption.action must be a non-empty string.")
        if not isinstance(self.utilities_by_state, Mapping) or len(self.utilities_by_state) == 0:
            raise ValueError("utilities_by_state must be a non-empty mapping.")
        for state, utility in self.utilities_by_state.items():
            if isinstance(utility, bool) or not isinstance(utility, (int, float)) or not math.isfinite(utility):
                raise ValueError(f"Utility for state {state!r} must be finite, got {utility!r}.")


@dataclass(frozen=True)
class DecisionResult:
    """Output of Maximum Expected Utility decision-making."""

    best_action: str
    best_expected_utility: float
    expected_utilities: dict[str, float]
    state_probabilities: dict[str, float]


def _validate_probability_distribution(probs: Mapping[str, float], label: str) -> None:
    if not isinstance(probs, Mapping) or len(probs) == 0:
        raise ValueError(f"{label} must be a non-empty mapping.")
    total = 0.0
    for state, p in probs.items():
        if isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p):
            raise ValueError(f"{label}[{state!r}] must be a finite number, got {p!r}.")
        if p < 0.0 or p > 1.0:
            raise ValueError(f"{label}[{state!r}] must be in [0, 1], got {p}.")
        total += float(p)
    if abs(total - 1.0) > PROBABILITY_TOLERANCE:
        raise ValueError(f"{label} probabilities must sum to 1.0 (got {total:.6f}).")


def bayes_update(
    priors: Mapping[str, float],
    likelihoods: Mapping[str, float],
) -> dict[str, float]:
    """Compute posterior distribution P(state | evidence) via Bayes' theorem."""
    _validate_probability_distribution(priors, "priors")
    if set(priors.keys()) != set(likelihoods.keys()):
        raise ValueError("likelihoods must have the exact same state keys as priors.")

    unnormalized: dict[str, float] = {}
    for state, prior in priors.items():
        lik = likelihoods[state]
        if isinstance(lik, bool) or not isinstance(lik, (int, float)) or not math.isfinite(lik):
            raise ValueError(f"likelihoods[{state!r}] must be a finite number.")
        if lik < 0.0 or lik > 1.0:
            raise ValueError(f"likelihoods[{state!r}] must be in [0, 1], got {lik}.")
        unnormalized[state] = float(prior) * float(lik)

    evidence_prob = sum(unnormalized.values())
    if evidence_prob <= 0.0:
        raise ValueError("Total evidence probability P(e) is 0; posterior is undefined.")

    return {state: val / evidence_prob for state, val in unnormalized.items()}


def choose_best_action(
    state_probabilities: Mapping[str, float],
    options: Sequence[DecisionOption],
) -> DecisionResult:
    """Select the action maximizing Expected Utility under the given state probabilities."""
    _validate_probability_distribution(state_probabilities, "state_probabilities")
    if not options:
        raise ValueError("options must contain at least one DecisionOption.")

    expected_states = set(state_probabilities.keys())
    expected_utilities: dict[str, float] = {}

    for option in options:
        if set(option.utilities_by_state.keys()) != expected_states:
            raise ValueError(
                f"Option {option.action!r} utilities must match states {sorted(expected_states)}."
            )
        eu = sum(
            float(state_probabilities[state]) * float(option.utilities_by_state[state])
            for state in state_probabilities
        )
        expected_utilities[option.action] = eu

    # Deterministic tie-breaking: highest expected utility, then lexicographical action name.
    best_action = min(
        expected_utilities.keys(),
        key=lambda act: (-expected_utilities[act], act),
    )
    return DecisionResult(
        best_action=best_action,
        best_expected_utility=expected_utilities[best_action],
        expected_utilities=expected_utilities,
        state_probabilities=dict(state_probabilities),
    )


if __name__ == "__main__":
    # Agricultural harvest decision under uncertain weather forecast.
    priors = {"heavy_rain": 0.30, "clear_weather": 0.70}
    radar_alert_likelihood = {"heavy_rain": 0.85, "clear_weather": 0.15}
    posteriors = bayes_update(priors, radar_alert_likelihood)

    options = [
        DecisionOption("cover_crops", {"heavy_rain": 80.0, "clear_weather": 65.0}),
        DecisionOption("leave_uncovered", {"heavy_rain": -40.0, "clear_weather": 100.0}),
        DecisionOption("early_harvest", {"heavy_rain": 55.0, "clear_weather": 75.0}),
    ]
    decision = choose_best_action(posteriors, options)
    print("Decision Under Uncertainty Demo (Harvest Planning)")
    print(f"  Posteriors given radar alert: { {k: round(v, 4) for k, v in posteriors.items()} }")
    for act, eu in decision.expected_utilities.items():
        print(f"    EU({act}) = {eu:.2f}")
    print(f"  Recommended action: {decision.best_action} (EU={decision.best_expected_utility:.2f})")
