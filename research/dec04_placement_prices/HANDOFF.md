# Side-137 prices for all 60,367 placement pairs

The verified three-color interval is still 21 through 138. At side 137 the
new lower and upper scores have common denominator 16 and numerators
17,807,796,255,558 and 19,936,460,086,251. The margin numerator is
-2,128,663,830,693, an improvement of 2,502,999,664,606 over the
ten-tier margin. This result is a verified pricing diagnostic.

## Repricing and verification

The pinned December 2 transfer at commit 1780509ed6e066a80acdfea3d10382ae0dfcadcc
supplies 60,367 nonnegative lower-score inequalities, each from a triangle
placement together with its antidiagonal image. Preserve its rule and
translation order. Give each its own coefficient t/16 from the attached
list. Of these coefficients, 48,101 are positive. Summing these valid
inequalities gives lower score J. Overlaps contribute accumulated weights
on the same physical L. For upper accounting, retain all pinned cap prices,
their paid cost C, and all saved line-clique coupons of total certified
equal-pair cost D. Write r_e for the new physical weight minus cap charges.
Write q_ek for the total coupon on pair k of L e. On a proper L exactly
one outcome occurs: rainbow, or one equal pair. Hence

    V = C-D + sum_e max(r_e,q_e1,q_e2,q_e3)

is a valid upper score. The first coefficient array was discovered by 40
deterministic sweeps varying individual t in [0,256], with progressively
narrower smoothing of the positive-part objective. Only the exact final
array enters the certificate. No optimality claim is made.

The verifier instruments the hash-pinned local-floor code at four weight
accumulation sites, then compares every physical score with its independent
signed-gap orbit sum. It recomputes all 8,099 clique charges, their savings,
the cap subtraction and the final maximum. The discovery path instead uses
a sparse column incidence matrix and exact incremental hard-score changes.

## An obstruction to all shared-cell pair charges at these new prices

The iid ceiling obstruction of PR 21 alone becomes inconclusive here:
J-C is positive. A stronger obstruction uses an explicitly listed partition
of some cells into 3,650 blocks of size two or three. On each block draw a
uniform injective assignment of ternary colors. Give other cells independent
uniform colors, independently between blocks. For each pair in an L let
p_ek be its equality probability. This is zero on pairs in a common block,
1/3 otherwise. Thus alpha_e = 1 - sum_k p_ek is the number of internal
pairs divided by 3 and is nonnegative. For any real charges q_ek, a
universal coupon D applying to all shared-cell ternary assignments satisfies
D <= sum_ep p_ep q_ep. For each e its maximum over the four outcomes is
at least their convex average with weights alpha_e,p_e1,p_e2,p_e3. Hence

    V >= C + sum_e alpha_e r_e.

The signed contributions from every L in the whole host are included,
also when its residual is negative. The explicit partition contributes
1,970,348,332,884/48, giving V-J >= 99,533,134,866/48. Consequently
no shared-cell pair-only coupon as above can prove side 137 at these
fixed lower and cap prices. The block assignments need not satisfy all
directed-L properness constraints. A coupon requiring further properness
conditions, a different per-corner maximum, changed prices, or a joint
multi-corner constraint is outside the statement. This is a proved
limitation of the indicated mechanism.

## Separate check at the old ten-tier prices

For each priced rule at order 11, 12 or 13, the old local lower evaluator
takes the smaller of the cheapest surviving catalog score and the sum of
the cheapest cutoff+1 weights. These orders have no local directional rays
in that evaluator. Even deleting every word in those catalogs could add
only 481,348,402,784/16, the sum of the ceilings minus the actual ten-tier
contributions (before the new placement repricing). Combined with the
previous fixed-cap pair obstruction, a deficit at least 560,471,380,890/16
would remain. This ceiling pertains to filtering at unchanged cutoffs.

## Reproduction and restart

Use Python 3, NumPy, assertions enabled, and the named pinned input checkout
with original LF bytes (on Windows use git -c core.autocrlf=false checkout).
From this package directory, replace INPUT with its absolute path:

    python verify.py INPUT
    python catalog_limit.py INPUT

Output should match out.json. Critical input hashes are in the pinned
upstream manifests. The two new certificates are in SHA256SUMS. Discovery
is optional. From an empty temporary directory, run prepare.py INPUT using
the absolute script path, then node discover.cjs 40 using its absolute
script path, then python find_blocks.py INPUT using its absolute script
path. The last discovery step also needs SciPy; only the explicit final
partition is required to verify the theorem. The binary intermediary arrays
use little-endian 32-bit integer and 64-bit floating-point representation.
All certificate verification uses integral operations.

Next try multi-corner upper constraints coupling properness and physical
rainbow indicators, or a new joint lower/upper price family. Retain these
coefficients as a warm start. A positive exact margin is still needed.
