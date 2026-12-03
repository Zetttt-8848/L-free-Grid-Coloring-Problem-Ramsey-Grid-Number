# A pairwise-independent obstruction at the side-137 cap prices

Base: December 2 checkpoint 1780509ed6e066a80acdfea3d10382ae0dfcadcc.
Scope: three labels on the full square. Status: PROVED for the relaxation
below. The Ramsey interval remains the inherited 21 through 138.

## Question and result

Can shared cells, and properness on every step in one dilation chain, close
the December 2 weighted gap by a universal lower bound on same-color pairs?
At the fixed upper triangle prices the answer is no, even allowing arbitrarily
chosen signed weights per pair, per direction, per L. For the ten-tier
score every such proof has deficit at least 1,041,819,783,674/16.
Changing the cap multipliers or the class of allowed witness colorings can
evade this obstruction.

## The pricing inequality

Let C denote the paid triangle-cap cost, e range over all directed Ls,
and r_e be the signed residual score at e. A proper L is either rainbow
or has exactly one equal pair p among its three pairs. Choose arbitrary
real q_ep. If every assignment in a relaxation containing the proper grids
satisfies sum_ep q_ep [p equal] >= D, the proper grid score has ceiling

    V = C + sum_e max(r_e, q_e1, q_e2, q_e3) - D.

Indeed add the equality charge to the residual rainbow score before bounding
each of the four outcomes and then subtract the universal lower bound.
This includes globally optimized equality charges on intersecting lines.
If any probability law in the relaxation has P[p equal]=1/3 on every pair,
then D <= sum_ep q_ep/3 by averaging. The maximum of the three charges is
at least their arithmetic mean separately on every e, whence V >= C.
The same conclusion holds under a sum of valid charge inequalities by
combining their coefficients first. This argument does not cover a joint
local maximum over several incident corners or additional upper constraints.

For side n=137, a cap at (x,y,m) has second origin
(n+1-m-y,n+1-m-x) if different. Each origin costs its saved price times
u(m)=binom(m,2)-(m-1)+floor((m-1)/3). The 22 prices cover 23 placements
and cost C=1,074,011,949,347. The original lower score is
979,535,174,654. The ten-tier lower score is 16,142,371,405,878/16.
Subtracting gives the asserted fixed-price barriers. At the original
positive residual weights, independent uniform cell labels already average
492,127,877,921 in the three-axis pair objective against the required saving
586,604,652,614. This universally valid expectation bound concerns the
relaxation. It imposes no properness at unrelated steps.

## Forcing an entire chain of step sizes

For all n>=1, s>=1 there is a probability law on ternary n-square colorings
whose labels on every two different cells are independent and uniform, and
in which every directed L of step s*3^k, k>=0, is bichromatic on every
draw. Thus the preceding pricing theorem still applies when the relaxation
enforces these constraints at all translations and all k simultaneously.

Use corner coordinates i=n-1-x, j=y. The two arm endpoints of an L with
right angle at (i,j) are (i+d,j) and (i,j+d). First take s=1. Over F_3
set P_ij=T^i(-1-T)^j. Take a uniformly random linear functional F on
polynomials of degree <=2(n-1) over F_3, and color cell (i,j) by

    F(P_ij) + (-1)^(i+j)    (mod 3).

Two distinct P_ij cannot be scalar multiples as their multiplicities at
the distinct roots 0 and -1 recover i and j. Evaluations of a uniform
functional on any two independent vectors form a uniform ordered pair.
The fixed shifts preserve that law. When d=3^k, Frobenius gives
1+T^d+(-1-T)^d=0. Consequently the sum of the three labels is just
-(-1)^(i+j), since d is odd. This is nonzero in F_3. A ternary triple has
nonzero sum exactly when two of its entries coincide and the third differs.
For general s, split the square into coordinate residue pairs modulo s.
Apply the formula independently on the quotient coordinates in each
resulting rectangle. Every desired L lies in one such rectangle and
different rectangles use independent random functionals. This proves both
properties including rectangular boundary cases.

## Verification, coverage and restart

From this directory run the following two Python 3 standard-library commands.
The inputs directory contains the two original JSON records from the pinned checkpoint. Its SHA256SUMS
specifies the two JSON digests checked after canonical LF normalization.

    python check_cap.py inputs
    python check_field.py

The cap checker recomputes each upper allowance by point counts on three
families of lines, independent of the cap discovery algorithm.
The field checker uses a backward Pascal recurrence in place of polynomial
evaluation. It enumerates all 2,187 boundary draws on the four-square
and counts all nine joint outcomes on every pair. The universal proof
above handles unbounded side. Outputs and file hashes are supplied.

Coverage in this lane: December 2 consumer handoff, cap, line and line
ceiling contracts, ten-tier JSON, cap JSON, transfer, check_limit, groups,
geometry handoff and side-138 README. The prior LP and finite catalog
refutations were not regenerated to establish this obstruction. This
checkpoint uses the pinned numerical lower scores only for the arithmetic
comparison and makes no claim of literature priority.

Candidate card: the original relaxation discards agreement at intersections.
This coloring law restores agreement and one full chain of properness
constraints while retaining pairwise independence. The finite check
discriminates failure of the construction at the first nontrivial dilation.
The argument eliminates this route at the stated fixed cap multipliers.
The exact next test is to couple step s with 2s in one properness constraint
system and to price a statistic involving several Ls jointly, or reprice
the cap costs until C is strictly below the lower score. Each change
escapes the stated obstruction; neither alone gives an improved bound.
