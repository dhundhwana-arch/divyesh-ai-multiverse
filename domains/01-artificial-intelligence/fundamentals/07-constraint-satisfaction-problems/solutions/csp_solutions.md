# AI-007 Exercise Solutions (Explained)

## Beginner
1. **Variables:** `S1, S2, S3`. **Domains:** `{(R1), (R2)}` (unary constraint restricts `S3` to `{R2}`). **Binary Constraint:** `S1 != S2`. **Satisfiable?** Yes — e.g., `S1=R1, S2=R2, S3=R2` (note: if all 3 speakers must be in distinct rooms at 10:00 AM, then 3 variables in 2 rooms becomes unsatisfiable by the pigeonhole principle).
2. **MRV & Degree:** All 7 regions tie on MRV (domain size 3). Degree heuristic breaks the tie by selecting **`SA`** because `SA` borders 5 unassigned regions (`WA, NT, Q, NSW, V`), the highest degree in the graph.

## Intermediate
3. **AC-3 Hand Trace:**
   - Revise `(X, Y)` under `X < Y` with $D_Y = \{2\}$: $X=2$ has no $y \in \{2\}$ with $2 < y$, so remove `2` from $D_X \implies D_X = \{1\}$.
   - Re-queue `(Z, X)` under `Z != X` with $D_X = \{1\}$: $Z=1$ has no support in $\{1\}$, so remove `1` from $D_Z \implies D_Z = \{2\}$.
   - Final domains: $D_X=\{1\}, D_Y=\{2\}, D_Z=\{2\}$.
4. **Exam Timetabling:** Adding `unary_constraint("Networks", lambda sr: sr[0] != "Tue_AM")` leaves 6 valid `(slot, room)` pairs for `Networks`; the CSP remains satisfiable (e.g., moving `Networks` to `Tue_PM`).

## Advanced
5. **LCV Overhead:** Computing LCV checks every candidate value against all unassigned neighbors' domains *at every node*. Without forward checking/AC-3 shrinking those domains, LCV performs many extra checks (`20,696` vs `2,438` on 8-Queens) without preventing late dead ends. LCV pays off most on tightly constrained graphs paired with propagation where picking a bad value triggers deep backtracking.
6. **Tree-Structured CSP Proof Sketch:** After leaf-to-root arc consistency, every parent $P$ keeps only values $v \in D_P$ that have at least one valid supporting value in each child $C$'s reduced domain $D_C$. Because a tree has no cycles, each child has *exactly one* parent; assigning $P = v$ forward from root to leaves guarantees every child still has at least one consistent value in $D_C$, so assignment succeeds in $O(n d^2)$ with zero backtracks.
