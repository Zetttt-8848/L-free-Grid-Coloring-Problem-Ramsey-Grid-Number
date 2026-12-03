# A universal eight-cell obstruction to one-color density proofs

**PROVED, computer-assisted.** On every finite square, including side 137, there exist mutually consistent one-color probability distributions on *every* subset of up to eight physical cells. Each local distribution is supported on corner-free subsets and gives every cell occupancy probability **53/158**, greater than one third by **1/474**. The same construction works on every finite subset of the integer plane. Among the moment families described below, `53/158` is optimal on every square of side at least four.

In particular, no nonnegative choice of weights on the cells, however concentrated at the boundary, can use the eight-cell one-color marginal relaxation to certify that the maximum weight of an independent set is less than one third of the total weight. The conclusion concerns that relaxation. Actual full-square independent sets, joint constraints on three distinct color classes, and constraints on nine or more cells can behave differently. The published three-color Ramsey interval is unaffected.

## A test against actual corner-free sets

An explicit [27-by-27 set](square27.txt) occupies 245 of 729 physical cells and contains no directed L. This exceeds the uniform one-third target by two cells. On the [15-by-15 torus](torus15.txt) an explicit set occupies exactly 75 of 225 cells and avoids every directed L of nonzero step, including steps that wrap. All of its translates restrict to valid sets of the side-15 square. For arbitrary nonnegative boundary weights on that square, their mean weight is exactly one third of the total. These are actual sets and give small-side checks on proposed density inequalities.

## The local density construction

A one-color assignment on a finite set `S` is a subset `A` of occupied cells. It is allowed if `A` contains no triple `(x,y),(x+h,y),(x+h,y+h)` with positive `h`. The local relaxation chooses a probability distribution for every `S` of size at most eight. The marginal of any such distribution on a subset `T` must equal the distribution chosen for `T`.

For any `T` of up to eight cells prescribe its all-ones moment `M(T)`, the probability of occupying every cell of `T`. Set it to zero whenever `T` contains a directed L. Otherwise use the following numerator with denominator 1264, indexed by `|T|`.

| Size | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Numerator | 1264 | 424 | 128 | 36 | 10 | 3 | 1 | 0 | 0 |

For `A` contained in `S`, the probability of *exactly* `A` is the inclusion-exclusion sum

$$p_S(A)=\sum_{A\subseteq T\subseteq S}(-1)^{|T|-|A|} M(T).$$

If `A` contains a corner, every summand vanishes. Summing over the atoms that contain a fixed `U` gives `M(U)` by cancellation. Taking `U` empty gives normalization, and the shared moments on overlaps force consistent marginals. Thus only nonnegativity requires verification. It suffices to check eight-element sets in the plane, since smaller sets can be enlarged with distinct points and their induced marginals recovered. The construction on any finite host is its restriction.

For nonnegative site weights `w`, the local objective equals `sum(w) * 53/158`. One can also attain exactly `sum(w)/3` by mixing the distributions with the all-empty assignment, retaining them with probability `158/159`. This is a single-color feasibility statement, with no joint distribution on three full color classes asserted.

## Geometric verification

Any two distinct cells belong to at most one physical directed L. A horizontal pair determines the bottom edge, a vertical pair the right edge, and a diagonal pair of slope one the diagonal edge. The smaller and larger coordinates fix the third cell in each case. All other slopes are excluded. The triples induced on eight cells therefore form a linear three-uniform hypergraph, meaning that no pair of vertices is repeated in two edges.

There are 231,577 such labeled systems on eight vertices, forming 32 classes under vertex permutations. For each representative the verifiers compute all 256 atom numerators. Exactly ten representatives have a negative entry. All ten are geometrically impossible by the following exact test.

Assign distinct pairs of formal coordinates `(X_i,Y_i)` to the eight vertices. For each abstract edge enumerate the six assignments of its three vertices to the left endpoint `l`, elbow `b`, and top endpoint `t`. Impose the linear equations

$$Y_l=Y_b,\qquad X_t=X_b,\qquad X_b-X_l=Y_t-Y_b,$$

and the strict requirement `X_b-X_l > 0`. Eliminate the equalities. A branch is impossible when two listed points must coincide, a step vanishes, or two required positive steps become opposite positive multiples of each other. The algorithms prune only in these three circumstances. Every branch on all ten exceptional graphs is eliminated. Ignoring additional unlisted edges enlarges the search space, so these exclusions also apply to induced systems. The Python verifier reduces rational coordinate functions. The Java verifier uses integer elimination and compares primitive step vectors, enumerating triples and isomorphism representatives in a different order.

## Exact optimization within these moments

Suppose more generally that a corner-free `T` has moment `m_j` depending only on its cardinality `j`, that a set containing a corner has moment zero, and that `m_0=1`. [Eight physical configurations](sharp.txt), all contained in a four-by-four square, certify `m_1 <= 53/158` by a positive rational linear combination of atom inequalities. The data give the multiplier numerator and denominator, the occupied eight-bit mask, and eight coordinate pairs. Both checkers regenerate each atom from its physical triples. The combined coefficients of `m_0,...,m_8`, multiplied by 158, are exactly

```
53  -158  0  0  0  0  0  0  0
```

Hence the construction attains the largest singleton density in this family on every host containing this four-by-four square. Allowing the moments of corner-free sets to vary with their shapes permits further optimization.

## Independent reproduction

From the repository root, run with Python 3.10+ and JDK 17+.

```
python -B research/dec04_r3_density_marginals/verify.py
java -Xmx700m research/dec04_r3_density_marginals/Independent.java research/dec04_r3_density_marginals
```

The two standard-library verifiers exhaust the finite graph systems, eliminate all unrealizable negative classes, check the exact upper dual, and verify the two physical sets. [Python output](output.txt) and [Java output](independent.txt) agree. Floating-point linear programming was used solely to discover the integer moment vector and the rational multipliers. All evidence for the theorem is reproduced by the two exact verifiers. The local arithmetic-window and mixed-cell obstructions address separate tests on multiple colors. [Arithmetic-window obstruction](../dec04_r3_diagonal_gluing/README.md) and [mixed-cell obstruction](../dec04_r3_mixed_cells/README.md).
