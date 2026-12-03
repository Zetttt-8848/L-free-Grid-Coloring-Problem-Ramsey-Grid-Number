# Cross-lag coverage loss proves four-color side 21,933,546

**Theorem.** Every coloring of the square of side 21,933,546 with at most four colors contains a monochromatic directed equal-leg L. The preceding strongest archived bound at this checkpoint was 21,939,448. The present estimate saves 5,902 sides over that checkpoint.

## Joint accounting

Use the twelve disjoint binary-source completion classes per outer lag established in dec04_joint, and the quartic outer lag distribution c_d/sum(c_d) and anchored match bound theta from dec04_cross_lag. Let k be the cardinality averaged over the twelve classes and over outer lags, and let pbar be the mean of n-d. The outer inequality gives k>=K, with K as in dec04_cross_lag/HANDOFF.md. In particular, for each possible position z indexed from a fixed end, the probability of belonging to the union of the twelve classes is at most theta. At the reversed end the starting label p_d-1-z matches the fixed diagonal endpoint n-1-z. This is why the same estimate applies there.

Apply the comparison rows of dec04_coverage_dual to the convolution S of a single class with a mass-one row w, at integer block width B=2080. Let h denote the comparison row and N the excess of its expected squared norm above p. At every position z let delta_z be the positive part of one minus the expected coverage of a mark at z. The two end bands contain all such deficits and have fixed shapes, independent of p in the ranges used. This follows from the constant middle of h, the finite window support, and disjointness of the two end bands. In particular the two deficits indexed from opposite ends always refer to distinct positions. Let L be the upper bound on their total from the endpoint compatibility checker. It uses direct coarse convolution and linear interpolation of coverage across each of the B/4 physical offsets. The positive part of the linear interpolation is at most the interpolation of the endpoint positive parts, yielding its trapezoid bound.

Expected coverage summed over one set A is at least |A|-sum_(z in A) delta_z. Average first over the twelve disjoint classes and then over outer lags. At an anchored z only the union membership indicator remains and its lag average is at most theta. Consequently

    E <S,h> >= k - theta L/12.
    E ||h||^2 = pbar + N.
    E ||S||^2 <= k a_0 + V.

Here E averages the relevant lags, classes and rows, a_0 is the zero-lag autocorrelation of the replicated window, and V is the lag average of twice the positively weighted binary-source difference budgets. Those budgets use Q(p-h)+Q(p-h-1) from the Golomb split exactly as in dec04_cross_lag. No additional saving from the original single-lag endpoint discrepancy is used.

Cauchy gives

    (k-theta L/12)^2 <= (pbar+N)(k a_0+V).

The checker verifies K>theta L/12 and 2(K-theta L/12)>(pbar+N)a_0. Thus the difference of the two sides is strictly increasing for k>=K, and it suffices to test K. The measured certificate margin at side 21,933,546 has floor 4383; at the preceding side its floor is -381. Full exact rational values are in both verification records.

## Evidence and continuation

Both independently written calculations consume the two boundary filters with SHA-256 ca9195e2ed9ca7cb274aa9390464ec47a21a74222cd80d3efbdee85c0c1b9086 and the self-contained Golomb data with SHA-256 bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb. Run from this directory:

    python -B verify.py
    python -B independent.py

The first rechecks the Golomb premises and evaluates the comparison table by direct short convolutions. The second reconstructs those table coefficients and quartic correlations by exact nonnegative polynomial multiplication, sums markwise deficit interpolants, separately rebuilds the ternary occupancy capacities, and evaluates all energies by increments. The prerequisites are PR #25 (Golomb inputs and twelve-class geometry), PR #27 (anchored match-density argument) and PR #28 (comparison filters). All three are integrated into main. The comparison coefficient reported for the separate PR #28 argument is not used.

**Research card.** The earlier comparison proof bounded the cost of deficient coverage by allowing arbitrary positions to be active at every lag. The earlier cross-lag proof used the original coverage table. Here the anchored match probability multiplies each physical loss of the new comparison rows before applying Cauchy once. The discriminating test was whether the saved weighted loss could exclude a smaller full square. Status is proved. Stronger ternary interval caps and distinct minima inside inner fibers remain available for further joint accounting. The exact Ramsey number with three colors remains open.
