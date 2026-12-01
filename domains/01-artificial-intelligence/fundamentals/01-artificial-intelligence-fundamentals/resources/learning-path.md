# Learning Path & Next Steps (AI-001 -> AI-002)

## Recommended Study Order for AI-001

1. Read `theory/01-definition-of-ai.md` and `theory/02-history-of-ai.md` to build an accurate mental model without hype.
2. Read `theory/03-core-ai-concepts.md` and `theory/04-ai-problem-solving-approaches.md`.
3. Study `theory/07-mathematical-foundations.md` side by side with the corresponding Python files in `code/`.
4. Run `python3 scripts/run_ai_001_lab.py` and experiment by editing a copy of `projects/ai_fundamentals_lab/default_config.json`.
5. Run `experiments/compare_search_algorithms.py` and observe how A* reduces node expansions compared to BFS and UCS.
6. Read `theory/05-responsible-ai.md` and `theory/06-real-world-applications.md`.

## Hands-On Exercises

1. **Rule Engine:** Add a `low_temperature_frost_risk` rule (`temperature_c <= 4.0`) to `code/rule_based_system.py` and write a unit test verifying it fires.
2. **Heuristic Search:** Replace `manhattan_distance` with an inadmissible heuristic (e.g., `3 * manhattan_distance`) in a copy of `experiments/compare_search_algorithms.py` and observe when A* loses optimality.
3. **CSP:** Add a 5th course (`Operating_Systems`) conflicting with `Algorithms`, `Databases`, and `Networks` to `default_config.json` and check whether 3 time slots remain satisfiable.

## Exact Next Step: AI-002

Once `AI-001` is reviewed and the master topic list for Domain 01 is confirmed, **AI-002** should be created as a sibling topic directory under `domains/01-artificial-intelligence/fundamentals/` (for example, deep-diving into **Problem-Solving Agents, Adversarial Search (Minimax & Alpha-Beta Pruning), and Local Search**) following the exact same architecture, standards, and test verification workflow.
