# E. Responsible AI

> **Epistemic Scope:** Risk categories and governance lifecycle stages are grounded in the [NIST Artificial Intelligence Risk Management Framework (AI RMF 1.0)](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf).

Responsible AI is not an afterthought — it is an engineering discipline integrated into problem framing, data selection, modeling, testing, and deployment.

## 1. Bias and Fairness
Bias enters through skewed historical data, unrepresentative sampling, proxy variables, or mismatched evaluation metrics. Mitigation requires measuring subgroup performance, auditing training and rule assumptions, and documenting known demographic or domain gaps.

## 2. Privacy
AI systems that ingest personal records risk data leakage, re-identification, or unauthorized secondary use. Engineers should apply data minimization, avoid unnecessary sensitive attributes, and use synthetic or anonymized datasets for education and testing.

## 3. Reliability
A reliable system behaves consistently across normal inputs, edge cases, and mild perturbations. In software engineering terms, this starts with strict input validation, deterministic reproducibility, and automated edge-case testing.

## 4. Explainability
Explainability is the ability to inspect *why* a system produced an output. Symbolic rules (`code/rule_based_system.py`), A* expansion traces (`code/heuristic_search.py`), and Bayesian expected utility breakdowns (`code/decision_under_uncertainty.py`) are inherently glass-box and auditable.

## 5. Safety
Safety engineering prevents harmful outcomes under failure, misuse, or out-of-distribution inputs. Safety controls include explicit bounds checks, fail-safe fallbacks, and refusal to automate decisions that exceed system competence.

## 6. Evaluation
Pre-deployment evaluation must test beyond average accuracy: inspect false positives vs. false negatives separately, stress-test adversarial or invalid inputs, and monitor post-deployment drift ([NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)).

## 7. Human Oversight
High-stakes systems require meaningful **human-in-the-loop** or **human-on-the-loop** review, clear override mechanisms, and unambiguous accountability so humans remain responsible for consequential decisions.

## 8. Limitations of Automated Decision-Making
Automated systems optimize the mathematical proxy they are given, not human values. Proxy misspecification (Goodhart's Law), unmodeled context, and silent failures mean full automation is inappropriate in high-impact legal, medical, and public-welfare decisions.
