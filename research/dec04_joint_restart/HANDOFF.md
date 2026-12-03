# Joint restart after the T10 support prices

Retaining the local inequalities certified in PRs 44 and 48, a new
joint optimization of the other side-137 prices gives the exact scores

    J = 139,736,783,758,748/128
    V = 145,531,318,446,017/128
    J-V = -5,794,534,687,269/128.

The ratio V/J is 1.041467497, down from 1.042520986 in PR 48.
The verified unconditional interval remains 21 <= R3(L) <= 138.
The fixed-price ceilings in the preceding checkpoints have different
base weights. The joint restart tests the consequence of changing them.

The calculation retains the PR 44 translated cardinality rows and the
PR 48 support-sensitive T10 lower rows. It reprices the original
triangle weight vectors at individual placements, their additional
translated and permuted copies from PR 43, the physical upper triangle
caps and the horizontal, vertical and diagonal pair-clique constraints.
The separate-corner upper score is 145,555,715,692,060/128.
A new packing of 355 ten-cell triangles lowers it by 24,397,246,043/128.
There are 4,345 positive extended placement prices, 109 upper caps,
2,003 existing line cliques and 1,550 new line cliques with positive prices.

For each abstract physical corner let t be its total price from all lower
rules and subtract every containing upper cap price to obtain the residual
a. For every proper ternary coloring only one of four outcomes occurs.
The individual outcome upper is the maximum of a and the three directions
of pair-equality prices. Pay the sum of triangle cap ceilings, subtract
the sum of clique equal-pair credits and then sum these individual uppers.
On each selected ten-cell copy, the maximum joint value under a common
proper ternary coloring improves this separate-corner upper bound.
Disjoint physical corner sets permit the listed upper deductions to add.
The lower score adds the independently verified weighted floors with
their nonnegative multipliers. The argument imposes no upper limit on
the choice of nonnegative prices.

The optimizer starts from PR 48 with denominator 128 and minimizes V/J.
It performs smoothed coordinate updates for lower placement prices,
upper-cap quantile updates and pair-clique repricing with extra candidate
separation. The rounding stage returns integer multipliers in the stated
denominator. The result is a feasible certificate with a negative margin.
It does not establish a global price optimum.

## Independent replay

Use Python 3, NumPy and an LF checkout INPUT of the original source commit
1780509ed6e066a80acdfea3d10382ae0dfcadcc. From this package run

    python verify.py INPUT

The verifier uses the archived sources by SHA-256, recomputes the local
evidence and physical/orbit loads from PR 43, rebuilds the lower
contributions of both subsequent mechanisms, independently sums the
upper cap and clique terms, and enumerates all proper ternary words up
to the first color on each new ten-cell triangle. The expected integers
are in replay.json. An optional second argument exports the final rainbow
and three equality channel arrays for subsequent pricing work.

A next consumer can replace local weighted floors or add constraints
that share physical cells across scales. Reoptimization of all existing
prices has a genuine positive score effect, but the tested restart
still leaves a deficit of 45,269,802,244.2890625.
