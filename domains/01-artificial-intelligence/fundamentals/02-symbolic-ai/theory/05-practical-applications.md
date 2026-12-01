# E. Practical Applications of Symbolic AI

> **Healthcare Notice:** The healthcare entry below discusses historical research (MYCIN) and conceptual decision-support architecture strictly for education. This repository does **not** implement medical diagnosis or treatment software.

| Application Area | Concrete Example | Symbolic Mechanism | Key Strengths | Key Limitations |
|---|---|---|---|---|
| **1. Expert Systems** | University course prerequisite & academic standing advisor (implemented in `projects/symbolic_ai_lab/`) | Horn-rule KB + forward/backward chaining + proof traces | Exact policy fidelity and auditable `WHY` explanations | Requires manual updates when curriculum rules change |
| **2. Rule-Based Decision Support** | Financial compliance, tax-bracket eligibility, or loan policy checklist auditing | Declarative compliance rules + contradiction detection | Deterministic, legally inspectable decisions | Cannot handle ambiguous natural-language contracts without preprocessing |
| **3. Configuration Systems** | Validating compatible hardware/software options in server or lab equipment builds | Propositional constraints + implication rules | Catches incompatible component combinations instantly | Combinatorial explosion if constraints are poorly structured |
| **4. Classical Planning** | Automated warehouse task sequencing with preconditions and effects | Symbolic state predicates + action schemas | Provably valid action sequences | Brittle if physical world deviates from symbolic model |
| **5. Knowledge Graphs** | Structured entity-relation queries in enterprise search and scientific catalogs | Typed triples, ontologies, and logical inference rules | Multi-hop explainable queries across curated facts | Incomplete coverage when facts are missing from the graph |
| **6. Scientific Reasoning** | Automated theorem proving, formal hardware/software verification, symbolic algebra | Resolution, SAT/SMT solvers, rewriting rules | Mathematical certainty rather than statistical approximation | High worst-case computational complexity |
| **7. Healthcare Decision Support (Educational Only)** | Historical MYCIN research ([Shortliffe, 1976](https://www.shortliffe.net/Shortliffe-1976/MYCIN%20thesis%20Book.htm)) and non-diagnostic clinical checklist reminders | Rule-based inference with explanation traces | Transparent justification for clinician review | Clinical reality involves deep uncertainty and biological complexity; requires human clinicians and strict regulatory approval |
