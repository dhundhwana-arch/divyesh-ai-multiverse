#!/usr/bin/env python3
"""Benchmark direct frame lookup vs. deep ontology inheritance vs. multi-hop KG traversal."""

from __future__ import annotations

import sys
import time
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = TOPIC_ROOT.parents[3]
for p in (str(REPO_ROOT), str(TOPIC_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from code.frames import FrameInstance, FrameStore
from code.knowledge_graph import KnowledgeGraph
from code.ontology import Concept, Ontology, RelationSchema


def run_benchmark(depth: int = 12, repeats: int = 500) -> dict[str, float]:
    ont = Ontology()
    ont.add_concept(Concept("Level_0", (), {"root_flag": True}))
    for i in range(1, depth + 1):
        ont.add_concept(Concept(f"Level_{i}", (f"Level_{i - 1}",), {f"slot_{i}": i}))
    ont.add_relation(RelationSchema("links_to", "Level_0", "Level_0"))

    frames = FrameStore(ont)
    graph = KnowledgeGraph(ont, frames)
    for i in range(depth + 1):
        frames.add_entity(FrameInstance(f"ent_{i}", f"Level_{i}", {"local_id": i}))
    for i in range(depth):
        graph.add_triple(f"ent_{i}", "links_to", f"ent_{i + 1}")

    t0 = time.perf_counter()
    for _ in range(repeats):
        res_direct = frames.resolve_attribute(f"ent_{depth}", "local_id")
        assert res_direct.found and not res_direct.is_inherited
    direct_ms = (time.perf_counter() - t0) * 1000.0

    t1 = time.perf_counter()
    for _ in range(repeats):
        res_inh = frames.resolve_attribute(f"ent_{depth}", "root_flag")
        assert res_inh.found and res_inh.is_inherited
    inherit_ms = (time.perf_counter() - t1) * 1000.0

    t2 = time.perf_counter()
    for _ in range(repeats):
        path = graph.find_shortest_path("ent_0", f"ent_{depth}")
        assert path is not None and len(path) == depth
    kg_ms = (time.perf_counter() - t2) * 1000.0

    return {
        "depth": depth,
        "repeats": repeats,
        "direct_slot_ms": round(direct_ms, 3),
        "deep_inheritance_ms": round(inherit_ms, 3),
        "kg_shortest_path_ms": round(kg_ms, 3),
    }


if __name__ == "__main__":
    stats = run_benchmark()
    print("AI-003 Experiment: Knowledge Representation Query Trade-Offs (Depth=12, 500 runs)")
    print("-" * 76)
    print(f"  Direct Own-Slot Lookup        : {stats['direct_slot_ms']:.3f} ms")
    print(f"  Deep Frame Inheritance (12-hop): {stats['deep_inheritance_ms']:.3f} ms")
    print(f"  KG Shortest-Path BFS (12-hop) : {stats['kg_shortest_path_ms']:.3f} ms")
    print("-" * 76)
    print("Observation: Expressive multi-hop traversal and deep inheritance trade lookup cost for compact shared representation.")
