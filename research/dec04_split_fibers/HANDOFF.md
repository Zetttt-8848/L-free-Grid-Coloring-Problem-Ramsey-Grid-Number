# At least eleven nonconstant residue classes in every proper side-21 square

**Finite-checked theorem.** Let C be any proper three-coloring of the full
zero-based 21-square for the directed L with cells (x,y), (x+d,y), and
(x+d,y+d), d>0. For at least eleven residues r modulo 26, C takes at least
two colors among the cells with x+3y congruent to r. The assertion also
holds with 3x+y by reflection in the anti-diagonal. The two counts concern
different partitions and cannot be added. In particular every such C has
cell-Hamming distance at least eleven from every word f(x+3y mod 26).
This is a necessary condition. No proper side-21 witness is known here.

## Research card

PR #22 certified the maximum proper side 14 for all moduli through 50 and
exhibited a side-14 witness with this particular projection. Its obstruction
to an entirely constant partition does not describe how a longer witness
must depart from the construction. Here each exceptional residue releases
all of its physical cells to arbitrary colors. The test is whether sixteen
of the 26 fibers can remain constant on S21. A failure in the quotient
would be sufficient but stronger necessary rules on the lifted physical
cells also apply. A satisfying template would require checking all 2,870
literal Ls. This test permits every choice of the underlying word on the
rigid fibers and uses no local71 assignments. A proof on this family alone
cannot change the upper bound for unrestricted squares.

## Proof and enumeration

For each physical L project its cells to their residues. There are 324
distinct unordered images with multiplicities and 311 distinct supports
after duplicate vertices are collapsed. A residue set that is everywhere
fixed to one color cannot contain any support. Conversely, avoiding all
supports is exactly the necessary condition on this one full fiber class
when the other two colors have yet to be placed. The cardinality histogram
of all independent subsets of these supports is

| Cardinality | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 or more |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Subsets | 1 | 26 | 312 | 1,990 | 6,047 | 6,179 | 1,094 | 0 |

Thus if sixteen fibers are fixed, their three disjoint color classes A,B,C
must have sizes 6,6,4 or 6,5,5 after sorting. If more than sixteen are fixed,
select any sixteen and discard the remaining commitments. For equal-sized
classes, sort their numerical bit masks, which only permutes color names.
The programs check every triple of pairwise disjoint independent sets of
these sizes.

Given a pinned set A of residues of one color, let F(A) be all physical
cells completing an L with two cells pinned to that color. If
F(A), F(B) and F(C) have a common cell, no color can be assigned there.
The surviving templates undergo repeated application of the same rule:
two singleton domains of the same color delete that color from the third
cell's domain. An empty domain proves infeasibility. No search decisions
are required on free cells. All 84 exceptional templates reduce to an
empty domain by these deductions.

| Fixed class sizes | Disjoint templates | After first common-cell test | After propagation |
|---|---:|---:|---:|
| 6,6,4 | 41,288,117 | 84 | 0 |
| 6,5,5 | 229,514,757 | 0 | 0 |

The physical interpretations of the two masks in a forced pair allow both
pinned cells to share a residue. This matters at lag 13. A relabeling of
the fibers does not change this obstruction. The orientation transfer
follows because (x,y) -> (20-y,20-x) reverses the three vertices of a
literal directed L, and the new projection is a translated negative of
3x+y. Every nonconstant fiber differs in at least one cell from any word
which assigns it a single color. This proves the Hamming consequence.

## Independent verification and restart

Run from this directory with Node.js 18+ or Python 3.10+.

~~~sh
node verify.cjs
python -B independent.py
~~~

The JavaScript program enumerates by inclusion or exclusion of each
residue with a newly completed edge test, computes forbidden physical
cells by scanning the Ls, and intersects three 441-bit masks. It then
uses a work list for propagation. The Python implementation builds the
independent layers by ordered insertion, computes forced sites from a
two-residue index, and filters possible third classes simultaneously
using bit sets of candidate masks. Its propagation performs whole
physical passes to a fixpoint. The two implementations reconcile the
histogram, both template counts and all 84 propagation outcomes. The
argument is a complete finite enumeration with elementary deductions.
It uses no SAT solver, floating point, input seed or external theorem.

The first remaining case has only fifteen rigid residue classes. For a
construction search that departs from the exhausted families, generate
three disjoint independent subsets of sizes 6,6,3; 6,5,4; or 5,5,5.
Reject forced-cell conflicts as above and examine the remaining physical
constraints before extending any survivor. This does not assert that a
proper coloring with fifteen rigid fibers exists. The research route's
remaining upper-bound gap is a converse: no theorem forces an arbitrary
proper square to have many rigid fibers of this projection.
