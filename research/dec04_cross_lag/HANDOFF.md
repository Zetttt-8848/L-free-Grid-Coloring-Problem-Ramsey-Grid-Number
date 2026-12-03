# Weighted matches across lags give a four-color upper bound of 21,940,916

**Theorem.** Every coloring with at most four colors of the entire square of side 21,940,916 has a monochromatic directed equal-leg L. This improves 21,944,828 in the sibling dec04_joint package by 3,912.

## Local color density

Fix the main diagonal word z of a hypothetical proper square. Every set of positions of a single color has a properly ternary-colored strict source, by excluding the common diagonal color at each completion. More generally if A has an r-color proper strict source, its pairs of any fixed positive lag split by their completion color into r sets with an (r-1)-color strict source. Indeed two completions of color e exclude e at the cell formed by taking the translated later abscissa and the earlier ordinate. In the binary case the two resulting sets are Golomb. For a one-color strict source any two equal positive differences force a monochromatic L, so a set with a one-color proper strict source is Golomb.

For a Golomb set in s positions use the verified elementary upper cap from dec04_joint/golomb.py. Given a cap C_(r-1)(s), any r-source set of k positions in that interval has difference multiplicities at most gamma=r*C_(r-1)(s). Sliding a uniform window of length w gives total convolution mass wk and squared mass at most wk+w(w-1)gamma. Cauchy yields w k^2 <= (s+w-1)(k+(w-1)gamma). Taking integer roots at all 17 widths in verify.py gives the cap C_r(s). This applies to every translate and either order of an interval, since reflecting the coordinates leaves the cardinality estimate unchanged.

Let c_d be the decreasing positive correlations of the quartic window of support T=35,990 defined in dec04_joint. Give each outer lag 1<=d<T probability c_d/sum(c_d). For every fixed u in the left boundary, the number of matches z_u=z_(u+d) in the first s positive lags is at most C_3(s). At the right boundary fix the other endpoint v and use z_v=z_(v-d) with the same cap. All these indices exist in the used end bands because n exceeds 2*200B+T. Abel summation with c_T=0 gives the following common upper bound on the probability of a match at each anchored position:

    theta = sum_{s=1}^{T-1} (c_s-c_(s+1))*C_3(s) / sum_{d=1}^{T-1} c_d
          = 34418616831487952029178041553849042030628301 /
            54084474012895260902618269179967132524649830.

## Pooled endpoint variance

For each lag d let p_d=n-d and partition the matches into the twelve disjoint binary-source sets A_(d,l) as in dec04_joint/HANDOFF.md. Use the six inherited discrete windows of width B=1930. Average uniformly over l, over the window row with the original probabilities, and over d with the probabilities just defined. Write k for the joint mean cardinality and P for mean(p_d)+B alpha.

For each row and anchored end position, W is the full-window mass of the available prefix in dec04_joint. At a left endpoint position, the mean over d of the total convolution mass of the twelve classes is <= theta W, by summing the pointwise match probability bound with the nonnegative row weights. For a right endpoint position the natural reversed start is p_d-1-i; its matching diagonal partner is n-1-i, independent of d, so the right-end version of exactly the same probability bound applies. The physical coordinates at the right vary with d, but the compared H value and W are fixed in the reversed end coordinates. The end bands are disjoint.

For any individual lambda>0 used for all d and l, pointwise Jensen now gives a joint squared shortfall at least max(0,H-theta W/(12 lambda))^2. Summing the restricted positions and the row probabilities is legitimate since omitted squared differences are nonnegative. Coverage still gives the joint upper bound E-2 lambda k+lambda^2 P for the residual norm. Write a_0 for the inner zero-lag correlation, a_h for its positive lags, Q for the certified Golomb cap in the sibling package, and

    V = mean_d 2 sum_{h=1}^{200B-1} [Q(p_d-h)+Q(p_d-h-1)] a_h.

Then E <= k a_0+V by the two disjoint Golomb fibers of one binary source.

The outer four-color window inequality implies k >= K, where

    K = (mean_d(p_d) - 3 n c_0/(2 sum_{d>0} c_d))/48.

Test lambda=k/(P-D). For D=3900, both decisive sides have P>D and K>0. Taking theta*(P-D)/(12 K) as an upper bound on theta/(12 lambda) proves the required shortfall >=D, by either direct sums at the test scalar or summing positive arithmetic progressions with a weaker scalar. Consequently k^2 <= (P-D)(k a_0+V). Its right side is affine in k and V is positive. Since the positive root is the only positive zero of the resulting quadratic, a positive value at K excludes every k>=K.

At n=21,940,916 the exact rational K^2-(P-D)(K a_0+V) lies between 780 and 781. At n=21,940,915 it lies between -4076 and -4075. Both full fractions are recorded in verification.txt and independent.txt. The scaling differs from the quartic integer margins in the previous package because the present contradiction uses the inner quadratic after the outer lag average.

## Verification, scope and restart

From this directory run:

    python -B verify.py
    python -B independent.py

The only dependency is the sibling dec04_joint directory accepted in PR #25 at main commit f717a5d2a5aacd76c5b73f69aa47d43d954670b6. The first verifier rechecks the six exact tables, all Golomb thresholds, the density cap and both contradictions. The independent program uses integer local cap tests, direct endpoint sums, packed integer convolution, and incremental updates of the inner energy. The critical packed input has SHA-256 bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb. No external software or hidden solver run is required.

**Research card.** The single-lag proof lets every starting position match with probability one at all lags. Retaining the same anchored color and averaging over lags first replaces that upper bound by theta. The discriminating test was whether local ternary-source caps yield a positive full-square contradiction after using a common scalar. They do at the stated side. The bound needs nonnegative row entries, disjoint left/right bands, and an actual main-diagonal word shared by all lags. Status is proved. The exact Ramsey number remains open. The next trial uses newly optimized comparison tables with the same anchored match-density estimate, pricing their explicit coverage deficits jointly.
