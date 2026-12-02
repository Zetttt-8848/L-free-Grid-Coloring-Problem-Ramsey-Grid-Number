# Computational contract

Coordinates are zero-based rows (downwards) and columns (rightwards). A coloring
is a complete function f:{0,...,n-1}^2 -> {0,1,2}. It is valid exactly when

    not(f(r,c) == f(r+d,c) == f(r+d,c+d))

for every integer d>0 and 0<=r,c<n-d. There is no wrapping. Only this directed
orientation is forbidden. This is the orientation used in Section 3 and Figure 3
of Mammel, Smith, Yerger, arXiv:2502.05162v1. The abstract exchanges coordinates;
the supplied Figure 3 grid is checked against the Section 3 orientation.

The computational target is a valid 21 by 21 grid, if one can be found. The
primary engineering objective is better strategies for this family, measured
against matched baselines. A valid n by n grid implies R_3(L)>=n+1, because
restriction to a smaller top-left square preserves validity. A grid with even
one violating triple is not a construction certificate.

## Encoding

X[r,c,a] means that color a is available at cell (r,c). Each cell has an
at-least-one clause. The strict encoding also has all three pairwise
at-most-one clauses. Each geometric L and each color a have one negative
three-literal clause. Variable IDs are a bijection of (cell,color), optionally
ordered by constraint degree or a recorded permutation.

Strict encoding models correspond exactly to valid colorings. In the weak
encoding, a model can mark several colors true at a cell; choose any marked
color at each cell. This only deletes true variables, and cannot falsify a
negative L clause. Every legal coloring is also a weak model. Thus the two
encodings are equisatisfiable; a full independent grid check remains mandatory.

First-occurrence symmetry is used only with strict encoding. For a fixed cell
order, rename colors by their first appearance. This preserves every solution
orbit. Prefix variables represent whether a color has appeared, using a
bidirectional OR recurrence. Color a>0 is allowed only after color a-1 occurred.
No first-two-cells-must-differ constraint is imposed. No geometric symmetry is
imposed. In particular, transposition is NOT a symmetry of this fixed direction.

## Strategic searches

All repairs retain the complete strict CNF. Old colors are assumptions, never
permanent unit clauses. A nonempty assumption core rules out only that set of
frozen colors. Removing assumptions retains all original valid constructions.

Monotone repair releases cells chosen randomly, by geometric boundary incidence,
or by the actual color bans produced by frozen equal-color pairs. Learned clauses
are reused in one CDCL solver. The blocked score only changes ordering, not the
formula. Its score is recalculated from currently frozen cells.

Implicit hitting-set repair stores assumption cores. Each core must lose at least
one frozen color. A separate optimizer chooses a smallest set hitting collected
cores, allowing unnecessary earlier releases to be frozen again. This is an
adaptation of existing MaxSAT methods, not a new general SAT algorithm.
Optimality is over collected cores, not a certificate that the whole search is
globally optimal. A timeout adds no core.

Local search maintains the weighted cost of every possible single-cell recolor.
It follows violated triples and periodically increases their weights. Output is
the candidate with fewest unweighted violations encountered. It may be invalid.
Candidate mode explicitly allows such grids as assumption/phase seeds; it does
not weaken the final CNF or the independent verifier.

## Evidence and limits

SAT: serialize every cell and run verifier.py, which imports neither solver.py
nor pysat. It enumerates vertical point pairs and reconstructs the third point.
UNSAT without a separately checked proof: uncertified, no upper-bound update.
Timeout, conflict limit, round limit: unresolved. Backends may overshoot conflict
budgets; benchmark wrappers enforce total process wall time and include strategy
overhead. Interruption of a repair retains only the last completed checkpoint.

Cold searches, extension from a supplied smaller witness, and repair of a full
invalid candidate are DIFFERENT tasks. Compare strategies within each task using
the same input, backend and total budget. Never report a speedup from a timeout
as an exact ratio. Equivalent CNF permutations are not independent mathematical
problem families. Source hashes and archived source identify tested versions.

## Channels

C1 solver-assisted: implemented and experimentally tested. Weighted local search
is a heuristic proposal channel; its output still needs exact checking.
C2 explicit families: deferred; the requested focus is solver strategy, and no
new algebraic family has been established. C3 probabilistic existence: deferred;
randomized search runs do not establish a probabilistic existence theorem.

## Current certified gap (client date 2026-10-12)

| Quantity | Certified in this project | Evidence |
|---|---:|---|
| Largest valid size reproduced | at least 20 | inputs/paper20.json, independent verifier |
| Ramsey lower bound | at least 21 | published full witness; no new bound |
| Impossibility upper bound | not independently audited here | upper-bound manuscript is outside this computation |
| Exact gap | unknown | no certified impossibility computation in this run |

Literature source: https://arxiv.org/html/2502.05162v1#S3
Earlier local-search work: https://arxiv.org/html/2312.01159v1#S3
Backend API: https://pysathq.github.io/docs/html/api/solvers.html
