"""Command-line interface for Symbolic AI Reasoning Laboratory (AI-002)."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from projects.symbolic_ai_lab.lab_runner import (
    build_kb_from_config,
    load_lab_config,
    parse_fact_override,
    run_audit_report,
    run_backward_report,
    run_evaluation_report,
    run_forward_report,
)
from code.knowledge_base import Literal, format_literal
from shared.python.formatting import format_banner


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="symbolic-ai-lab",
        description="Symbolic AI Reasoning Laboratory — Interactive Expert System (AI-002)",
    )
    parser.add_argument(
        "--mode",
        choices=("forward", "backward", "both", "audit", "evaluate", "all"),
        help="Run a specific reasoning mode non-interactively.",
    )
    parser.add_argument(
        "--query",
        type=str,
        default=None,
        help="Target symbol to query (prefix with 'NOT ' for negative query).",
    )
    parser.add_argument(
        "--add-fact",
        action="append",
        default=[],
        help="Add or override a fact via 'symbol=true|false' (repeatable).",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Optional path to an editable JSON knowledge base configuration.",
    )
    return parser


def _parse_query(raw: str | None, config: dict) -> Literal:
    if raw is None:
        dq = config["default_query"]
        return (str(dq["symbol"]), bool(dq.get("value", True)))
    cleaned = raw.strip()
    if cleaned.upper().startswith("NOT "):
        return (cleaned[4:].strip(), False)
    return (cleaned, True)


def run_interactive(config: dict, kb) -> int:
    query = _parse_query(None, config)
    print(
        format_banner(
            "SYMBOLIC AI REASONING LABORATORY",
            config.get("scenario_name", "DIVYESH AI MULTIVERSE — Topic AI-002"),
        )
    )
    while True:
        print(f"\nCurrent Query: {format_literal(query)}")
        print("  1. Run Forward Chaining (data-driven)")
        print("  2. Run Backward Chaining (goal-driven)")
        print("  3. Audit Knowledge Base (contradictions & cycles)")
        print("  4. Evaluate Forward vs. Backward Chaining")
        print("  5. Change Query")
        print("  6. Assert Additional Fact (symbol=true|false)")
        print("  Q. Quit")
        try:
            choice = input("\nSelect option (1-6, Q): ").strip().lower()
        except EOFError:
            return 0
        if choice in ("q", "quit", "exit"):
            return 0
        if choice == "1":
            print(run_forward_report(kb, query))
        elif choice == "2":
            print(run_backward_report(kb, query))
        elif choice == "3":
            print(run_audit_report(kb))
        elif choice == "4":
            print(run_evaluation_report(kb, config))
        elif choice == "5":
            new_q = input("Enter query symbol (or 'NOT symbol'): ").strip()
            if new_q:
                query = _parse_query(new_q, config)
        elif choice == "6":
            spec = input("Enter fact (e.g., published_preprint=true): ").strip()
            try:
                sym, val = parse_fact_override(spec)
                kb.add_fact(sym, val, source="interactive")
                print(f"Added fact: {format_literal((sym, val))}")
            except ValueError as exc:
                print(f"Error: {exc}")
        else:
            print(f"Invalid option: {choice!r}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config = load_lab_config(args.config)
    kb = build_kb_from_config(config, args.add_fact)
    query = _parse_query(args.query, config)

    if not args.mode:
        return run_interactive(config, kb)

    print(
        format_banner(
            "SYMBOLIC AI REASONING LABORATORY",
            f"DIVYESH AI MULTIVERSE — Topic AI-002 | Mode: {args.mode}",
        )
    )
    if args.mode in ("forward", "both", "all"):
        print(run_forward_report(kb, query))
    if args.mode in ("backward", "both", "all"):
        print(run_backward_report(kb, query))
    if args.mode in ("audit", "all"):
        print(run_audit_report(kb))
    if args.mode in ("evaluate", "all"):
        print(run_evaluation_report(kb, config))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
