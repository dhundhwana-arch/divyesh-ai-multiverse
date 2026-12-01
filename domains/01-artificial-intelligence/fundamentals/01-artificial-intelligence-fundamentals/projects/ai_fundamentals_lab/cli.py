"""Command-line interface for AI Fundamentals Laboratory — Interactive AI Concepts Explorer."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from projects.ai_fundamentals_lab.demos import DEMO_REGISTRY, load_config
from shared.python.formatting import format_banner


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-fundamentals-lab",
        description="AI Fundamentals Laboratory — Interactive AI Concepts Explorer (AI-001)",
    )
    parser.add_argument(
        "--demo",
        choices=[*DEMO_REGISTRY.keys(), "all"],
        help="Run a specific demonstration non-interactively, or 'all' to run every concept.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Optional path to a custom JSON configuration file.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available AI concept demonstrations and exit.",
    )
    return parser


def run_interactive(config: dict) -> int:
    keys = list(DEMO_REGISTRY.keys())
    print(
        format_banner(
            "AI FUNDAMENTALS LABORATORY",
            "DIVYESH AI MULTIVERSE — Topic AI-001",
        )
    )

    while True:
        print("\nSelect an AI concept to explore:")
        for idx, key in enumerate(keys, start=1):
            label, _ = DEMO_REGISTRY[key]
            print(f"  {idx}. {label} [{key}]")
        print("  A. Run all demonstrations")
        print("  Q. Quit")

        try:
            choice = input("\nEnter choice (1-7, A, Q): ").strip().lower()
        except EOFError:
            return 0

        if choice in ("q", "quit", "exit"):
            print("Exiting AI Fundamentals Laboratory.")
            return 0
        if choice in ("a", "all"):
            for key in keys:
                _, runner = DEMO_REGISTRY[key]
                print(runner(config))
            continue
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(keys):
                _, runner = DEMO_REGISTRY[keys[idx - 1]]
                print(runner(config))
                continue
        if choice in DEMO_REGISTRY:
            _, runner = DEMO_REGISTRY[choice]
            print(runner(config))
            continue

        print(f"Invalid selection: {choice!r}. Please choose 1-{len(keys)}, A, or Q.")


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list:
        for key, (label, _) in DEMO_REGISTRY.items():
            print(f"{key:18s} - {label}")
        return 0

    config = load_config(args.config)

    if args.demo:
        print(
            format_banner(
                "AI FUNDAMENTALS LABORATORY",
                f"DIVYESH AI MULTIVERSE — Demo: {args.demo}",
            )
        )
        if args.demo == "all":
            for _, (_, runner) in DEMO_REGISTRY.items():
                print(runner(config))
        else:
            _, runner = DEMO_REGISTRY[args.demo]
            print(runner(config))
        return 0

    return run_interactive(config)


if __name__ == "__main__":
    raise SystemExit(main())
