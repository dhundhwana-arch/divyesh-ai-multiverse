# AI-007 Exercises (Beginner, Intermediate, Advanced)

## Beginner
1. **Formulation:** Identify the variables, domains, and constraints for scheduling 3 speakers (`S1, S2, S3`) into 2 rooms (`R1, R2`) at `10:00 AM` where `S1` and `S2` cannot share a room and `S3` requires `R2`. Is it satisfiable?
2. **Trace MRV & Degree:** On Australia Map Coloring with no assignments yet and all 7 domains of size 3, which variable does `mrv_degree` pick first and why?

## Intermediate
3. **AC-3 Hand Trace:** Given $X \in \{1, 2\}$, $Y \in \{2\}$, $Z \in \{1, 2\}$ with $X < Y$ and $Z \ne X$, trace AC-3 step by step to find the final reduced domains.
4. **Modify Exam Timetabling:** Add a unary constraint to `examples/exam_timetabling.py` forbidding `Networks` on `Tue_AM` and verify whether a valid schedule still exists.

## Advanced
5. **LCV vs. Overhead:** In `experiments/compare_csp_solvers.py`, why did `BT + MRV + LCV` perform more `constraint_checks` than `BT + MRV` on 8-Queens? Explain when LCV pays off versus when it adds overhead.
6. **Tree-Structured CSP:** Prove why directed arc consistency from leaves to root guarantees backtrack-free assignment on any acyclic binary constraint graph.
