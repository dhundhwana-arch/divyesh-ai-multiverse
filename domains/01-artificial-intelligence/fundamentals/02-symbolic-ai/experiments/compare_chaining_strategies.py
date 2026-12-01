#!/usr/bin/env python3
"""Compare Forward Chaining vs. Backward Chaining on a multi-track curriculum KB."""

from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = TOPIC_ROOT.parents[3]
for p in (str(REPO_ROOT), str(TOPIC_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from code.knowledge_base import HornRule, KnowledgeBase
from code.symbolic_evaluation import QueryCase, evaluate_engine


def build_multi_track_kb() -> KnowledgeBase:
    """Create a KB with 3 independent tracks (AI, Systems, Security) to contrast data- vs goal-driven search."""
    kb = KnowledgeBase()
    for fact in (
        "math_1", "prog_1", "logic_1",
        "os_1", "arch_1", "net_1",
        "crypto_1", "web_1",
    ):
        kb.add_fact(fact, True, source="transcript")

    rules = [
        # AI track
        HornRule("AI_1", (("math_1", True), ("prog_1", True)), ("ai_core", True), 100),
        HornRule("AI_2", (("ai_core", True), ("logic_1", True)), ("symbolic_ready", True), 90),
        HornRule("AI_3", (("symbolic_ready", True),), ("ai_capstone", True), 80),
        # Systems track (irrelevant when querying ai_capstone)
        HornRule("SYS_1", (("os_1", True), ("arch_1", True)), ("sys_core", True), 100),
        HornRule("SYS_2", (("sys_core", True), ("net_1", True)), ("dist_ready", True), 90),
        HornRule("SYS_3", (("dist_ready", True),), ("sys_capstone", True), 80),
        # Security track (irrelevant when querying ai_capstone)
        HornRule("SEC_1", (("crypto_1", True), ("web_1", True)), ("sec_core", True), 100),
        HornRule("SEC_2", (("sec_core", True), ("net_1", True)), ("sec_capstone", True), 90),
    ]
    for r in rules:
        kb.add_rule(r)
    return kb


if __name__ == "__main__":
    kb = build_multi_track_kb()
    cases = [
        QueryCase(goal=("ai_capstone", True), expected_proved=True),
        QueryCase(goal=("sec_capstone", True), expected_proved=True),
        QueryCase(goal=("quantum_capstone", True), expected_proved=False),
    ]
    fc = evaluate_engine(kb, cases, engine="forward")
    bc = evaluate_engine(kb, cases, engine="backward")
    print("AI-002 Experiment: Forward Chaining vs. Backward Chaining (Multi-Track KB)")
    print("-" * 74)
    print(f"Forward Chaining  | accuracy={fc.accuracy:.2f} | rules_eval={fc.total_rules_evaluated:<4d} | steps={fc.total_steps_recorded:<4d} | {fc.total_runtime_ms:.3f} ms")
    print(f"Backward Chaining | accuracy={bc.accuracy:.2f} | rules_eval={bc.total_rules_evaluated:<4d} | steps={bc.total_steps_recorded:<4d} | {bc.total_runtime_ms:.3f} ms")
    print("-" * 74)
    print("Observation: Backward chaining evaluates only rules relevant to each query, avoiding unrelated tracks.")
