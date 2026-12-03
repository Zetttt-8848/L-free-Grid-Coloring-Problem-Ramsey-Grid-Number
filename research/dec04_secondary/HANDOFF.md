# An 81-shift inequality for twelve binary sources
Every four-coloring of the full square of side 21,944,798 contains a monochromatic directed equal-leg L. This improves the integrated 21,944,828 result at f717a5d2a5aacd76c5b73f69aa47d43d954670b6 by 30. The same integer test at side 21,944,797 has negative margin. The exact three-color problem remains open.

## The new inequality
Take twelve pairwise disjoint sets A_i in [0,p), each admitting a proper binary coloring of its strict source. At a positive secondary lag h, count all pairs u,u+h in the same A_i. Within each A_i the starts split according to the binary color of (u+h,u). Each part is a Golomb set by the strict-source fiber lemma. Across the twelve parents all 24 sets are disjoint because a start determines its parent and binary label. If Q(v) bounds Golomb occupancy in v positions, their distinct minima bound the total by U(h) = sum over j=0,...,23 of Q(p-h-j). An empty class can be charged to any unused rank. Only positive arguments occur here.

Let L be a threshold at which Q increases from k-1 to k. Assume the adjacent thresholds are more than 2S positions away, with S=81, and that the complete interval of lags from p-L-S+1 to p-L lies within the priced range. Put e=p-L+1 and write h=e-s, 1<=s<=S. Then U(h)=24(k-1)+min(24,s). A class of size k must start in the first s positions since its span in positions is at least L. Its first start i witnesses a parent-label match P_i=T_(S-s+i) in words P taken at 0,...,S-1 and T taken at e-S,...,e-1. An unused position may be assigned an arbitrary parent label, which only enlarges the upper bound. Each of the twelve parent labels can account for at most two classes in one shift. Thus the excess above 24(k-1) is bounded by M_s, the number of matches after retaining at most two per label at shift s.

Fix any realization of those retained matches. Classify i as early if it is among the first eight occurrences of P_i in P. At column t-1 of T the early matches across all shifts come from i<t and the single label T_(t-1), hence number at most min(8,t). For late matches at shift s, let h_c be the label counts in the first s letters of P. At most sum_c min(2,max(0,h_c-8)) matches can count. If y late matches count, at least ceil(y/2) labels contribute and s >= y+8 ceil(y/2). Thus y <= min(24,2 floor(s/10)+max(0,(s mod 10)-8)). Summing the column and shift bounds gives

    sum_s [min(24,s)-M_s] >= 448.

The loss at each shift is nonnegative. Consequently the weighted sum of pair counts saves at least 448 times the least correlation weight in the block. Threshold separation prevents double counting. This estimate uses parent-label agreement before the two Golomb classes are counted. A triangle bound on a binary source does not by itself apply to these twelve parents.

## From sources to the square
Assume a proper full square at side n. At outer lag d classify equal-colored main-diagonal pairs by their original color and the distinct color of their physical completion. These twelve sets have proper binary strict sources and are disjoint in p=n-d positions, as proved in ../dec04_joint/HANDOFF.md. Their combined cardinality is K. For each, apply the square-norm window comparison at block width B=1850 and a common positive scalar. Adding the twelve inequalities and applying pointwise convexity to the boundary shortfalls gives the inherited discrepancy D=1811 whenever K >= 12*456500, p<=21945000 and p-1>=400B. The six rational window rows, exact coverage, Golomb thresholds and disjoint endpoint ranges are verified in the preceding package. Its data are embedded in the repository. There are no new external theorem inputs.

Write a_h for the mean autocorrelation of the normalized windows and H=200B-1. Let E(p) be the sum of a_h U(h) over 1<=h<=H minus 448 times the minimum a_h in each full threshold block above. Expanding the norms for the twelve parents now gives

    K^2 <= (p+B alpha-D) [12 K a_0 + 24 E(p)].

This follows by applying the discrepancy to their mean squared norm, whose diagonal contribution is (K/12)a_0 and whose off-diagonal contribution is at most 2E(p)/12, and multiplying by 144. This uses the lag savings only once. The checker takes the floor of the positive quadratic root M(p). It verifies that M(p)+1 is in the high-density regime, so the same cap holds for smaller K. Finally, four-color Cauchy on the main diagonal with the quartic window from the preceding checkpoint requires

    -3 n b_0 + 2 sum_{d=1}^{35989} (n-d-4M(n-d)) b_d <= 0.

The left side equals +310367739725188808737774990753332892598590224 at 21,944,798 and -659011513335518523414109516987925854388962800 at 21,944,797. Thus the first side is impossible.

## Verification and restart
Run `python -B check.py` and `python -B independent.py` from this directory, with assertions enabled. The former uses individual threshold contributions and a sliding minimum. The independent implementation builds the combined lag costs by adding piecewise linear functions over the physical p coordinates. It tests the rank inequality by integer dynamic programming. Both consume the verified input package from the preceding commit.

Research card. Earlier estimates forget the parent of a Golomb start after extracting its binary color. Restoring the twelve parent labels yields the 81-shift inequality proved above. Its cheapest test was the elementary rank-count bound, with the cutoff eight selected to improve on the 46-shift symmetric estimate. Status is PROVED for the stated full-square conclusion. The first intermediate test using only the 24 distinct minima reached 21,944,817, and the weaker 46-shift estimate reached 21,944,807. The proof makes no optimality claim for any of these tests. Next, test the same secondary-lag estimate inside a cross-lag outer discrepancy, checking whether the probability weights depend on h or on the individual A_i. The R3 obstruction requires separate source counts.
