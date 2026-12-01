"""Runnable, config-driven demonstrations for AI Fundamentals Laboratory."""

from __future__ import annotations

import json
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from code.constraint_satisfaction import BinaryConstraint, CSPProblem, solve_csp
from code.decision_under_uncertainty import DecisionOption, bayes_update, choose_best_action
from code.evaluation_framework import (
    SearchBenchmarkRecord,
    evaluate_classification,
    summarize_search_benchmarks,
)
from code.heuristic_search import a_star_search
from code.intelligent_agent import (
    GridEnvironment,
    ModelBasedCleaningAgent,
    SimpleReflexCleaningAgent,
    simulate_agent,
)
from code.rule_based_system import build_greenhouse_advisor_engine
from code.uninformed_search import bfs_search, dfs_search, ucs_search
from shared.python.formatting import format_key_value_table, format_section

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "default_config.json"


def load_config(config_path: Path | None = None) -> dict[str, Any]:
    """Load and validate JSON configuration for the laboratory demos."""
    path = config_path or DEFAULT_CONFIG_PATH
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Configuration root must be a JSON object.")
    return data


def _parse_graph(raw_graph: Mapping[str, Any]) -> dict[str, list[tuple[str, float]]]:
    parsed: dict[str, list[tuple[str, float]]] = {}
    for node, edges in raw_graph.items():
        parsed[str(node)] = [(str(nb), float(cost)) for nb, cost in edges]
    return parsed


def run_rule_based_demo(config: Mapping[str, Any]) -> str:
    sensors = config["rule_based_system"]
    engine = build_greenhouse_advisor_engine()
    result = engine.infer(sensors)

    lines = [
        format_section("1. RULE-BASED AI SYSTEM (Forward Chaining)"),
        "[INPUT]",
        format_key_value_table(result.initial_facts),
        "\n[COMPUTATION STEPS]",
    ]
    for step in result.fired_rules:
        lines.append(
            f"  Step {step.step}: fired '{step.rule_name}' (priority={step.priority}) "
            f"-> added {step.added_facts}"
        )
    lines.extend([
        "\n[RESULT]",
        format_key_value_table(result.final_facts),
        "\n[EVALUATION]",
        f"  Rules fired: {len(result.fired_rules)} / {len(engine.rules)} | Passes: {result.iterations}",
        "\n[EXPLANATION]",
        "  The engine evaluated explicit IF-THEN rules in priority order. Firing "
        "earlier rules added derived facts (like heat_stress and soil_dry) into "
        "working memory, which enabled downstream rules to fire deterministically.",
    ])
    return "\n".join(lines)


def run_intelligent_agent_demo(config: Mapping[str, Any]) -> str:
    cfg = config["intelligent_agent"]
    rows, cols = int(cfg["rows"]), int(cfg["cols"])
    start = (int(cfg["start"][0]), int(cfg["start"][1]))
    dirty = [(int(r), int(c)) for r, c in cfg["dirty_cells"]]
    obstacles = [(int(r), int(c)) for r, c in cfg.get("obstacles", [])]
    max_steps = int(cfg.get("max_steps", 20))

    env_reflex = GridEnvironment(rows, cols, start, dirty, obstacles)
    env_model = GridEnvironment(rows, cols, start, dirty, obstacles)

    res_reflex = simulate_agent(env_reflex, SimpleReflexCleaningAgent(), max_steps=max_steps)
    res_model = simulate_agent(env_model, ModelBasedCleaningAgent(), max_steps=max_steps)

    lines = [
        format_section("2. INTELLIGENT AGENT IN SIMULATED ENVIRONMENT"),
        "[INPUT]",
        format_key_value_table({
            "Grid": f"{rows}x{cols}",
            "Start": start,
            "Dirty cells": dirty,
            "Obstacles": obstacles,
            "Max steps": max_steps,
        }),
        "\n[COMPUTATION STEPS — ModelBasedCleaningAgent]",
    ]
    for rec in res_model.trace:
        lines.append(
            f"  Step {rec.step}: {rec.position_before} --{rec.action}--> "
            f"{rec.position_after} (reward={rec.reward:+.1f}, dirt_left={rec.remaining_dirt})"
        )
    lines.extend([
        "\n[RESULT & EVALUATION]",
        f"  SimpleReflexCleaningAgent : steps={res_reflex.steps_taken}, "
        f"reward={res_reflex.total_reward:.1f}, cleaned_all={res_reflex.cleaned_all_dirt}",
        f"  ModelBasedCleaningAgent   : steps={res_model.steps_taken}, "
        f"reward={res_model.total_reward:.1f}, cleaned_all={res_model.cleaned_all_dirt}",
        "\n[EXPLANATION]",
        "  Both agents interact with the exact same deterministic grid. The reflex "
        "agent follows a fixed sweep pattern, whereas the model-based agent targets "
        "the nearest known dirty cell, usually achieving higher cumulative reward.",
    ])
    return "\n".join(lines)


def run_uninformed_search_demo(config: Mapping[str, Any]) -> str:
    cfg = config["search"]
    graph = _parse_graph(cfg["graph"])
    start, goal = str(cfg["start"]), str(cfg["goal"])

    bfs_res = bfs_search(graph, start, goal)
    dfs_res = dfs_search(graph, start, goal)
    ucs_res = ucs_search(graph, start, goal)

    lines = [
        format_section("3. UNINFORMED SEARCH ALGORITHMS (BFS, DFS, UCS)"),
        "[INPUT]",
        format_key_value_table({"Start": start, "Goal": goal, "Nodes": len(graph)}),
        "\n[COMPUTATION STEPS & RESULTS]",
    ]
    for res in (bfs_res, dfs_res, ucs_res):
        lines.append(
            f"  {res.algorithm:3s} | path={' -> '.join(res.path):30s} | "
            f"cost={res.total_cost:4.1f} | expanded={res.nodes_expanded} "
            f"{list(res.expanded_order)}"
        )
    lines.extend([
        "\n[EVALUATION]",
        f"  Lowest-cost path found by UCS: {' -> '.join(ucs_res.path)} (cost={ucs_res.total_cost:.1f})",
        "\n[EXPLANATION]",
        "  BFS minimizes edge count, DFS explores one branch deeply first, and UCS "
        "expands the lowest cumulative path cost g(n), guaranteeing optimality for "
        "non-negative edge weights.",
    ])
    return "\n".join(lines)


def run_heuristic_search_demo(config: Mapping[str, Any]) -> str:
    cfg = config["search"]
    graph = _parse_graph(cfg["graph"])
    heuristics = {str(k): float(v) for k, v in cfg["heuristics"].items()}
    start, goal = str(cfg["start"]), str(cfg["goal"])

    astar_res = a_star_search(graph, start, goal, heuristics)
    ucs_res = ucs_search(graph, start, goal)

    lines = [
        format_section("4. HEURISTIC SEARCH (A* Search)"),
        "[INPUT]",
        format_key_value_table({"Start": start, "Goal": goal, "Heuristics h(n)": heuristics}),
        "\n[COMPUTATION STEPS — A* Expansions]",
    ]
    for step in astar_res.expansion_trace:
        lines.append(
            f"  Expand {step.node:8s}: g={step.g_cost:4.1f}, h={step.h_cost:4.1f}, f={step.f_cost:4.1f}"
        )
    lines.extend([
        "\n[RESULT & EVALUATION]",
        f"  A*  path: {' -> '.join(astar_res.path)} | cost={astar_res.total_cost:.1f} | expanded={astar_res.nodes_expanded}",
        f"  UCS path: {' -> '.join(ucs_res.path)} | cost={ucs_res.total_cost:.1f} | expanded={ucs_res.nodes_expanded}",
        "\n[EXPLANATION]",
        "  A* prioritizes nodes by f(n) = g(n) + h(n). Because the heuristic h(n) "
        "never overestimates the true remaining cost (admissible), A* finds the "
        "optimal path while typically expanding fewer nodes than UCS.",
    ])
    return "\n".join(lines)


def run_csp_demo(config: Mapping[str, Any]) -> str:
    cfg = config["constraint_satisfaction"]
    variables = tuple(str(v) for v in cfg["variables"])
    slots = tuple(str(s) for s in cfg["slots"])
    domains = {v: slots for v in variables}
    constraints = tuple(
        BinaryConstraint(str(a), str(b), lambda x, y: x != y, f"{a} != {b}")
        for a, b in cfg["conflicts"]
    )
    problem = CSPProblem(variables=variables, domains=domains, constraints=constraints)
    result = solve_csp(problem)

    lines = [
        format_section("5. CONSTRAINT SATISFACTION (Backtracking + MRV + Forward Checking)"),
        "[INPUT]",
        format_key_value_table({
            "Variables": list(variables),
            "Domain": list(slots),
            "Conflicts": cfg["conflicts"],
        }),
        "\n[RESULT]",
        format_key_value_table(dict(sorted(result.assignment.items()))),
        "\n[EVALUATION]",
        f"  Solved={result.solved} | Backtracks={result.backtracks} | Constraint checks={result.constraint_checks}",
        "\n[EXPLANATION]",
        "  The solver assigns the most constrained variable first (MRV) and prunes "
        "conflicting values from neighboring domains immediately (forward checking), "
        "avoiding dead ends without brute-forcing all assignments.",
    ]
    return "\n".join(lines)


def run_uncertainty_demo(config: Mapping[str, Any]) -> str:
    cfg = config["decision_under_uncertainty"]
    priors = {str(k): float(v) for k, v in cfg["priors"].items()}
    likelihoods = {str(k): float(v) for k, v in cfg["likelihoods"].items()}
    options = [
        DecisionOption(
            action=str(opt["action"]),
            utilities_by_state={str(k): float(v) for k, v in opt["utilities"].items()},
        )
        for opt in cfg["options"]
    ]

    posteriors = bayes_update(priors, likelihoods)
    decision = choose_best_action(posteriors, options)

    lines = [
        format_section("6. DECISION-MAKING UNDER UNCERTAINTY (Bayes + Expected Utility)"),
        "[INPUT]",
        format_key_value_table({"Priors P(s)": priors, "Likelihoods P(e|s)": likelihoods}),
        "\n[COMPUTATION STEPS]",
        f"  Posterior P(s|e): { {k: round(v, 4) for k, v in posteriors.items()} }",
    ]
    for action, eu in decision.expected_utilities.items():
        lines.append(f"  EU({action}) = {eu:.2f}")
    lines.extend([
        "\n[RESULT & EVALUATION]",
        f"  Best action: {decision.best_action} (Expected Utility = {decision.best_expected_utility:.2f})",
        "\n[EXPLANATION]",
        "  Bayes' theorem updates prior beliefs using new evidence, and the decision "
        "rule chooses the action with the highest probability-weighted utility.",
    ])
    return "\n".join(lines)


def run_evaluation_demo(config: Mapping[str, Any]) -> str:
    cfg_eval = config["evaluation_framework"]
    metrics = evaluate_classification(cfg_eval["y_true"], cfg_eval["y_pred"])

    cfg_search = config["search"]
    graph = _parse_graph(cfg_search["graph"])
    heuristics = {str(k): float(v) for k, v in cfg_search["heuristics"].items()}
    start, goal = str(cfg_search["start"]), str(cfg_search["goal"])

    records: list[SearchBenchmarkRecord] = []
    for name, fn in (
        ("BFS", lambda: bfs_search(graph, start, goal)),
        ("DFS", lambda: dfs_search(graph, start, goal)),
        ("UCS", lambda: ucs_search(graph, start, goal)),
        ("A*", lambda: a_star_search(graph, start, goal, heuristics)),
    ):
        t0 = time.perf_counter()
        res = fn()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        records.append(
            SearchBenchmarkRecord(
                algorithm=name,
                found=res.found,
                path_length=max(0, len(res.path) - 1),
                total_cost=res.total_cost,
                nodes_expanded=res.nodes_expanded,
                peak_frontier_size=res.peak_frontier_size,
                runtime_ms=elapsed_ms,
            )
        )
    summary = summarize_search_benchmarks(records)

    lines = [
        format_section("7. EVALUATION FRAMEWORK (Classification & Search Benchmarks)"),
        "[INPUT]",
        format_key_value_table({"y_true": cfg_eval["y_true"], "y_pred": cfg_eval["y_pred"]}),
        "\n[RESULT — Binary Classification]",
        format_key_value_table({
            "Confusion Matrix": f"TP={metrics.true_positives}, TN={metrics.true_negatives}, FP={metrics.false_positives}, FN={metrics.false_negatives}",
            "Accuracy": f"{metrics.accuracy:.3f}",
            "Precision": f"{metrics.precision:.3f}",
            "Recall": f"{metrics.recall:.3f}",
            "F1 Score": f"{metrics.f1_score:.3f}",
        }),
        "\n[RESULT — Search Benchmark Summary]",
        format_key_value_table(summary),
        "\n[EXPLANATION]",
        "  AI systems must be evaluated quantitatively on both outcome quality "
        "(accuracy/F1 or path optimality) and resource efficiency (nodes expanded, "
        "frontier size, and runtime).",
    ]
    return "\n".join(lines)


DEMO_REGISTRY = {
    "rule-based": ("Rule-Based AI System (Forward Chaining)", run_rule_based_demo),
    "agent": ("Intelligent Agent in Simulated Grid", run_intelligent_agent_demo),
    "uninformed-search": ("Uninformed Search (BFS, DFS, UCS)", run_uninformed_search_demo),
    "heuristic-search": ("Heuristic Search (A*)", run_heuristic_search_demo),
    "csp": ("Constraint Satisfaction Solver (MRV + Forward Checking)", run_csp_demo),
    "uncertainty": ("Decision-Making Under Uncertainty (Bayes + EU)", run_uncertainty_demo),
    "evaluation": ("Evaluation Framework (Metrics & Benchmarks)", run_evaluation_demo),
}
