# Pricing the physical rainbow supports of the ten-vertex triangle

The 45 cells of T10 support 120 directed Ls. In a proper ternary coloring,
exactly six individual Ls can be the only rainbow. Exactly 315 distinct
unordered pairs can be the entire rainbow support. The catalog accounts
for 12 and 1,182 palette classes respectively. The total numbers of palette
classes agree with the archived boundary-certificate counts.

On side 137, pricing these supports at the PR 44 weights and then packing
412 ten-cell triangles gives J=140,044,980,349,240/128 and
V=145,999,830,995,324/128. The signed margin is -5,954,850,646,084/128
and V/J is 1.042520986. The verified interval remains 21 <= R3(L) <= 138.
T10 in this note has 45 cells and order ten. The final packing uses T5,
which has ten cells and order five.

## Complete small-support classification

Order cells by x=0,...,8 and y=0,...,x. Order local Ls by x, then y, then
positive h with x+h<=8. The possible singleton indices are 46, 51, 65,
73, 87 and 90 (zero-based). The full pair table is in supports.json.
Each entry carries the count of palette classes for its precise support.

The checker imposes a rainbow outcome on the proposed support and an
exactly-two-color outcome on all remaining Ls. For every triple of cell
domains it tabulates all compatible assignments of the three colors and
removes unsupported colors. After reaching a fixed point it branches over
every color of a chosen undecided cell. A full singleton domain is
accepted only after every local relation has passed propagation. For a
nonempty support the ordered vertices of its first rainbow can be fixed
to colors 0,1,2, giving exactly one representative per palette orbit.

The six barycentric coordinate permutations preserve the triples as sets.
One physical support per orbit suffices and the resulting multiplicity
is assigned back to every orbit member. The search checks 31 single-position
orbits (120 positions) and 1,311 two-position orbits (7,140 pairs).
A separate search fixing only the first cell finds no zero-rainbow word.

## Host inequalities and their limits

For any nonnegative price vector w on the 120 local corners, define B(w)
as the least of the following three numbers.

* The cheapest price on one of the six possible singleton positions.
* The cheapest sum of prices on one of the 315 allowed pairs.
* The sum of the three cheapest prices at distinct positions.

Every proper coloring of the triangle has rainbow cost at least B(w).
This follows by splitting on its total rainbow count. The construction
allows any set of three positions in the third case. Additional restrictions
at three or more rainbows could strengthen the inequality.

Start at PR 44's prices immediately before its ten-cell packing. For each
physical corner, a_e is the rainbow coefficient and z_e is the largest
equality-channel coefficient. The available increase to a_e without
raising its individual upper score is s_e=max(z_e-a_e,0). The archived
rows give local price vectors on 1,095 copies. Their per-corner sum stays
within s_e everywhere, including where copies overlap. Each row therefore
adds B(w) to the lower score without increasing the upper score. The total
gain is 260,350,799,447/128.

There is also a ceiling on all nonnegative translated and dilated T10
vector prices using this B, even if their summed coefficient exceeds
s_e and the excess is paid for in the upper score. Form an artificial
set X containing all corners with a_e>=z_e and 1,716 additional listed
corners. On each of the 97,937 fitting copies X contains an allowed
singleton, an allowed pair or at least three positions. Thus for any
local w, B(w) <= sum of w on X in that copy. For the summed load t_e
and x_e the indicator of X,

    max(z_e,a_e+t_e) >= x_e*(a_e+t_e)+(1-x_e)*z_e.

Summing bounds the signed improvement of the entire family by
sum_{e in X} s_e = 261,890,146,977/128. The attained value is more
than 99.4 percent of this ceiling. This ceiling holds at the specified
fixed base prices before any ten-cell packing.

With the new 45-cell prices applied, a separate set of 412 disjoint
ten-cell triangles saves 23,736,860,651/128. Exhaustive local ternary
enumeration verifies the deductions. The first-stage floor and the
second-stage saving together give the scores above.

## Reproduction

Use Node.js, Python 3 and NumPy. From this package run

    node catalog.cjs 0
    node catalog.cjs 1
    node catalog.cjs 2

For the host prices use an LF checkout INPUT of source commit
1780509ed6e066a80acdfea3d10382ae0dfcadcc and a temporary directory WORK.
From the same package run

    python ../dec04_joint_pricing/verify.py INPUT WORK/base.npz
    python ../dec04_all_triangle_floors/verify.py INPUT WORK/base.npz WORK/floors.npz
    python verify.py WORK/floors.npz WORK/profiles.npz

The final workspace archive is optional. The checker compares the
incoming channel arrays against their SHA-256 digests, verifies the
weighted floors, summed physical loads, all 97,937 cover constraints
and the ten-cell packing. Expected scores are in replay.json.
A natural extension is the weighted support of three rainbows and
intersecting copies with a jointly maintained cell coloring.
