"""CLI for the AI-004 Expert Systems Lab (interactive consultation + non-interactive demos)."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from code.config_loader import load_expert_system_json
from code.conflict_resolution import SUPPORTED_STRATEGIES
from code.validator import validate_rule_base
from code.working_memory import WorkingMemory
from shared.python.formatting import format_banner, format_section

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "default_config.json"


def _coerce_user_input(raw: str) -> Any:
    low = raw.strip().lower()
    if low in ("true", "yes", "y"):
        return True
    if low in ("false", "no", "n"):
        return False
    try:
        return int(raw.strip())
    except ValueError:
        try:
            return float(raw.strip())
        except ValueError:
            return raw.strip()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expert-systems-lab",
        description="Expert Systems Lab — Production Rules, Consultation & WHY/HOW Explanations (AI-004)",
    )
    parser.add_argument(
        "--mode",
        choices=("forward", "backward", "consult", "audit", "interactive", "all"),
        default="all",
        help="Execution mode (default: all non-interactive demos).",
    )
    parser.add_argument(
        "--strategy",
        choices=SUPPORTED_STRATEGIES,
        default="priority",
        help="Conflict resolution strategy.",
    )
    parser.add_argument("--goal", default=None, help="Target conclusion fact key.")
    parser.add_argument("--config", type=Path, default=None, help="Optional JSON config path.")
    return parser


def run_interactive_consultation(cfg, goal: str, strategy: str) -> int:
    print(format_banner("EXPERT SYSTEMS CONSULTATION", f"{cfg.name} (type 'why' when asked)"))

    def ask_user(fact_key: str, prompt: str, why_text: str) -> tuple[Any, float] | None:
        while True:
            try:
                ans = input(f"\n[QUESTION] {prompt} (or type 'why'): ").strip()
            except EOFError:
                return None
            if ans.lower() == "why":
                print(f"  [WHY] {why_text}")
                continue
            if not ans:
                return None
            return (_coerce_user_input(ans), 1.0)

    res = cfg.engine.backward_chain(
        WorkingMemory(),
        goal,
        strategy=strategy,
        ask_callback=ask_user,
    )
    print(format_section("CONSULTATION RESULT & HOW EXPLANATION"))
    print(f"  Established : {res.established} | {goal} = {res.value!r} (confidence={res.confidence:.2f})")
    print(res.explanations.explain_how(goal, res.working_memory))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    cfg = load_expert_system_json(args.config or DEFAULT_CONFIG_PATH)
    goal = args.goal or cfg.default_goal

    if args.mode == "interactive":
        return run_interactive_consultation(cfg, goal, args.strategy)

    print(
        format_banner(
            "EXPERT SYSTEMS LAB",
            f"DIVYESH AI MULTIVERSE — Topic AI-004 | Strategy: {args.strategy}",
        )
    )

    if args.mode in ("forward", "all"):
        res = cfg.engine.forward_chain(cfg.initial_memory, strategy=args.strategy, goal_key=goal)
        print(format_section("1. FORWARD CHAINING"))
        print(res.explanations.render_trace())
        print(f"\n  Goal '{goal}' = {res.goal_value!r} | Fired: {list(res.fired_rules)}")
        print("\n[HOW EXPLANATION]")
        print(res.explanations.explain_how(goal, res.working_memory))

    if args.mode in ("backward", "all"):
        res = cfg.engine.backward_chain(cfg.initial_memory, goal, strategy=args.strategy)
        print(format_section("2. BACKWARD CHAINING (Using Initial Facts)"))
        print(res.explanations.render_trace())
        print(
            f"\n  Established={res.established} | {goal}={res.value!r} "
            f"(confidence={res.confidence:.2f}, cycle_detected={res.cycle_detected})"
        )

    if args.mode in ("consult", "all"):
        # Deterministic simulated consultation demonstrating WHY explanations on missing facts
        print(format_section("3. SIMULATED GOAL-DRIVEN CONSULTATION (WITH WHY TRACES)"))
        why_log: list[str] = []

        def scripted_callback(fact_key: str, prompt: str, why_text: str) -> tuple[Any, float] | None:
            why_log.append(f"  Q({fact_key}): {prompt}\n    WHY: {why_text}")
            if fact_key in cfg.sample_consultation_answers:
                return (cfg.sample_consultation_answers[fact_key], 0.95)
            return None

        res = cfg.engine.backward_chain(
            WorkingMemory(),
            goal,
            strategy=args.strategy,
            ask_callback=scripted_callback,
        )
        for entry in why_log:
            print(entry)
        print(
            f"\n  Result: {goal} = {res.value!r} (confidence={res.confidence:.2f}, "
            f"questions_asked={list(res.questions_asked)})"
        )
        print("\n[HOW EXPLANATION]")
        print(res.explanations.explain_how(goal, res.working_memory))

    if args.mode in ("audit", "all"):
        print(format_section("4. KNOWLEDGE BASE VALIDATION AUDIT"))
        askable = set(cfg.engine.questions.keys()) | {f.key for f in cfg.initial_memory.facts}
        report = validate_rule_base(cfg.engine.rules, askable_or_input_facts=askable)
        print(report.render())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
