# Radius two in two-scale signature coordinates

Every proper side-21 three-coloring differs from the fixed archived local71
seed in at least three of these 437 independent F_3 coordinates: all its
400 step-one ternary sums and the 37 step-two sums on the top row or right
column of their 19 by 19 origin square (i=20-x, j=y). This is an exact
restricted-family obstruction. The original label encoding and orientation
are fixed for the distance comparison. It does not establish that side
21 is impossible.

The two-scale square theorem in ../dec04_signatures/HANDOFF.md gives an
independent coordinate system plus four kernel coordinates. We enumerate
both nonzero changes at every single coordinate and both signs at both
coordinates of every unordered pair, including the zero-change case.
The checker constructs a literal incidence matrix for the 437 coordinates
and pins four cells giving an invertible matrix. Gauss-Jordan elimination
over F_3 supplies the cell increment for each coordinate, with matrix
multiplication verifying the inverse. Those increment vectors affect
from 1 to 436 cells, at the chosen gauge. Constant and isolated shifts
do not change violations. Drop the one pendant L, which can always
be repaired in its kernel degree of freedom. Try all three common slopes.
On each remaining L the two endpoint increments relative to its right
angle form an ordered pair over F_3. Monochromaticity is precisely the
zero pair. The bitset search intersects the nine classes of the first
changed vector (including seed and slope) with the nine negative classes
of the second vector, summing their intersection sizes. Thus every
possible preimage of the edited signatures is covered.

There were 3, 2,622 and 1,143,192 slope cases at exact radii 0,1,2.
All three radii have minimum defect count one and none admits a proper
preimage. Input, output, checks and hashes are supplied. Run with NumPy:

    python check.py PATH_TO_PINNED_ROOT/research/coupled_budget_20261108/lower/runs/local71.json

The checker uses small direct recount controls for each slope and verifies
all basis vectors by exact inversion. This finite result concerns the single
stated signature coordinate system. Its interpretation is independent of
the seed's cell-Hamming repair-ball result. A further trial should change
the seed or basis to target the remaining defect, or use the signed
representation to generate upper-bound inequalities.

Standalone replay uses the accompanying local71.json (logical LF digest
4bfc729a4d2a06a601a2b3f0f8b17153a4564f821219eab2b49aec7d99462557).
Both commands can be run in this directory with NumPy and Python 3:

    python check.py local71.json
    python independent.py local71.json

The independent checker propagates V from its boundary using compatibility,
recovers the bottom row of f by second differences, and then propagates the
remaining rows. It checks literal monochromatic triples until each trial has
a witness. All 1,145,817 slope cases were refuted independently.
