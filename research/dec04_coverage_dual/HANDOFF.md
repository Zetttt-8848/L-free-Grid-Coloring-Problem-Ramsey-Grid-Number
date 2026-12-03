# A four-color upper bound of 21,939,448

Every coloring of the entire square of side 21,939,448 with at most four
colors contains a monochromatic positive directed equal-leg L. The exact
integer contradiction margin is **517635474272935020532417477945607822526040944**.
The same test gives **-477745099786619832061712666200860416289627216** at
21,939,447. The theorem improves the side 21,944,798 in PR #26 by 5,350 and
the side 21,947,741 in PR #20 by 8,293.

## Test functions with paid coverage deficits

The preceding proofs require a comparison table to cover every possible mark
in expectation. This proof permits a coverage deficit at individual positions
and pays it at most once across twelve disjoint sets. This permits a new pair
of optimized boundary tables. All deployed coefficients are exact integers.

Write A_1,...,A_J for J=12 disjoint sets in [0,p), each admitting a proper
binary strict source. Let K be their total cardinality and k=K/J. For row i
let w_i be its normalized mass-one window, H_i its new target table, and
pi_i the row probability. Put F(z)=sum_i pi_i sum_t w_i(t) H_i(z+t).
The mean squared norm E of the convolutions 1_{A_l}*w_i is taken over both
rows and sets. By expanding the nonnegative squared error against lambda H_i,

    E >= 2 lambda k - lambda^2 (p + N0) - (2 lambda/J) L,

where p+N0 is the expected squared norm of H_i and
L=sum_{z=0}^{p-1} max(0,1-F(z)). Indeed each occupied position occurs in a
single A_l and its actual coverage is F(z). The price of all occupied
deficits is at most L. Positive surplus may be ignored. If
N0+2L/(J lambda) <= B beta, lambda=k/(p+B beta) now gives
k^2 <= (p+B beta) E.

Here B=1952, beta=1649166/100000 and the tested range has
p<=21,939,448, k>=456,000. These imply 1/(J lambda)<=502/125=4.016.
The source step sizes below are positive and p exceeds twice the length of
a boundary zone. Empty classes are permitted. Only their mean must pass
the density check.

## Physical table and certificate

Start from the six nonnegative coarse rows G and probabilities of the
self-contained dec04_joint package. Divide G by 20 to obtain mass one,
then replicate each entry on B positions, dividing its value by B.
Divide each coarse bin into four sub-bins of width b=B/4=488. Denote the
800 sub-bin masses of the window by g_i, repeating each original mass
divided by four. The output array has exactly p+200B-1 positions, the
support length of the convolution of arrays of lengths p and 200B.

The central comparison value is one. At each end the first 1,040 sub-bins
instead use the entries of a row h_i. If gamma is the corresponding
integer filter divided by one million, then h_i[s] is half the coefficient
at s of the ordinary convolution of gamma and g_i. On the right use the
reversed window g_i and count sub-bins from the last output position.
Both filters in filters.json merely specify one exact choice of trial
function. No optimality property of the optimizer is used.

For a physical mark at distance jb+u from one end, 0<=u<b, its row
coverage is a convex combination of its coverages at jb and (j+1)b
with respective weights 1-u/b and u/b. This follows by splitting each
constant window sub-bin where it crosses the shifted boundary between two
table entries. At the right end, replacing z by p-1-z reverses the
output indices and exactly reverses the window. Hence all deficits depend
only on distance to the nearer end. Beyond the last boundary bin the
coverage is one. The endpoint zones in the comparison field and the mark
interval are both disjoint.

If delta_j is the positive part of 1-F(jb) from a given end, convexity
bounds the sum of all its physical deficits by

    b sum_j delta_j - ((b-1)/2) delta_0.

The independent checker computes the exact positive part after interpolation
at each actual phase; the primary checker uses this trapezoid bound.
The expected squared norm is the output length plus b times the sum over
both ends of the row-weighted h_i[s]^2-1. Direct rational calculation gives
N0<=27,300.130 and L<=609.011. The check uses the unrounded fractions
for the certified bound on beta. The reconstruction of the test functions and the endpoint checks need
no floating point packages.

## From the twelve sources to the full square

At a main diagonal lag d in a hypothetical proper four-colored square,
collect positions z with identical colors at (z,z) and (z+d,z+d).
Partition by that color c and the different color e at (z+d,z). Each
start belongs to exactly one of the twelve ordered classes (c,e). The
strict source of a class has a binary coloring: for u<v in the class,
the cell (v+d,u) avoids c by the two diagonal endpoints (u,u),(v+d,v+d),
and avoids e by (u+d,u),(v+d,v). Translating by (-d,0) gives the ordinary
strict source. Set p=n-d and write K for the number of matching starts.

At each positive inner lag t, the starts u,u+t in the same A_l split by
the binary source color at (u+t,u). Each part is a Golomb set by the proof below.
Across parents and labels all 24 sets are disjoint. Empty sets may be
placed after nonempty sets in order of first occurrence. The verified
Golomb occupancy bound Q(s)=4599+#{thresholds <= s} gives the aggregate
pair bound U(t)=sum_{j=0}^{23} Q(p-t-j).

For clarity, the fiber lemma can also be seen by nesting the strict-source
construction twice. Suppose a fixed-color part contains starts i,i+h and
j,j+h for i<j. In the translated strict source on the start set, all
strict pairs are of the *opposite* color: for any v>u in the part, the
endpoints (u+t,u),(v+t,v) force (v+t,u) to the opposite color. That
monochromatic strict source would itself contain the translate of
(j,i),(j+h,i),(j+h,i+h), with step h. This contradicts properness,
including when j=i+h. Hence positive differences in the part are unique.

Let a_t be the expected autocorrelation at shift t of the normalized mass-one
windows. Expanding their squared norms and applying U(t) gives

    K^2 <= (p+B beta) [J K a_0 + 2J sum_{t>=1} a_t U(t)].

The checker takes the positive quadratic root to obtain an integer cap M(p).
It verifies that M(p)+1 lies in the required mean-density range. This
proves the bound on every K because any larger K would also satisfy the
density assumption. Neither the 81-shift bonus of PR #26 nor any pooled
outer-lag deficit is used.

For the positive quartic window v_j=j(T+1-j)[5(T+1)^2+6j(T+1-j)],
j=1,...,T=35990, let C_d=sum_j v_j v_{j+d} with zero extension. For the
four colors on the main diagonal, form their four window convolutions.
The sum of their squared norms is at least one quarter the squared norm of
their sum, by Cauchy-Schwarz at every position. Expanding diagonal and
off-diagonal terms therefore requires

    -3n C_0 + 2 sum_{d=1}^{T-1} [n-d-4M(n-d)] C_d <= 0.

Both checkers obtain the positive contradiction margin above at 21,939,448.

## Verification, experimental scope and continuation

The prerequisite is the dec04_joint input and Golomb verifier integrated in
main by PR #25 (merge f717a5d2a5aacd76c5b73f69aa47d43d954670b6).
Its compressed input SHA-256 is
bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb.
The 24-class distinct-minimum argument also appears in PR #26, merge
835c886dd68f253b1e57d15075d2eb09f7e8f2fc. This packet proves it above.
From this directory with Python 3.10+ run

~~~sh
python -B boundary.py
python -B verify.py
python -B independent.py
~~~

The primary checker revalidates the Golomb table, expands the coverage cost,
updates adjacent capacities by threshold changes and multiplies packed
integers to obtain outer correlations. The independent checker reconstructs
the boundary filter and its adjoint by carry-free polynomial multiplication,
evaluates the positive parts after physical interpolation, derives all pair
bounds by a second prefix sum and obtains the outer correlations by ninth
degree finite differences. The finite difference formula holds because the
autocorrelation is a sum of products of quartics over an interval of affine
length, and is a polynomial of degree at most nine on these nonnegative lags.
The two implementations agree at both adjacent sides. All decisive checks
use only the Python standard library. Status: proved, computer-assisted.

A second filter pair is supplied for a prospective cross-lag use. Running
`python -B boundary.py --pooled` yields N0<=21,296.816, L<=1,572.360
and beta<=15.03157 if the loss term is multiplied by 0.637. That discount
is a conditional input for an aggregated inequality. The present proof
uses only the first filter pair and pays the full loss. The next task is
to justify that discount against the actual overlapping main-diagonal
positions with a common multiplier, and to verify the combined margin.

The side-21 three-color problem remains open. The boundary-dual method
applies to this four-color argument because its disjoint classes admit
binary strict sources, whose fibers are Golomb sets.
