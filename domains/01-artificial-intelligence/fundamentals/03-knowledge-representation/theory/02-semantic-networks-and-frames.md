# 02. Semantic Networks and Frames

> **Epistemic Scope:** Frame systems ([Minsky, 1974](https://web.mit.edu/dxh/www/marvin/web.media.mit.edu/~minsky/papers/Frames/frames.html)) and semantic networks are *Established Knowledge* in classical AI.

## 1. Semantic Networks
A **semantic network** models knowledge as a directed, labeled graph where:
- **Nodes** represent concepts or entities.
- **Edges** represent labeled relationships (`is-a`, `runs_on`, `depends_on`, `connected_to`).

Graph structure makes multi-hop relational queries natural (e.g., finding whether `kr_explorer` can reach `gpu_cluster_01` through intermediate network nodes via BFS in `code/knowledge_graph.py`).

## 2. Frames and Default Inheritance
Proposed by Marvin Minsky in *A Framework for Representing Knowledge* ([Minsky, 1974](https://web.mit.edu/dxh/www/marvin/web.media.mit.edu/~minsky/papers/Frames/frames.html)), a **frame** organizes all information about an entity or concept into named **slots** (attributes) and **fillers** (values):
- **Default values** are attached to higher-level concepts (`ComputeNode` has `offline_capable = True`).
- **Inheritance** allows subconcepts (`EdgeDevice`) and instances (`termux_tablet`) to inherit ancestor defaults automatically without repeating them.
- **Overrides** allow a specific subconcept (`CloudCluster` sets `offline_capable = False`) or entity to specialize a default cleanly.

In `code/frames.py`, `FrameStore.resolve_attribute()` checks local entity overrides first, then walks the deterministic ancestor chain, returning the exact provenance path (`entity -> Concept -> ParentConcept`).
