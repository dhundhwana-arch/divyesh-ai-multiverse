"""Command-line interface for the AI-003 Knowledge Representation Lab."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from code.query_engine import KRQueryEngine
from code.serialization import export_kr_model, import_from_json, import_kr_model
from shared.python.formatting import format_banner, format_section

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "default_config.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="knowledge-representation-lab",
        description="Knowledge Representation Lab — Ontology, Frames, KG & FOL Subset (AI-003)",
    )
    parser.add_argument(
        "--mode",
        choices=("overview", "entity", "membership", "attribute", "path", "predicate", "roundtrip", "all"),
        default="all",
        help="Inspection or query mode to execute (default: all).",
    )
    parser.add_argument("--entity", default="kr_explorer", help="Target entity ID.")
    parser.add_argument("--concept", default="IntelligentSystem", help="Concept for membership check.")
    parser.add_argument("--attr", default="explainable", help="Attribute name for inheritance lookup.")
    parser.add_argument("--start", default="kr_explorer", help="Start entity for KG shortest path.")
    parser.add_argument("--target", default="gpu_cluster_01", help="Target entity for KG shortest path.")
    parser.add_argument("--config", type=Path, default=None, help="Optional custom KR JSON config.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    model = import_from_json(args.config or DEFAULT_CONFIG_PATH)
    engine = KRQueryEngine(model)

    print(
        format_banner(
            "KNOWLEDGE REPRESENTATION LAB",
            f"DIVYESH AI MULTIVERSE — Topic AI-003 | {model.name}",
        )
    )

    if args.mode in ("overview", "all"):
        print(format_section("1. MODEL OVERVIEW & ONTOLOGY VALIDATION"))
        print(f"  Concepts   : {len(model.ontology.concepts)} ({[c.name for c in model.ontology.concepts]})")
        print(f"  Relations  : {len(model.ontology.relations)} ({[r.name for r in model.ontology.relations]})")
        print(f"  Entities   : {len(model.frames.entities)} ({[e.entity_id for e in model.frames.entities]})")
        print(f"  Triples    : {len(model.graph.triples)}")
        print(f"  Predicates : {len(model.predicates.facts)}")
        print(f"  Hierarchy Cycles Detected: {list(model.ontology.detect_cycles()) or 'none'}")

    if args.mode in ("entity", "all"):
        print(format_section("2. FRAME ENTITY & INHERITED ATTRIBUTES"))
        print(engine.explain_entity(args.entity))

    if args.mode in ("membership", "all"):
        print(format_section("3. CLASS MEMBERSHIP EXPLANATION"))
        print(" ", engine.explain_class_membership(args.entity, args.concept))

    if args.mode in ("attribute", "all"):
        print(format_section("4. ATTRIBUTE INHERITANCE RESOLUTION"))
        print(" ", engine.explain_attribute(args.entity, args.attr))

    if args.mode in ("path", "all"):
        print(format_section("5. KNOWLEDGE GRAPH SHORTEST PATH"))
        print(" ", engine.explain_relation_path(args.start, args.target))

    if args.mode in ("predicate", "all"):
        print(format_section("6. FINITE-DOMAIN FOL PREDICATES & QUANTIFIERS"))
        print(" ", engine.explain_predicate_query("RunsOn", ("?sys", "termux_tablet")))
        # Demonstrate Datalog production rule: RunsOn(?s, ?n) AND SupportsOffline(?n) -> OfflineReady(?s)
        derivations = model.predicates.apply_production_rule(
            rule_name="offline_readiness_rule",
            antecedents=[
                ("RunsOn", ("?sys", "?node")),
                ("SupportsOffline", ("?node",)),
            ],
            consequent=("OfflineReady", ("?sys",)),
        )
        print(f"  Derived via production rule: {[str(d.derived_fact) for d in derivations]}")
        symbolic_systems = model.frames.instances_of("SymbolicSystem")
        q_res = model.predicates.evaluate_forall(
            symbolic_systems,
            lambda eid: model.predicates.has_fact("OfflineReady", eid),
        )
        print(
            f"  FORALL x in SymbolicSystem: OfflineReady(x) -> "
            f"{q_res.holds} (checked {q_res.domain_size} entities)"
        )

    if args.mode in ("roundtrip", "all"):
        print(format_section("7. JSON EXPORT / IMPORT ROUND-TRIP CHECK"))
        exported = export_kr_model(model)
        reloaded = import_kr_model(exported)
        matches = (
            len(reloaded.ontology.concepts) == len(model.ontology.concepts)
            and len(reloaded.frames.entities) == len(model.frames.entities)
            and len(reloaded.graph.triples) == len(model.graph.triples)
        )
        print(f"  Round-trip schema validation passed: {matches}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
