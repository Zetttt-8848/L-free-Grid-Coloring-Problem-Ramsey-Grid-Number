# Simultaneous six-cell constraints on side 137

At the placement and coupon prices of PR 30, every possible use of the
proper four-corner, six-cell configurations below leaves a deficit of at
least 1,577,575,365,335/16. A concrete disjoint packing improves the actual
score by 24,140,208,397/16, leaving margin -2,104,523,622,296/16. The
unconditional side remains 138. This result tests new upper inequalities
on physical corners, independently of lower pricing on T14.

## Model and actual gains

On S137 let the four corners of a translated and d-dilated lower six-cell
triangle be the three unit corners based at (0,0),(1,0),(1,1) and the
double corner at (0,0), in coordinates before translation/dilation. Denote
the four possible proper outcomes of each L by rainbow or equality on
the horizontal, vertical or diagonal pair. Its scores are the signed
price r_e and the three clique charges q_eH,q_eV,q_eD from PR 30.
Their maximum is paid in the original upper score. The lower and upper
numerators there had gap 2,128,663,830,693 at denominator 16.

A four-star cannot have exactly three rainbows. One proof views the six
cells as the edges of K4 and each L as the three incident edges at a
vertex. If three vertices see every color, incidence parity forces the
last one to see each color once. With the other three rainbow indicators
positive in the residual score and the fourth negative, pay a nonnegative
price no greater than any of the four absolute effective residuals for
the inequality R_a+R_b+R_c-R_e <= 2. This gain in the ceiling equals the
price, with residuals updated after each payment. Of 419,220 stars,
246 initially have this sign pattern, and 234 nonzero coupons gain
67,008,380/16. More generally, every such linear inequality is satisfied
simultaneously by fractional R_e=2/3 on positive effective residuals,
zero elsewhere. Even optimizing all of them therefore gains at most
74,858,623,803/48. Here the effective coefficient is r_e-max_k q_ek.

For a stronger test, enumerate all 3^6 six-cell color assignments, discard
any containing a monochrome on these four Ls, and retain their 72 distinct
joint outcome patterns. For each star take the largest of the 72 joint
scores and subtract it from the sum of the four separate maxima. This
difference is a valid saving. There are 1,448 stars with nonzero saving.
Greedily choose stars in decreasing saving, disallowing reuse of any
physical L (sharing a cell is allowed). The 842 selected stars give the
claimed gain of 24,140,208,397/16. This is a separate replacement of the
same maxima, so the two gains have not been added.

## Upper limit even for all constraints on these stars

Write d=m*2^k with m odd. All four Ls of one star have the same odd part
and all six cells have the same residue pair modulo m. Thus every such
star lies entirely in one group (m, x mod m, y mod m). In each group we
can choose *any* of the four outcomes and assign it to every corner
simultaneously. Indeed on that residue lattice with quotient coordinates
X,Y, color by X+Y, Y, X, or X-Y respectively modulo 3, for outcomes
rainbow, horizontal equality, vertical equality and diagonal equality.
The quotient step is always a power of 2, hence nonzero modulo 3.
Each choice comes from a genuine proper coloring of every edge in its
group. Different m are permitted different colorings in this relaxation.
The same physical L has only one m and residue pair, so no outcome is
assigned twice. All intersecting stars agree on their shared L outcomes.

For each physical L subtract its four channel scores from their maximum
to obtain nonnegative losses. For each group add these four-vectors and
choose its smallest entry. Their sum is 551,088,465,358/16. This feasible
integral assignment proves a lower bound on the maximized upper score,
and thus the uniform residual deficit claimed above. It even works for
all inequalities on whole groups that follow from proper cell labels in
that group. The argument does not impose a common coloring across distinct
odd parts. Mixed-scale constraints linking, for example, d and 3d can
evade the obstruction.

## Verification and restart

Status: PROVED for the fixed PR 30 prices and the stated relaxations.
The general group construction is analytic; the scores are exact integers.
From this directory run, with NumPy, Python 3 and assertions enabled:

    python prices.py PATH_TO_PINNED_DEC2_ROOT temporary-prices.npz
    python check.py temporary-prices.npz

The first command reruns the hash-pinned PR 30 verifier on its original
Dec 2 inputs (1780509ed6e066a80acdfea3d10382ae0dfcadcc) and captures
the checked per-L weights. Compare the second output with out.json.
The full arrays and the selected stars are deterministic from the
recorded inputs, so only their scores are stored. The original
implementation separately used the priced sparse-column matrix and a
different grouping accumulator. Neither computation treats the relaxed
assignment as a global S137 coloring.

Next inspect local configurations that couple distinct odd parts. A
ten-cell triangle contains physical Ls at d,2d,3d and can impose the
signed relations in ../dec04_signatures. A positive full-square margin
would still require valid joint accounting over overlapping placements.
