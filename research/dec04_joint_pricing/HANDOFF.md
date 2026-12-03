# Joint lower-placement, triangle-cap and line-clique prices on side 137

The enclosed multipliers certify a lower score of 69,554,919,023,858/64
and an upper score of 72,995,754,530,801/64 on a hypothetical proper
three-coloring. The signed margin is -3,440,835,506,943/64 and the upper
to lower ratio is 1.049469334. The PR 37 ratio was 1.093906626. Measured
as V/J-1, the excess has fallen by 47.32%. The contradiction requires
J>V. The verified unconditional interval remains 21 <= R3(L) <= 138.

## Certificate

A physical corner e has vertices (x,y),(x+h,y),(x+h,y+h), h>0.
A proper ternary coloring has four possible outcomes on e, namely
rainbow, horizontal equality, vertical equality or diagonal equality.

1. The weighted lower score J uses 47,647 active inherited placement
   pairs and 3,088 additional placement pairs. Each pair consists of a
   lower inequality and its antidiagonal image. Each new placement
   specifies an archived rule, one of the six permutations of the
   barycentric corner coordinates, a canonical origin and its price.
   Its placement-specific rainbow count is valid at that origin. To
   derive the oriented weighted floor, the verifier checks the rotated
   weights directly against physical catalog profiles, unseen-profile
   cardinality bounds and all applicable weighted rays. For this new
   rule family it drops survivor identities after the placement-specific
   count has been established. It checks the reflected floor independently.
2. A cap of price p on a translated, dilated triangle of order m removes
   p from each hosted rainbow coefficient and pays p times the archived
   rainbow ceiling m(m-1)/2-(m-1)+floor((m-1)/3). The certificate uses
   112 active caps, all with unit dilation. The remaining physical
   rainbow coefficients are r_e. Total cap cost is C.
3. On a set of k line vertices forming a complete graph of admissible
   hosted pairs, a ternary coloring has at least
   b(k)=3q(q-1)/2+sq equal pairs, where k=3q+s and 0<=s<3.
   A clique of price p adds p to the associated equality channel on
   each of its edges and gives fixed credit p b(k). Summing yields
   channel prices q_e1,q_e2,q_e3 and credit D. There are 2,046 active
   inherited and 1,381 active newly separated cliques.
4. The individual-corner upper numerator
   C-D+sum_e max(r_e,q_e1,q_e2,q_e3) is 73,007,711,960,894.
   The 382 enclosed ten-cell triangles have disjoint physical corners.
   On each, direct enumeration of the 5,772 proper ternary words with
   first color zero computes the difference between the sum of isolated
   maxima and the maximum joint score. The resulting deductions add to
   11,957,430,093. Disjointness permits all deductions together.

All numbers in steps 1 to 4 are numerators over 64. The outcome inequality
can be checked by adding the true rainbow score and the priced equal-pair
counts, bounding the sum on each physical corner and then collecting its
fixed credits. No independence assumption about a triangle coloring is used.

## Search and interpretation

The search optimized V/J because every price can be rescaled. At a
current ratio lambda it minimized V-lambda J using coordinate updates
with decreasing hinge smoothing. It updated 60,367 original lower
prices, 8,099 original clique prices and 42,747 candidate upper caps.
The cap list included dilations 1 through 15 before geometric filtering.
For clique discovery it peeled line vertices at several trial prices,
then recomputed the coordinate price from sorted physical slacks.
The final lower-column search screened translated and permuted archived
rules on all admissible canonical origins against a smoothed corner
price. It added 30,289 candidate pairs. The final sparse witness includes
only positive additional prices. Discovery was heuristic and makes
no claim of an optimum. The weaker intermediate ratios were 1.054338269
after initial joint pricing and 1.052388165 after new clique separation.
These two intermediate ratios are search diagnostics. The enclosed
certificate verifies the final scores independently of the optimizer.

All 276,390 ten-cell copies were also screened at the final prices.
The search found positive savings on 1,663 copies with aggregate savings
25,035,700,478/64. That aggregate is an upper bound on what any fractional
packing of the individual copy savings can contribute at these prices,
since capacity one on each physical corner forces each copy weight to
be at most one. It falls short of the separate-corner deficit of
3,452,792,937,036/64. Run the optional scan below to verify this ceiling.

## Replay

Use Python 3 and NumPy. INPUT is a checkout of the original source commit
1780509ed6e066a80acdfea3d10382ae0dfcadcc with original LF bytes. The
December 2 branch contains it. From this package run

    python verify.py INPUT

The verifier reads the compressed price and triangle witness, replays
the pinned upstream local evidence, reconstructs physical and orbit
loads, checks every physical/orbit identity, recomputes the cap and
clique terms, checks the disjoint triangles and prints the integers in
replay.json. To rerun the exhaustive optional ten-cell scan, use an
existing temporary directory WORK and run from the same package

    python verify.py INPUT WORK/prices.npz
    python ../dec04_ten_cells/prepare.py WORK/prices.npz WORK
    node ../dec04_ten_cells/search.cjs WORK

The scan should report 276390 copies, 1663 frustrated copies, aggregate
25035700478 and a greedy gain of 11957430093 on 382 copies. The
six-orientation and translated-placement verifier uses the listed witness
only and requires no floating-point LP optimization.

The outstanding gap motivates inequalities that couple line equality
outcomes or additional lower floors. Individual ten-cell fractional
packing at these same prices has the checked ceiling above.
