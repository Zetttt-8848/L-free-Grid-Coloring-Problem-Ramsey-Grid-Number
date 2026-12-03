# Exact optimization of every inherited triangle cardinality floor through order 40

At the side-137 prices of PR 43, the maximum additional signed margin
obtainable by pricing the 1,126,823 physical triangle cardinality rows
specified below is exactly 333,323,783,945/64. This statement allows
arbitrary nonnegative real multipliers on all rows simultaneously.
A half-integral row price witness and a quarter-integral corner witness
attain equality in weak duality. Both use PR 43's numerator units.

Using the exact maximizing row prices, a further 418 corner-disjoint
ten-cell triangles give a combined lower score of 139,784,629,549,793/128
and upper score of 145,999,787,736,814/128. The signed margin is
-6,215,158,187,021/128 and V/J is 1.044462386. PR 43 achieved
1.049469334. A positive margin is required for a side-137 exclusion.
The verified three-color interval remains 21 <= R3(L) <= 138.

## Exact objective and matching witnesses

Work in numerator units of 1/64. Let a_e be the PR 43 rainbow residual
and z_e the most expensive of its three equality outcomes on physical
corner e. Each row i is a triangle of order m from 10 through 40, any
positive integer dilation d that fits, and any fitting translation of
the standard physical triangle. If A_ie is its physical-corner incidence,
the inherited three-color inequality is sum_e A_ie R_e >= b_i.
Here b_i is the archived placement-specific rainbow floor. It includes
the local packing tables, seven-step clearance, fitting ambient-square
patches and the empty-survivor upgrade for T13 in the pinned input.
All translations are included individually, including both sides of the
host antidiagonal. The result covers cardinality floors only.

At fixed base prices, nonnegative row weights y_i improve the margin by

    G(y) = sum_i b_i y_i
         - sum_e [max(z_e, a_e+(A^T y)_e) - max(z_e,a_e)].

For any 0<=x_e<=1 satisfying A x >= b, the supporting-line inequality
max(z,t)>=x t+(1-x)z gives

    G(y) <= sum_e [max(z_e,a_e) - x_e a_e - (1-x_e)z_e].

Take x_e=1 on each e with a_e>=z_e. The certificate specifies 2,157
additional positive x_e in quarter units. Its remaining entries are zero.
The verifier sums the x_e on every one of the 1,126,823 triangles and
checks A x >= b entry by entry. Its right-hand objective is exactly
333,323,783,945. The witness is a fractional vector for this relaxation.

In the other direction 1,845 positive row prices (in halves of 1/64)
raise the certified lower numerator by 674,791,502,077 over 128 and the
separate-corner upper numerator by only 8,143,934,187 over 128. Their
difference is exactly the same 333,323,783,945/64. Exact equality proves
the stated optimum. The separate-corner gap after these rows is
3,119,469,153,091/64. This conclusion holds with the PR 43 lower, cap
and clique prices fixed before adding the new rows. Changing them gives
a different optimization problem.

## Combined ten-cell score

At the resulting prices, literal enumeration on 418 translated/dilated
ten-cell triangles checks that they have disjoint physical corners and
save 23,780,119,161/128 in total. This yields the combined scores above.
The optional scan below finds 1,804 positive copies among 276,390;
all individual savings sum to 50,003,103,743/128. This aggregate is a
ceiling on any fractional packing of those individual savings at the
published row prices, since each individual multiplier is at most one.
The equality certificate for the triangle cardinality optimum applies
to the separate-corner objective before this ten-cell packing.

## Reproduction

Use Python 3, NumPy, and an LF checkout INPUT of original commit
1780509ed6e066a80acdfea3d10382ae0dfcadcc. From this package, pick an
existing temporary directory WORK and run

    python ../dec04_joint_pricing/verify.py INPUT WORK/base.npz
    python verify.py INPUT WORK/base.npz WORK/result.npz

The second command checks both SHA-256 hashes of the price arrays,
replays the archived local packing and catalog evidence, tests every
quarter-integral row constraint, and independently enumerates the
physical corners of every positively priced triangle. Its output is
replay.json. The result archive is optional. To confirm the separate
ten-cell aggregate upper ceiling run

    python ../dec04_ten_cells/prepare.py WORK/result.npz WORK
    node ../dec04_ten_cells/search.cjs WORK

Discovery used exact triangle sums to identify deficient rows, followed by
a sparse linear program with iterated pricing of missing corner columns.
The mathematical verifier uses integer arithmetic and the supplied
witnesses, and needs no linear programming solver.

The remaining fixed-price gap exceeds the optimum of this entire
cardinality family. A subsequent pass can change the original prices
jointly with these stronger floors, or couple corner outcomes on
intersecting configurations.
