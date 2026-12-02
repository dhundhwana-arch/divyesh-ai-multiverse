# 06. Expert Systems vs. Other Paradigms, Applications, and Limitations

## 1. Comparison Across AI Paradigms

| Paradigm | How Knowledge Is Stored | Explainability | Best Fit |
|---|---|---|---|
| **Ordinary Rule-Based Code (`if/else`)** | Hardcoded in control flow | Low (mixed with app logic) | Simple, static branching |
| **Expert Systems (`AI-004`)** | Declarative KB separate from inference engine | High (native `WHY`/`HOW` traces) | Auditable troubleshooting, compliance, advising |
| **Machine Learning / Deep Learning** | Statistical weights learned from data | Low–Medium (post-hoc) | Perception, noisy patterns, large datasets |
| **Modern Hybrid / Neuro-Symbolic Systems** | Neural front-end + symbolic rule/policy engine | High on policy layer | Combining unstructured inputs with strict guardrails |

## 2. Historical Applications, Strengths, and Failure Modes
- **Applications:** Technical troubleshooting, IT/hardware configuration, academic advising, industrial fault triage, and compliance auditing. *(This repository's lab uses a developer Python/network troubleshooting domain and does not provide medical, legal, or financial advice.)*
- **Failure Modes:** Brittleness at domain boundaries (no graceful degradation outside written rules), high maintenance cost for thousands of rules, and over-reliance on uncalibrated confidence heuristics.
