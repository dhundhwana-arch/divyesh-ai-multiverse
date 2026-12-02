#!/usr/bin/env python3
"""Compare priority, specificity, and recency conflict resolution on overlapping rules."""

from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = TOPIC_ROOT.parents[3]
for p in (str(REPO_ROOT), str(TOPIC_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from code.conflict_resolution import SUPPORTED_STRATEGIES
from code.inference_engine import ExpertSystemEngine
from code.rule_model import Condition, ProductionRule
from code.working_memory import WorkingMemory


def run_comparison() -> dict[str, tuple[str, ...]]:
    wm = WorkingMemory()
    wm.assert_fact("cpu_high", True)        # timestamp 1
    wm.assert_fact("mem_high", True)        # timestamp 2
    wm.assert_fact("disk_io_spike", True)   # timestamp 3 (most recent)

    rules = [
        ProductionRule(
            rule_id="R_general_high_priority",
            conditions=(Condition("cpu_high", "==", True),),
            conclusion_key="alert_level",
            conclusion_value="warning",
            priority=100,
            explanation="General CPU alert with highest explicit priority.",
        ),
        ProductionRule(
            rule_id="R_specific_multi_signal",
            conditions=(
                Condition("cpu_high", "==", True),
                Condition("mem_high", "==", True),
                Condition("disk_io_spike", "==", True),
            ),
            conclusion_key="alert_level",
            conclusion_value="critical_overload",
            priority=50,
            explanation="Most specific rule matching all three resource signals.",
        ),
        ProductionRule(
            rule_id="R_recent_disk_signal",
            conditions=(Condition("disk_io_spike", "==", True),),
            conclusion_key="alert_level",
            conclusion_value="io_bottleneck",
            priority=60,
            explanation="Triggered by the most recently observed disk I/O spike.",
        ),
    ]
    engine = ExpertSystemEngine(rules)
    outcomes: dict[str, tuple[str, ...]] = {}
    for strat in SUPPORTED_STRATEGIES:
        res = engine.forward_chain(wm, strategy=strat, goal_key="alert_level")
        outcomes[strat] = (res.fired_rules[0], str(res.goal_value))
    return outcomes


if __name__ == "__main__":
    results = run_comparison()
    print("AI-004 Experiment: Conflict Resolution Strategy Comparison")
    print("-" * 68)
    for strat, (first_rule, conclusion) in results.items():
        print(f"  Strategy={strat:<12s} -> First Fired: {first_rule:<26s} | alert_level={conclusion}")
    print("-" * 68)
    print("Observation: The exact same rule base and facts yield different first conclusions depending on conflict resolution policy.")
