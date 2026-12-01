"""Core execution helpers for the Symbolic AI Reasoning Laboratory (AI-002)."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from code.backward_chaining import backward_chain
from code.contradiction_detector import detect_conflicts
from code.forward_chaining import forward_chain
from code.knowledge_base import KnowledgeBase, Literal, format_literal
from code.symbolic_evaluation import QueryCase, evaluate_engine
from shared.python.formatting import format_key_value_table, format_section

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "default_config.json"


def load_lab_config(config_path: Path | None = None) -> dict[str, Any]:
    path = config_path or DEFAULT_CONFIG_PATH
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Configuration root must be a JSON object.")
    return data


def parse_fact_override(spec: str) -> Literal:
    """Parse CLI fact string such as 'passed_cs101=true' or 'academic_probation=false'."""
    if "=" not in spec:
        raise ValueError(f"Invalid fact override {spec!r}; expected format 'symbol=true|false'.")
    sym, raw_val = spec.split("=", 1)
    sym = sym.strip()
    low = raw_val.strip().lower()
    if low in ("true", "1", "yes"):
        return (sym, True)
    if low in ("false", "0", "no"):
        return (sym, False)
    raise ValueError(f"Invalid boolean value {raw_val!r} in fact override {spec!r}.")


def build_kb_from_config(
    config: Mapping[str, Any],
    overrides: Sequence[str] = (),
) -> KnowledgeBase:
    kb = KnowledgeBase.from_dict(config)
    for spec in overrides:
        sym, val = parse_fact_override(spec)
        kb.add_fact(sym, val, source="cli_override")
    return kb


def run_forward_report(kb: KnowledgeBase, query: Literal) -> str:
    res = forward_chain(kb, goal=query)
    lines = [
        format_section("FORWARD CHAINING (Data-Driven Modus Ponens)"),
        "[QUERY]",
        f"  Target: {format_literal(query)}",
        "\n[INFERENCE TRACE]",
        res.trace.render_trace(),
        "\n[RESULT]",
        format_key_value_table({
            "Goal Reached": res.goal_reached,
            "Newly Derived": [format_literal(x) for x in res.newly_derived],
            "Rules Evaluated": res.rules_evaluated,
            "Iterations": res.iterations,
        }),
        "\n[EXPLANATION — WHY]",
        res.trace.explain(query, res.initial_facts),
    ]
    return "\n".join(lines)


def run_backward_report(kb: KnowledgeBase, query: Literal) -> str:
    res = backward_chain(kb, query[0], query[1])
    lines = [
        format_section("BACKWARD CHAINING (Goal-Driven Proof Search)"),
        "[QUERY]",
        f"  Target: {format_literal(query)}",
        "\n[INFERENCE TRACE]",
        res.trace.render_trace(),
        "\n[RESULT]",
        format_key_value_table({
            "Proved": res.proved,
            "Cycle Detected": res.cycle_detected,
            "Rules Evaluated": res.rules_evaluated,
        }),
        "\n[EXPLANATION — WHY]",
        res.trace.explain(query, res.base_facts),
    ]
    return "\n".join(lines)


def run_audit_report(kb: KnowledgeBase) -> str:
    report = detect_conflicts(kb)
    return "\n".join([
        format_section("KNOWLEDGE BASE CONSISTENCY & CONFLICT AUDIT"),
        report.render(),
    ])


def run_evaluation_report(kb: KnowledgeBase, config: Mapping[str, Any]) -> str:
    raw_cases = config.get("evaluation_queries", [])
    if not raw_cases:
        return format_section("SYMBOLIC EVALUATION") + "\n  (no evaluation_queries configured)"
    cases = [
        QueryCase(
            goal=(str(c["symbol"]), bool(c.get("value", True))),
            expected_proved=bool(c["expected"]),
        )
        for c in raw_cases
    ]
    fc_eval = evaluate_engine(kb, cases, engine="forward")
    bc_eval = evaluate_engine(kb, cases, engine="backward")
    return "\n".join([
        format_section("SYMBOLIC REASONING EVALUATION (Forward vs. Backward)"),
        f"  Forward Chaining  | accuracy={fc_eval.accuracy:.2f} | rules_eval={fc_eval.total_rules_evaluated} | steps={fc_eval.total_steps_recorded} | {fc_eval.total_runtime_ms:.3f} ms",
        f"  Backward Chaining | accuracy={bc_eval.accuracy:.2f} | rules_eval={bc_eval.total_rules_evaluated} | steps={bc_eval.total_steps_recorded} | {bc_eval.total_runtime_ms:.3f} ms",
    ])
