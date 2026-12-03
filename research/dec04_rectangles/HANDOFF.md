# Bounding the matches at both ends of a diagonal interval

**Theorem.** Every coloring of the square of side 21,933,195 with at most four colors contains a monochromatic directed equal-leg L. The full rational margin, in the normalization of the pooled coverage test, lies strictly between 2705 and 2706. At side 21,933,194 it lies strictly between -2073 and -2072. The two fractions are in verification.txt. This improves the 21,933,546 checkpoint by 351 sides.

## Domain and inherited evidence

Assume a proper full square and write z for its main diagonal. For each outer lag d, the position u belongs to the union of twelve disjoint binary-source sets exactly when z[u]=z[u+d]. A color class in every contiguous interval of z has a proper ternary strict source. The source reduction, orientations, exact normalized window data and Golomb capacity thresholds are proved and checked in ../dec04_joint. The independently checked 81-shift secondary energy inequality in ../dec04_secondary applies to the twelve classes. The comparison tables and their coverage deficits are defined in ../dec04_coverage_dual. The single-endpoint cross-lag accounting was developed in PRs #27 and #29. These results are used with their original color scopes.

## Local capacities

Let A_s(p) be an upper bound for the size of a subset of p consecutive integers admitting a proper s-color strict source. Start at s=1 with the minimum of the elementary Golomb bound and the verified rank-neighbor bound. For s=2,3, the starts at a positive lag h split into s disjoint sets of the previous type. Sorting their minima bounds the number of starts by V(p-h)=sum_{j=0}^{s-1} A_(s-1)(p-h-j). Empty intervals contribute zero. For k marks and an integer rectangular window of width w, pointwise Cauchy on p+w-1 positions gives

    w^2 k^2 <= (p+w-1) [w k + 2 sum_{h=1}^{w-1} (w-h) V(p-h)].

Minimize the integer upper root over the thirty widths in local_caps.py. A cap for a larger span also applies to a smaller one by padding. Extending the interval by one increases occupancy by at most one. These operations give the explicit hereditary cap A=A_3 on all lengths through T=40500.

For i=1,...,T use the quartic window w_i=i(T+1-i)((T+1)^2+i(T+1-i)). Its nonnegative autocorrelations C_d decrease strictly, as checked at all lags. Put W=sum_{d>0} C_d, C_T=0 and sample d with probability C_d/W. For any fixed anchor u all prefix match counts against z[u+1],...,z[u+t] are bounded by A(t). Abel summation gives the baseline match probability theta=sum_{t>=1}(C_t-C_(t+1))A(t)/W.

## An interval of anchors

Fix g=5000 consecutive anchors I=[b,b+g), all with sufficient space to the right. For t>=g count all ordered matches (u,v) with u in I and u<v<=u+t. The common target interval is [b+g,b+t], of length m=t-g+1. Fill four histogram bins greedily to total x with maximum entry A(x), obtaining the nonincreasing vector H(x). It majorizes every color histogram of a diagonal interval of length x. Rearrangement and majorization twice bound matches in the common rectangle by H(g) dot H(m).

There are two disjoint fringes. The left fringe consists of all equal-colored unordered pairs internal to I, hence contributes at most sum_c binom(H_c(g),2) by convexity. At the external position b+t+i, 1<=i<g, only a suffix of g-i anchors can participate. At most A(g-i) of them have that external color. Write F for the sum of these two fringe caps. Thus the number of matches is at most

    U(t) = min(g A(t), F + H(g) dot H(t-g+1)).

For t<g set U(t)=g A(t). Their weighted mean over lags is at most Ubar=sum_t (C_t-C_(t+1))U(t)/W. The strict reduction g theta-Ubar can be credited on each such block, and the same argument on the reversed diagonal handles the opposite endpoint. At the credited locations the entire rectangle, including the largest sampled lag, is inside the host square.

## Charging blocks to the physical comparison table

Use B=2080 and the two checked pooled boundary filters of PR #28. At each physical distance z from either end, let ell(z) be the linear interpolation of the positive deficits at adjacent coarse knots. Convexity makes it an upper bound for the true positive deficit. The trapezoid sum L in the published table test is precisely the sum of this envelope. At each end partition the credited positions into consecutive aligned full blocks of length g. On a block take e as the smallest of all touched knot values rounded down to millionths, including the next knot beyond its last position. Then 0<=e<=ell(z) throughout the block. Price the residual ell-e by the single-anchor probability theta and the constant part e by Ubar. The total expected loss over twelve disjoint sets is bounded by

    theta L - (g theta-Ubar) sum_blocks e.

All comparisons are on the same upper envelope. The two ends are disjoint since p=n-d is larger than twice the priced edge width. The left anchor is fixed, and the right anchor after reversing the diagonal is also fixed as d varies. This matters because a right-end starting coordinate before reversal depends on d. The calculation tests the width and support against both values of n.

## Final inequality and independence

Let pbar=n-mean(d), N be the mean test-row squared norm in excess of p, and cost one twelfth of the preceding loss bound. Let k be the mean cardinality over lags and the twelve binary classes. The outer Cauchy inequality gives k>=K=(pbar-3n C_0/(2W))/48. The mean cross inner product is at least k-cost. One joint Cauchy inequality thus requires

    (k-cost)^2 <= (pbar+N) (k a_0 + V).

Here a_0 is the inner zero-lag autocorrelation. V is the outer-weighted mean of (2/12) times the sum of the positive-lag correlations of the twelve parents, with the 24 distinct minima and 448 missing starts on each full 81-shift threshold block as proved in PR #26. The rectangle estimate bounds the cross inner product while the 81-shift estimate bounds the squared convolution norm. They act on distinct sides of a single Cauchy inequality. Both sides use the same distribution on d. At each tested n the checker verifies K>cost and 2(K-cost)>(pbar+N)a_0. The contradiction at K therefore applies to all feasible k.

Run `python -B verify.py` and `python -B independent.py` from this directory with a standard Python 3 installation and assertions enabled. The second implementation uses sliding rectangular sums, physical interval-length updates, a carry-free integer convolution, direct calculation of endpoint coverage, and differences of the block bound to reproduce the same rational margins. SHA256SUMS identifies the inputs created in this checkpoint and the saved results. All inherited inputs are available in main. A separate review checked the fringe orientation, end reversal and the envelope subtraction.

**Candidate card.** The previous anchored estimate charged every position as if it could individually have the most frequent color in every future window. The common target rectangle couples the two histograms. The cheapest test compared capped histogram products plus their exact fringes against g times the old prefix bound. Treating the internal fringe only by individual suffix caps gave zero improvement for the tested block lengths from 200 through 6800. Counting internal equal pairs made the saving positive. Status is proved for the weighted full-square test above. It does not improve the three-color endpoint. Further gains require a joint certificate if changing the lag distribution or reusing covered positions.
