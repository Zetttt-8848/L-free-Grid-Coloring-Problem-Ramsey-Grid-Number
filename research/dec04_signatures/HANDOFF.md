# Two scales determine every ternary corner sum on the square

On a square of side n >= 4 put i=n-1-x, j=y and identify the colors
with F_3. Write X,Y for forward shifts in i,j and P_d=1+X^d+Y^d.
The corner with right angle at (i,j) has its arms at (i+d,j),(i,j+d).
Record U=P_1 f, V=P_2 f at all valid origins. Then:

1. The image consists precisely of all pairs with P_1 V=P_2 U at
   every one of the (n-3)^2 valid origins.
2. All preimages of such a pair are a fixed f0 plus a+b(i-j), plus
   an arbitrary change at the isolated corner (n-1,n-1) and opposite
   changes t,-t at p=(n-1,n-2), q=(n-2,n-1). There are 81 preimages.
3. Every P_d f is determined by (U,V). On a proper grid its zeros
   are precisely the rainbows. A proper preimage exists exactly under
   the following test. Omit the single pendant L with arms p,q. For
   each other zero-sum L with 3 dividing d reject if the value at the
   right angle equals the value at the first arm in f0. Each remaining
   zero-sum L excludes the single slope b=(f0(i,j)-f0(i+d,j))/d in
   F_3. At least one slope must survive.

## Proof

The compatibility follows by commutation. To identify the kernel,
expand the following identity over F_3:

    (X-1)^2 = (Y-1-X) P_1 - P_2.

Interchanging X and Y gives the vertical identity. Therefore a kernel
element has zero second horizontal and vertical differences at all
origins 0 <= i,j <= n-3. Every row j <= n-3 is affine across its full
width and each column i <= n-3 affine across its full height. On the
union of those rows and columns the formula is a+b*i+c*j+e*i*j.
Indeed its four coefficients interpolate the bottom-left 2 by 2 block,
then the two bottom rows, each left column, and all other bottom rows.
Evaluating U=b+c+e(i+j) at (0,0) and (1,0) gives e=0 and b=-c:
all sites used lie in the union even for n=4. Subtract this plane.
Only the furthest 2 by 2 block can remain nonzero. The equation at
(n-3,n-2) kills (n-2,n-2). The equation there then gives f(p)+f(q)=0.
The last corner is isolated. The two cells p,q occur together in one
L and have no other incidences. Conversely the stated four independent
parameters lie in the kernel.

The image dimension is n^2-4. The (n-3)^2 compatibility equations on
(n-1)^2+(n-2)^2 entries are independent. In any nontrivial dependence
take the lexicographically first origin with nonzero coefficient. Its
unshifted V entry could only be canceled by a previous origin. Hence
the compatible space has dimension n^2-4 and equals the image.
Independent coordinates are the entire U field and the last row and
column of V: recurse from larger indices downwards to find the rest
of V.

The plane has zero sum at every scale and the corner adjustments also
leave all sums unchanged. Nonzero sum forces a bichromatic ternary
triple. For a zero-sum triple its first two entries agree exactly when
all three agree. The plane changes the horizontal difference by bd,
giving precisely the slope test. Finally choose t so the first pendant
arm differs from its center, which excludes only one of the three
choices. The isolated label is free. This proves both directions.

## Mixed scales on a single patch

The two color increments on a step-3 L follow from signed step-1 and
step-2 corner sums locally:

    (X^3-1) f = (XY-Y-X^2+1) U + (1-X) V,

with the vertical identity given by interchanging X,Y. This is the
preceding polynomial identity multiplied by X-1. Thus in any translated
patch with U constant on the six origins i+j<=2 and V constant on the
three origins i+j<=1 (nonnegative local coordinates), both increments
vanish. The step-3 L would be monochromatic. Every proper such patch
has a variation in at least one sum field. The same argument applies
after multiplying all coordinates and steps by any common positive
integer. The variation can occur among nonzero sums.

## Research card and reproduction

Limitation: independent line costs discard agreement at intersections;
rainbow indicators discard the sign of a nonzero sum. Mechanism:
two signed sum fields retain the complete coloring modulo the explicit
four-dimensional kernel. Status: PROVED, three colors, all n>=4.
The constraints still have to exclude every compatible pair at an
improved endpoint. The Ramsey bounds remain unchanged.

Run `python check.py` using Python 3 standard library, and compare
with output.json. An independent calculation builds literal incidence
matrices over F_3 and checks their ranks, compositions and cokernel
dimensions for n=4 through 16. A separate direct search over slopes
and boundary gauges compares with the criterion on 400 fixed-seed samples
and includes both successes and failures. The proof gives the unbounded
statement. No external theorem or finite catalog is needed.

Next test: vary the independent signature coordinates of a pinned near-
proper side-21 grid. Reconstruct the full fiber and try the slope filter.
A single signature change can alter many cells. For upper bounds project
the signed local increment constraints to inequalities on priced rainbow
indicators and check whether they strengthen a certified full-square score.
