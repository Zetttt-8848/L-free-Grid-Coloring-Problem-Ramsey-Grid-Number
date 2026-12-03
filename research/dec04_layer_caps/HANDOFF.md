# Interval caps for nested lag samples

**Theorem (PROVED, computer-assisted).** Every coloring of the full square of side 21,927,256 with at most four colors has a monochromatic directed equal-leg L. This improves 21,927,573 by 317 and the starting checkpoint of 21,947,741 by 20,485.

## Full-square reduction

Assume a proper four-color square of side n. Use the source and disjointness proof in [the joint occupancy theorem](../dec04_joint/HANDOFF.md) and the two exact energy comparisons derived in [the two-lag theorem](../dec04_two_lags/HANDOFF.md). For each positive outer lag d the diagonal matches form twelve disjoint sets with proper binary strict sources. For a fixed d and a positive inner lag h, their same-parent pairs split into twenty-four disjoint Golomb sets. This is the four-color source reduction: each color class of the main diagonal has a ternary strict source. For the quartic outer window of length T=44,000 let C_d be its autocorrelations, M their sum over d>0, and draw d with probability C_d/M. Independently draw h with weights A_h proportional to the nonzero-lag autocorrelations of the first replicated six-row window (B=2152). The Golomb window width is 16,380.

The [rectangle theorem](../dec04_rectangles/HANDOFF.md) proves hereditary interval caps for each of these source types. Starting with the certified Golomb cap, apply its rectangular-window quadratic with the 30 stated widths, integer roots, padding and one-step growth. Compute the binary cap D(s) through s=430,399 and the ternary cap E(s) through T. All source-cap and coefficient inputs are verified in this repository. No assumed external classification of optimal Golomb rulers enters the bound.

## Inner weighted occupancy

Fix d and a potential endpoint x in one parent. Among h for which its mate x+h belongs to that parent, at most D(b-a+1) can lie in any interval [a,b]. All those mates lie in a translated interval of exactly this length. The argument also works for x-h. For any threshold y>0 form the set of positive lags with A_h>=y and let I range over its maximal contiguous components. The number of partners in it is at most both the sum of D(|I|) over components and D(length of their hull). For the empty set use zero. Integrating their minimum over y and dividing by the sum of the positive-lag weights gives a uniform upper bound eta on the conditional partner probability. This finite sum accounts for the rises as well as the falls of A_h. The primary calculation merges adjacent runs at descending weights. The independent calculation splits intervals at their minimum, accounts for each subtree over its height range, and locates the hull by prefix and suffix maxima.

## Charging both boundary tables

At a fixed depth i from the left edge, let m_i be the probability over d that the diagonal anchor is matched. At the right fix the outer endpoint n-1-i and look backwards. The single-anchor bound is
`theta = sum_(t>0) (C_t-C_(t+1)) E(t)/M`.
The block bound of the rectangle theorem gives, on every charged block J of g=5000 consecutive depths,
`sum_(i in J) (theta-m_i) >= Delta`.
It counts matches in the common target rectangle and bounds the two triangular fringes. The entire largest sampled window lies inside the square on each charged block.

For a comparison table let ell_i be the linear interpolation of the nonnegative coverage deficits at successive knots. It bounds the positive deficit from above. Write L for its total over both ends and e_J for the minimum on the touched knots rounded down to millionths. The charged blocks are disjoint. With P the sum of e_J over both ends, pointwise pricing of ell_i-e_J and the block estimate for the rest give
`sum_i ell_i m_i <= theta L - Delta P`.
The primary and secondary filters have different L and P and use this formula separately.

For the second comparison, at a fixed depth i the probability of belonging to a child is at most eta times m_i. Conditional on the sampled d the matched anchor determines a unique parent, and the h-bound applies to that parent. At right depth i the candidate child start is n-d-h-1-i. Its endpoint after the inner step is n-d-1-i and its outer diagonal endpoint is n-1-i. Thus reflecting both lags fixes the anchor before the d-average. The second table's whole upper bound is multiplied by eta, without assuming independent color events. The finite support checks ensure the end bands and their needed extensions fit.

## Contradiction

Let p=n-mean(d), q=p-mean(h)+N2, where N1,N2 are the verified table norm excesses. Let a0,b0 denote the two normalized zero-lag correlations. Let k be the mean size of a binary parent, and g0 the mean size of a Golomb child, uniformly averaging the twelve or twenty-four classes respectively. The outer convolution gives
`k >= K = (p-3n C_0/(2M))/48`.
The first boundary loss per parent is u=(theta L1-Delta P1)/12. By joint Cauchy and the exact binary-energy expansion in the two-lag theorem,
`(k-u)^2 <= (p+N1) [k a0 + 2(1-a0) g0]`.
The positive branch gives
`g0 >= G = ((K-u)^2/(p+N1)-K a0)/(2(1-a0))`.
The second boundary loss per child is v=eta(theta L2-Delta P2)/24. Uniqueness of every positive difference in a Golomb set and joint Cauchy require
`(g0-v)^2 <= q [1+(g0-1)b0]`.
Both verifiers test the positivity and increasing-branch conditions at K and G. Substitution gives a contradiction: the exact margin (G-v)^2-q[1+(G-1)b0] lies strictly between 0.280551 and 0.280552 at n=21,927,256. At n=21,927,255 the margin is strictly between -0.747853 and -0.747852. The latter sign only locates the limit of this test.

## Reproduction and research card

Run these commands from this directory in Python 3 with assertions enabled:

    python -B verify.py
    python -B independent.py

The saved fractions agree exactly. The independent program uses the same published Golomb seed/span routines and rational input files. It reconstructs the window correlations, capacity propagation, superlevel integral, both boundary tables, both block credits and the final contradictions separately. SHA256SUMS covers the new evidence. The packed input in dec04_joint has SHA-256 bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb. The filter hashes are listed in the two-lag handoff.

The preceding inner probability estimate discarded negative weight differences after a prefix bound. The new inequality uses the capacity of every translated lag interval and the joint rectangle estimate at both levels. Repeated equal heights contribute zero vertical width. Nonmonotone weights and reflected endpoints were explicit adversarial tests. Fixed independent lag distributions and deterministic uniform interval caps are hypotheses of the proof. A next test is to price the two-parent occupancy near each endpoint using actual parent-color histograms. That requires a joint inequality, since individual parent counts overlap across lags. The three-color upper endpoint and the existence of a proper three-color square of side 21 remain open.
