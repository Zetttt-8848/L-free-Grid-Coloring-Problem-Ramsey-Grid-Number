# Oriented rainbow support and integer pricing

Interval: **21 <= R3(L) <= 138**. Pinned base 5226efedc4ef78a7c383b042611d7987a669dd90. Scope: a proper three-coloring of T_m with 0 <= y < x < m. Indices enumerate x, then y, then positive step d, in increasing order. Work is independent of any four-color assertion.

## Checkpoint 1: a local rule applies to 834 candidate supports

Think of six physical cells as the edges of a K4. Its four vertices prescribe four L triples (the three incident edges of each vertex). If three stars are rainbow then the fourth is rainbow too: each color occurs exactly once on the first three stars. For any color its incidence parity across all four stars is even. The fourth star therefore has an odd number of occurrences of each of the three colors, hence exactly one of each. There is no properness hypothesis on this local implication. All 729 assignments and the exact proper K4 support-size histogram are checked by star.py.

There are 161 such physical unordered four-stars in T14. The geometric generator translates and dilates the six cells (0,0),(1,0),(1,1),(2,0),(2,1),(2,2), retaining all four directed Ls. Enumeration by intersections of all physical triples gives the identical list. For exactly three selected positions in such a configuration, its unselected position is impossible. This proves a family of 644 oriented forbidden assignments on supports (four masks per star). For any embedded T14 (integer dilation and translation), the identical inequalities hold in an arbitrary full proper square by restriction.

The December-1 seed S is stored in seed.txt. Among the seed and the 5,568 supports made by deleting one marked L and adding one unmarked L, exactly 834 satisfy the round-4 multiplicities and all translated T11/T12 floors. Every one violates one of the 161 implications. For a support of size 16, requiring each of three facet counts >=13 and their triple intersection exactly 7 forces all three facet counts to equal 13, with n0=n1=0 (use sum multiplicities <=2*16+7=39). This justifies the inexpensive eligibility test. In the exact two-swap shell with 7,245,360 distinct supports, 354,608 pass eligibility. Of these, 28,620 pass the four-star test, and 22,374 also pass all 15 translated T10 floor-one tests. The random-control experiment is a sample with replacement; it supplies no universal coverage claim.

## Checkpoint 2: a universal oriented inequality and an unresolved threshold

Let r_e denote the rainbow indicator on physical L e. **Every proper coloring of T14 satisfies sum_{e outside S} r_e >= 4.** No prespecified total, facet type or restriction on the colors of positions in S is needed. Consequently no other support obtained with at most three additions outside S can be realized, with arbitrary deletions from S. This includes the surviving two-swap support candidates of checkpoint 1.

The proof is a finite exhaustive computation. The literal checker visits the 91 cells in (x,y) order. Each physical L is examined exactly when its last cell (x+d,y+d) is filled. It rejects a monochromatic triple or a partial sum of off-S rainbows exceeding the budget. This partial sum cannot decrease. It branches over previously seen colors and the next unused color, so all words up to palette permutation have a unique first-occurrence representative. Every proper representative under the budget survives to a leaf, and every surviving leaf is valid by construction. At budgets 2 and 3 the exact leaf counts are both zero, with 10,716,462 and 63,628,853 nodes, respectively.

The independent checker fills rows in *decreasing* y. When assigning the right-angle site, it uses distance bits indexed by d along its left and upper rays. Coincident occupied bits for color c and proposed color c at their intersection yield monochromatic Ls. For proposed c, the other two colors can occur in either order; AND operations identify their common distance, and masking removes free S triples. This closes each L exactly once on the middle cell. The independent node counts are 10,753,208 and 64,688,701 and both exhaustive leaf counts agree. A budget-4 test hit the cap independently in both implementations. Its result is UNDECIDED. Exact T5 brute-force tests compare completion counts (including positive counts) across both implementations.

By restriction the >=4 inequality applies in every translated/dilated copy of T14 in the square, in each of the six inherited barycentric orientations. Nonnegative placement counts may multiply this inequality only if the corresponding load is charged on each physical L: overlapping copies charge the *same* host corner with accumulated weight. On the 480 fixed side-137 T14 rule columns, the companion consumer's joint_support.json finds a cheapest 15-corner set with at least 13 corners outside all six images simultaneously in every rule. Thus increasing the radius by one has zero demonstrated value in that direct pricing relaxation. No new full-square bound follows.

## Checkpoints 3-5: score-driven pivot

A single off-stratum rainbow for any complete weight sublevel set cannot improve one of these 480 prices by the tested single-stratum rule. A more general search tests higher thresholds with assumed total >=15. The five cheapest proposed sites meeting the predeclared selection order are already refuted by proper archive words (target_pilot.json gives the input word and orientation). Do not spend solver time on them.

In each proper T_m with 14 <= m <= 18, any translated unit T_s (s=11,12,13) is contained in a T14 by reducing its barycentric margins to total 14-s. Thus if that subtriangle has k rainbows its host has at least max(m+1,extension_floor_s(k)) in total. Minimize the cost of buying k inside and enough outside, using sorted weights separately, then maximize the valid lower floor over copies. The process gives +34,168 across all orders, using only inherited input tables (32,482 from order 14; 1,008 and 678 from 15 and 16). This is a numerical gain to one lower score only.

For T14, intersect the conditions for **all** translated T11,T12,T13 simultaneously, separately within total-count cases t=15,16,17,18,19,>=20. A row of the form B_i z >= b_i represents one local inequality on 364 rainbow indicators. A fixed t gives minimum translated T11/T12/T13 counts respectively (7,10,13), (7,10,13), (5,8,12), (5,7,12), (4,6,11), and (3,6,11) across those cases. These follow by contraposition of the pinned extension bounds, not by an additional experimental hypothesis. Include the old physical-directional and boundary inequalities in each case. Each nonnegative integer multiplier y_i credits y_i*b_i and subtracts y_i*B_i from the corner costs 1000*w. Buy the t cheapest adjusted costs, including *all* remaining negative costs in the >=20 case, divide the sum of credit and purchase by 1000, then round up (objective integer). This gives a rigorous lower bound for that case. Take the minimum over all six cases, then the maximum with the inherited per-column floor. LP only discovers prices. The unbounded-precision replay reconstructs actual triples, subtriangle inclusion, every adjusted cost, multiplicity and case result without SciPy or NumPy.

This certificate independently replays +38,712 on 165/480 T14 columns, superseding the full single-subtriangle T14 gain. With +1,686 at orders 15/16, fixed transfer lower score improves 979,535,174,654 -> 979,535,215,052 (+40,398). The placement multiplicity is twice the clipped canonical count; antidiagonal reflection permutes the entire family of subtriangle restrictions and the old boundary restrictions. The price on an image is therefore valid by transporting the proof for its canonical partner. The clique-cap upper score 1,284,963,651,427 would still leave a negative margin. The reweighted global experiment must reprice its own multipliers before importing any gain.

## Replay, limitations and restart

Run from this directory, no optimization flags for Python. C++17 and Python 3 standard library suffice for evidence replay. SciPy/NumPy are needed only to regenerate LP multipliers.

```sh
c++ -O3 -std=c++17 offseed.cpp -o /tmp/r3-offseed
c++ -O3 -std=c++17 replay.cpp -o /tmp/r3-goverif
PYTHONDONTWRITEBYTECODE=1 python star.py
PYTHONDONTWRITEBYTECODE=1 python shells.py
PYTHONDONTWRITEBYTECODE=1 python independent.py /tmp/r3-offseed /tmp/r3-goverif
/tmp/r3-offseed 14 3 120000000 < seed.txt
/tmp/r3-goverif 14 3 120000000 < seed.txt
PYTHONDONTWRITEBYTECODE=1 python targeted.py
PYTHONDONTWRITEBYTECODE=1 python target_pilot.py /tmp/r3-offseed
PYTHONDONTWRITEBYTECODE=1 python integer_lift.py
PYTHONDONTWRITEBYTECODE=1 python check_prices.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python simultaneous.py
```

Next discriminating question: can jointly pricing the *surviving physical source profiles* at order 13 inside each T14 host (using ambient-square offsets only when applicable), in addition to their counts, materially improve the high-value T14 columns? Start by running check_prices.py, then rank rules by placement-weighted slack under a hypothetical increase of one in the most active subtriangle floor and by the fraction of its source catalog with actually available extensions. This adds orientation information absent from both integer-lift tests. A budget-4 local rerun is lower priority given the joint-price diagnosis. Independent replay of final upstream consumer is separate from rebuilding inherited source catalogs.

## Checkpoints 6 and 7: binary incidence equations

Map the three colors to the nonzero vectors of F2^2. The XOR of three allowed labels is zero precisely when all three are distinct (two equal labels cancel and leave the third). Each coloring therefore defines a linear map from the binary space with one basis vector per cell to F2^2. It annihilates all incidence vectors of selected rainbow Ls and takes a nonzero value on every cell and every unselected triple incidence. This equivalence for rainbow indicators even holds on improper colorings; absence of monochromes is an additional obligation. In particular the intersection of the span of selected incidence vectors with the host's set of triple incidences is exactly the selected set: the rainbow support is a flat of the represented binary matroid. This contains the four-star implication as a four-row circuit. Over the quotient by the selected rows, the seven nonzero residues in a three-dimensional subspace cannot all be required nonzero, since any map into F2^2 has a kernel on that subspace.

binary_closure.py tests all 22,374 two-swap survivors, finding no further ordinary row-span exclusions. fano.py tests the first 128 of those survivors in deterministic ordered shell enumeration, finding zero seven-residue exclusions. W0 passes both tests. These are negative marginal-strength results for the finite tested families. They do not produce colorings or preclude a higher-order compatibility test; the complete integer coloring enumeration already excludes all these supports. Run both files from this directory with Python 3, after star.py and shells.py.
