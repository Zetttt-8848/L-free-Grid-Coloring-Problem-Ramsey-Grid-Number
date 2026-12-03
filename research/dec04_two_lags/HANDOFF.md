# Pooling binary and Golomb fibers at two lags proves side 21,927,573

**Theorem.** Every four-coloring of an entire square of side 21,927,573 contains a monochromatic directed equal-leg L. The preceding pooled coverage bound of 21,933,546 improves by 5,973 sides.

## Two anchoring probabilities

Write z_i for the main diagonal color, and d for a positive outer lag. As in dec04_joint, the matched starts with z_u=z_(u+d) partition into twelve disjoint sets A_j(d), each admitting a proper binary strict source. Fix one such source coloring on each set. At every positive inner lag h, the starts of h-pairs of A_j(d) split by their binary completion color into two Golomb sets. All twenty-four sets at this d,h are disjoint because their parent sets are disjoint and a start has a unique completion color. The parts may be empty.

Set T=44,000. For 1<=i<=T take v_i=i(T+1-i)((T+1)^2+i(T+1-i)) and let C_d be the autocorrelation at d, with v extended by zero. Give d>0 probability C_d / sum_(d>0) C_d. The quartic convolution inequality for the four diagonal colors gives

    k = mean_(d,j) |A_j(d)| >= K = [n-mean(d)-3 n C_0/(2 sum_(d>0) C_d)]/48.

At any fixed left anchor u, and at a right anchor indexed from the opposite endpoint, the matching event has probability <= theta, as in dec04_cross_lag. The value used here is the weighted sum of the ternary prefix caps C_3(i) against the decreases of C_d. It is evaluated for the new width and coefficients. The proof at the right fixes u+d=n-1-i. Exact decreasing positivity of C_d is checked.

Independently draw h>0 with probabilities proportional to a_h, the replicated window correlations at width B=2152. Given any fixed d and any fixed anchor x belonging to A_j(d), the weighted probability that x+h also belongs to A_j(d) is <= eta. Indeed among 1<=h<=s there can be at most C_2(s) such partners, since they lie in a translated interval of s positions of that binary-source set. The same bound applies to x-h by looking backwards. The correlations may increase at some lags. Summation by parts yields the valid estimate

    eta = sum_{h>0} max(0,a_h-a_(h+1)) C_2(h) / sum_{h>0} a_h.

Discarding negative increments is valid because prefix counts are nonnegative. The elementary caps C_2,C_3 are proved by the recursive uniform-window inequality in dec04_cross_lag. At a fixed left anchor x, membership of one of the twenty-four Golomb fibers first requires x to be a matched diagonal position at d. Its parent A_j(d) is then unique, and a second endpoint x+h is required in that same parent. Therefore the joint membership probability is <= theta eta. At a right anchor at depth i from the end of the Golomb interval of length n-d-h, write x=n-d-h-1-i. Then x+h=n-d-1-i is the potential parent and x+h+d=n-1-i is fixed. Conditional on d, use the backward h estimate. This proves the same product bound at the right end. Independence is used only for sampling the lag weights; no independence of the actual color or membership events is assumed.

## Comparing both levels to explicit rows

The mass-one windows are the six rational rows of G with probabilities pi in the dec04_joint input, replicated at width B or B_G=16,380. Their expected correlations are a_h for the first width and b_t for the second. For any of the comparison filters, dec04_coverage_dual defines its expected squared norm p+N on p positions and computes L, an upper bound on the total positive coverage deficit from both ends. A mark at position z has expected coverage at least 1-delta_z, where delta_z depends only on its depth and end throughout each end band and is zero in the interior. Both levels check sufficient space between end bands. Expected coverage in A therefore loses at most the expected sum of delta_z over positions present in A. The derivation charges both end bands once.

At the first level use the pooled filters of PR #28 and average over j,d and the window row. As in PR #29, loss per set is at most u=theta L_B/12. If E_B denotes the averaged squared convolution energy, Cauchy gives (k-u)^2 <= (n-mean(d)+N_B) E_B whenever k>=u. At this point keep the actual binary-source energy, expanding the square by lag. Define g as the equally weighted mean cardinality of a Golomb part, with d,h distributed as above and the twenty-four part indices uniform. Then the identity

    E_B = k a_0 + 2(1-a_0) g

holds **exactly**. The factor arises because there are two parts per parent and 2 sum_(h>0) a_h=1-a_0. No independent Golomb cardinality rounding or threshold table appears. The first inequality gives

    g >= G_req = [(K-u)^2/(n-mean(d)+N_B) - K a_0] / [2(1-a_0)],

because the right side as a function of k is increasing for k>=K on both tested sides (checked). K>u is also checked.

At the second level use deep_filters.json at width B_G and average over both lags, the twenty-four parts and the row. Using the newly proved anchored product, the comparison now loses at most v=theta eta L_G/24. The mean length is n-mean(d)-mean(h). Every Golomb part has positive difference multiplicity at most one; consequently its averaged energy is at most 1+(g-1)b_0 by normalization. A second application of Cauchy gives

    (g-v)^2 <= (n-mean(d)-mean(h)+N_G) [1+(g-1)b_0].

Both sign and monotonicity are checked at G_req. Substituting this lower bound for g yields a contradiction at side 21,927,573. The exact margin lies in [0.776042,0.776043); at side 21,927,572 it lies in [-0.252376,-0.252375). Both full rational values are preserved in verification.txt and independent.txt. A negative margin at the preceding side does not exhibit a coloring.

## Verification and research card

From this directory run:

    python -B verify.py
    python -B independent.py

The first checker verifies the inherited rational table data, the two comparisons and the successive increasing-branch tests. The independent checker recomputes the raw window autocorrelations, packs integer polynomial coefficients for both boundary filters, computes the inner shell cap by binwise prefix sums, and checks both final signs. The deep filter hash is 536857cda611d1558507d14f7c75e04352735386112c58c28caffdac2c9ba4e3. The outer pooled filter hash is ca9195e2ed9ca7cb274aa9390464ec47a21a74222cd80d3efbdee85c0c1b9086. The source window data are in the PR #25 input with hash bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb.

The original pooled and deepest filter arrays are candidate comparison functions. Their quality is decided entirely by the two exact programs. For discovery the deepest coefficients were rounded from a bound-constrained L-BFGS-B fit to six rational window rows (260 coarse columns, four sub-bins per column, 2,000 iterations, inverse price 14.3). That solver is not required for reproduction.

**Research card.** Previous estimates bounded each inner fiber by a size threshold before averaging. This discards the identity of the parent needed to form every h-pair. The discriminating experiment was to retain both lags and test the product-bound shortfall against the loss from foregoing separate integer floors. The original comparison rows did not close the gap; the explicit new rows do. Status is proved for a full four-color square. The analogous passage is conditional for a sampling law depending on an actual coloring. The current proof uses independent, fixed lag distributions. Further improvements may come from joint local caps for the two endpoint colors and from reoptimizing the raw row mixture. The exact three-color value remains open.
