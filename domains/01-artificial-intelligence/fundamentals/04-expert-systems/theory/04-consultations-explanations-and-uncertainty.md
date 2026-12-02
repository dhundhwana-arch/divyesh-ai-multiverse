# 04. Consultation Sessions, WHY/HOW Explanations, and Educational Confidence Scores

## 1. Goal-Driven Consultations
Unlike batch forward chaining, a **consultation session** asks the user only for missing facts required to evaluate candidate rules for the target goal. In `projects/expert_systems_lab/cli.py --mode interactive`, the user can answer prompts or type `why` at any question.

## 2. Explanation Facilities: "Why?" and "How?"
Pioneered in MYCIN ([Buchanan & Shortliffe, 1984](https://www.shortliffe.net/Buchanan-Shortliffe-1984/Contents.pdf)), two explanation queries distinguish expert systems from black-box models:
- **"Why?" (`ExplanationFacility.explain_why`):** Reveals the active rule and goal chain motivating the current question.
- **"How?" (`ExplanationFacility.explain_how`):** Walks the actual `FiringRecord` audit trail backward from a derived conclusion to the base facts and rules that established it.

## 3. Uncertainty & Confidence Scores (Explicit Educational Boundary)
`code/inference_engine.py` propagates bounded scores in $[0.0, 1.0]$ using a simple heuristic:
$$\text{confidence}(\text{conclusion}) = \min_{c \in \text{conditions}} \text{confidence}(c) \times \text{rule\_confidence}$$

**Critical Caveat:** Like MYCIN's historical Certainty Factors, this is an **educational heuristic confidence score — NOT a calibrated Bayesian probability**. Combining correlated rules heuristically can over- or under-estimate true statistical likelihoods.
