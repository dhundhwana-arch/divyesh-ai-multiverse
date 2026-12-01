"""Inference trace and human-readable explanation builder (AI-002)."""

from __future__ import annotations

from dataclasses import dataclass

from .knowledge_base import Literal, format_literal


@dataclass(frozen=True)
class InferenceStep:
    """Single logged step during forward or backward chaining."""

    step_number: int
    engine: str
    rule_id: str
    premises_used: tuple[Literal, ...]
    derived_fact: Literal
    explanation: str
    depth: int = 0


class InferenceTrace:
    """Ordered trace of inference derivations supporting proof-chain explanation."""

    def __init__(self) -> None:
        self._steps: list[InferenceStep] = []
        self._derived_by: dict[Literal, InferenceStep] = {}

    def record(
        self,
        *,
        engine: str,
        rule_id: str,
        premises_used: tuple[Literal, ...],
        derived_fact: Literal,
        explanation: str,
        depth: int = 0,
    ) -> InferenceStep:
        step = InferenceStep(
            step_number=len(self._steps) + 1,
            engine=engine,
            rule_id=rule_id,
            premises_used=premises_used,
            derived_fact=derived_fact,
            explanation=explanation,
            depth=depth,
        )
        self._steps.append(step)
        self._derived_by.setdefault(derived_fact, step)
        return step

    @property
    def steps(self) -> tuple[InferenceStep, ...]:
        return tuple(self._steps)

    def render_trace(self) -> str:
        """Render the chronological sequence of inference steps."""
        if not self._steps:
            return "  (no rules fired)"
        lines: list[str] = []
        for s in self._steps:
            indent = "  " * (s.depth + 1)
            prem = " AND ".join(format_literal(p) for p in s.premises_used)
            conc = format_literal(s.derived_fact)
            lines.append(
                f"{indent}Step {s.step_number} [{s.engine} | {s.rule_id}]: "
                f"IF ({prem}) THEN ({conc})"
            )
            if s.explanation:
                lines.append(f"{indent}  Reason: {s.explanation}")
        return "\n".join(lines)

    def explain(self, target: Literal, base_facts: frozenset[Literal]) -> str:
        """Reconstruct a proof tree explaining WHY target was derived."""
        lines: list[str] = []
        visited: set[Literal] = set()

        def _walk(lit: Literal, level: int) -> None:
            pad = "  " * level
            label = format_literal(lit)
            if lit in visited:
                lines.append(f"{pad}- {label} (already explained above)")
                return
            visited.add(lit)

            if lit in base_facts and lit not in self._derived_by:
                lines.append(f"{pad}- {label} [given base fact]")
                return

            step = self._derived_by.get(lit)
            if step is None:
                if lit in base_facts:
                    lines.append(f"{pad}- {label} [given base fact]")
                else:
                    lines.append(f"{pad}- {label} [not derived]")
                return

            reason = f" — {step.explanation}" if step.explanation else ""
            lines.append(f"{pad}- {label} [derived by rule '{step.rule_id}'{reason}]")
            for prem in step.premises_used:
                _walk(prem, level + 1)

        _walk(target, 1)
        return "\n".join(lines)
