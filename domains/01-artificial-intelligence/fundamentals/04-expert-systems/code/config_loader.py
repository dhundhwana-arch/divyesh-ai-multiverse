"""Schema-validated JSON configuration loader for Expert Systems (AI-004)."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .inference_engine import ExpertSystemEngine
from .rule_model import Condition, ProductionRule
from .working_memory import WorkingMemory


@dataclass(frozen=True)
class ExpertSystemConfig:
    """Loaded expert system bundle."""

    name: str
    default_goal: str
    engine: ExpertSystemEngine
    initial_memory: WorkingMemory
    sample_consultation_answers: dict[str, Any]


def load_expert_system_from_dict(data: Mapping[str, Any]) -> ExpertSystemConfig:
    if not isinstance(data, Mapping):
        raise TypeError("Expert system configuration must be a JSON object.")
    if "rules" not in data or not isinstance(data["rules"], list) or len(data["rules"]) == 0:
        raise ValueError("Configuration must include a non-empty 'rules' list.")

    rules: list[ProductionRule] = []
    for raw in data["rules"]:
        if not isinstance(raw, Mapping):
            raise ValueError(f"Invalid rule entry: {raw!r}")
        conds = tuple(
            Condition(
                fact_key=str(c["fact_key"]),
                operator=str(c["operator"]),
                expected=c["expected"],
            )
            for c in raw["conditions"]
        )
        rules.append(
            ProductionRule(
                rule_id=str(raw["rule_id"]),
                conditions=conds,
                conclusion_key=str(raw["conclusion_key"]),
                conclusion_value=raw["conclusion_value"],
                priority=int(raw.get("priority", 0)),
                rule_confidence=float(raw.get("rule_confidence", 1.0)),
                explanation=str(raw.get("explanation", "")),
            )
        )

    wm = WorkingMemory()
    for f in data.get("initial_facts", []):
        wm.assert_fact(
            key=str(f["key"]),
            value=f["value"],
            confidence=float(f.get("confidence", 1.0)),
            source=str(f.get("source", "config")),
        )

    questions = {str(k): str(v) for k, v in data.get("questions", {}).items()}
    sample_answers = dict(data.get("sample_consultation_answers", {}))

    return ExpertSystemConfig(
        name=str(data.get("name", "Unnamed Expert System")),
        default_goal=str(data.get("default_goal", rules[-1].conclusion_key)),
        engine=ExpertSystemEngine(rules=rules, questions=questions),
        initial_memory=wm,
        sample_consultation_answers=sample_answers,
    )


def load_expert_system_json(path: Path) -> ExpertSystemConfig:
    if not path.is_file():
        raise FileNotFoundError(f"Expert system config not found: {path}")
    return load_expert_system_from_dict(json.loads(path.read_text(encoding="utf-8")))
