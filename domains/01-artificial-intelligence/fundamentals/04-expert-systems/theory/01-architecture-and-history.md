# 01. What an Expert System Is: History and Core Architecture

> **Epistemic Scope:** Classical expert system architecture and historical milestones (DENDRAL, MYCIN, EMYCIN) are *Established Knowledge* ([Feigenbaum, 1977](https://ijcai.org/authors/edward-a-feigenbaum/); [Buchanan & Shortliffe, 1984](https://www.shortliffe.net/Buchanan-Shortliffe-1984/Contents.pdf); [Giarratano & Riley, 2005](https://archive.org/details/expertsystemspri4thegiar)).

## 1. Definition and Why Expert Systems Were Developed
An **Expert System** is a knowledge-based AI program designed to emulate the structured decision-making workflow of a human specialist inside a well-bounded domain. Developed in the late 1960s–1980s (pioneered by DENDRAL in chemistry and MYCIN in infectious disease research), expert systems aimed to preserve scarce specialist knowledge, apply consistent policies, and explain every step of their reasoning.

## 2. Five Core Architectural Components
1. **Knowledge Base (KB):** Domain-specific IF–THEN production rules and consultation questions (`code/rule_model.py`, `projects/expert_systems_lab/default_config.json`).
2. **Working Memory (WM):** Active case facts, timestamps, sources, and confidence scores (`code/working_memory.py`).
3. **Inference Engine:** Domain-independent rule matcher, conflict resolver, and forward/backward chainer (`code/inference_engine.py`, `code/conflict_resolution.py`).
4. **Explanation Facility:** Answers **"Why?"** (why a question is being asked) and **"How?"** (how a conclusion was derived) from real firing records (`code/explanation.py`).
5. **User Interface:** Interactive consultation loop or structured CLI (`projects/expert_systems_lab/cli.py`).

## 3. Domain Experts, Knowledge Acquisition, and Knowledge Engineering
Edward Feigenbaum framed **knowledge engineering** as the discipline of eliciting domain expertise from human specialists and encoding it into inspectable rules ([Feigenbaum, 1977](https://ijcai.org/authors/edward-a-feigenbaum/)). Because experts rely heavily on tacit judgment, translating that judgment into consistent rules remains the classic **knowledge acquisition bottleneck**.
