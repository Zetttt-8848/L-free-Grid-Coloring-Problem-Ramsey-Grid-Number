# Mixed-step properness on translated ten-cell triangles

At PR 30's fixed side-137 prices, imposing all outcome constraints on
542 copies of T5 with pairwise disjoint physical Ls saves
43,268,878,769/16 and leaves a negative margin of
-2,085,394,951,924/16. This improves the analogous six-cell packing.
T5 couples steps d, 2d and 3d, so the odd-part invariant of PR 33 no
longer applies. All bounds on the three-color Ramsey number are unchanged.

## Mathematical argument and scope

Use the ten cells (x,y) with 0 <= y <= x <= 3. The ten physical triples
are ((x,y),(x+h,y),(x+h,y+h)) with x+h<=3 and h>0. Among the 59,049
ternary labelings, 17,316 are proper and their horizontal-equality,
vertical-equality, diagonal-equality or rainbow outcomes give 2,850
distinct ten-tuples. None of the four constant outcome patterns occurs.
The all-rainbow pattern is also impossible on the length-four bottom
row; the other impossibilities are included in the finite calculation.

For each admissible translation/dilation in the host square, the sum of
its separate outcome maxima is an upper bound on its best true joint
score. The difference is a valid saving. At denominator 16, all
276,390 copies give total individual saving 170,429,878,972. This is
an upper limit on what *any packing of disjoint copies* can save. It is
also an upper limit for a fractional packing whose total multiplicity on
each L is at most one, since each individual copy's multiplier is then
at most one. There are 2,868 copies with positive saving. Greedy ordering
by decreasing savings selects 542, totaling 43,268,878,769. The selection
can share cells, but never reuses a physical L. It is not claimed optimal.
Arbitrary joint optimization over overlapping copies is a different
relaxation and is not bounded by the sum-of-individual-savings argument.

The regenerated coefficients use the hash-pinned PR 30 lower placements,
caps, and clique prices. The independent numerical replay enumerates all
3^9 labelings with one cell normalized to zero on each of the selected
physical copies and checks disjointness and their 5,772 proper cases.
It gives the same savings as the fast pattern search. In particular it
does not assume that a maximizing outcome tuple is realizable.

## Separate restart control: reprice existing line cliques

A separate control keeps PR 30's lower placements and cap prices and
reoptimizes only its 8,099 nonnegative clique prices. For a clique with
floor b and old price p, a change delta earns b*delta and adjusts only
one channel at each of its distinct physical pairs. The upper maximum
at that pair is max(current+delta,other). The breakpoints are
other-current; the b-th smallest breakpoint, clamped to delta>=-p,
maximizes the concave scalar objective. Thirty deterministic sweeps
leave exact margin -1,699,821,800,418/16. Rebuilding the entire channel
array from the resulting prices checks this integer. The score agrees
with a separate JavaScript sorted-breakpoint implementation. The
ten-cell savings above were measured with the original coupon prices
and are not added to this control. Its score is a stronger negative
diagnostic and gives a fresh restart point.

## Reproduction

Use Python 3, NumPy, Node.js, the LF checkout of the pinned Dec 2
input commit 1780509ed6e066a80acdfea3d10382ae0dfcadcc, and a new
empty temporary directory WORK. From this directory:

    python ../dec04_joint_stars/prices.py INPUT WORK/prices.npz
    python prepare.py WORK/prices.npz WORK
    node search.cjs WORK
    python replay.py WORK/prices.npz WORK/t5chosen.json
    python reprice.py WORK/prices.npz INPUT

All search order and coverage are fixed by the sources. The temporary
integer-valued floating-point array uses little-endian Float64 storage;
its exact integer channel values and sums remain below 2^53. The output
records and SHA256SUMS are included. Status: finite and independently
checked improvements to a negative full-square score. A continuation can
apply the mixed-step constraints after recomputing the new per-channel
prices, or jointly optimize messages between overlapping triangles. The
remaining proof obligation is a positive full-square margin.
