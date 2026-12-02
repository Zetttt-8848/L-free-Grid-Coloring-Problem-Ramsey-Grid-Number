# Side-21 defect relocation and repair

Base: 5226efedc4ef78a7c383b042611d7987a669dd90. Three colors, x-major full square, target a proper S21. Working interval [21,138].

1. Limitation. The one-defect local71 square is at Hamming distance at least 18 from any proper square and each color membership set must change in at least 12 positions (REPAIR_21.md). Row/column palettes in both orders are obstructed (LINE_PALETTE_OBSTRUCTIONS.md). The archive includes weighted local search and local SAT repairs. An old seed's distance bound says nothing comparable about another seed unless transported by a justified symmetry.
2. Mechanism. Search for genuine *mobility of the unique defective triple*. When a path of changed defect locations exists, diversify seeds through this path; preserve as controls the old defect orientation and colored seed.
3. Statement. Test whether a side-21 square within a specified cell radius of local71, using any of the three colors, is proper or has exactly one monochromatic directed L at a different physical triple. Colors and changes are unrestricted within the radius. For the first test use radii 1,2,3,4. Positive exactly-one outcomes are new seeds only.
4. Test. At each step select a currently bad L. Cover every proper or one-new-defect target by (i) committing a still unchanged vertex of that L to a new color, or (ii) reserving that L as the final defect, once only. Never reserve the starting defect. Stop a branch on finding a permitted target at or below the radius, or exhaustion. Record per-budget node counts, distinguishing exhaustive negative from witness. Ceilings 150,000 nodes per level, 45s/400MiB, single CPU. If the first tests give a witness, continue on its new defect. If no witness, deepen through new radii within a fresh bounded checkpoint instead of inferring global rigidity. An exact local search cannot prove UB at S21.
5. Consequence. Zero-defect square => independently check all 441 cells and 2870 directed Ls and set LB >=22. Movable defect => exact finite geometric change and restart for diversification. No movable defect in a completely covered radius proves a local barrier for these coordinates; larger-distance repair stays open. Enumerate necessary triples directly. Controls include proper paper20 and small exhaustive test boards.

## Checkpoint 2

Radius four exhausted. Extend through radius eight with a cap of 500,000 nodes per radius and 40 seconds overall, to determine the first reachable alternative defect across up to twice the established radius. If a witness appears, inspect its change pattern and try to improve it; otherwise save the largest completely checked radius. A different cell order can independently reproduce an obstruction without the discovery tree.

## Checkpoint 3

Discovery covered radius 7, then cut off at 8. Use a new obligation: the original defect must be removed; when it has been removed and two violations remain, every target must change a vertex of at least one of them. Partition children by first edited eligible vertex, prune when pairwise disjoint still-editable vertex sets require more than the radius plus the one permitted surviving defect. Run through radii 7..12 up to four million nodes per radius and 45 s elapsed for the first batch, committing each finished radius. Compare independent results on radius 7 and fifteen exhaustive S3 controls.

## Checkpoint 4

Independent radius 12 exhausted in 11,901 nodes, well below the ceiling. The inherited proper-square distance bound 18 does not exclude relocated one-defect squares even at radius 12. Search radii 13..22, at most four million nodes per radius, 55 s elapsed, writing each completed radius. Crossing radius 17 tests actual proper repair beyond the inherited radius. Any target is independently replayed with the direct horizontal-pair checker. Preserve any uncovered higher level.

## Checkpoint 5

Radius 20 is closed and the node budget sliced radius 21 near its predicted size. Compute *proper-square-only* repair distance with an independently written hitting-set brancher. This tests which part of the one-defect result is independently replicable and exploits the absence of a defect exemption. It also permits entering previously uncovered Hamming balls rapidly. Start with 20, 21, 22 and continue to 26 with 8 million nodes per radius and 60s total. Save exact cutoff and witness separately.

## Checkpoint 6

Proper-only radius 26 closed in 1,640,099 nodes. Inspect the first new radius that remains unresolved under eight million nodes, by testing 27..30 under a 60-second outer limit, 400 MiB and the same node cap. Stop this sequence after the first capped new radius, even if a radius-by-radius extrapolation suggests later progress. Operational restart: decompose the three-cell old defect into disjoint first-changed-cell and replacement-color branches for an independent sharded proof.

## Checkpoint 7

Radius 30 exhausted the unsharded cap. Implement the restart partition explicitly, splitting by the first edited cell of the three original defect vertices and its replacement color. This gives six disjoint subproblems. Calibrate on radius 20 (sum of shard nodes plus root must match 74,801); apply at the single unresolved radius 30, with eight million nodes per shard and a 60-second combined cap. Each completed shard is persisted. This changes the evidence granularity and permits exact continuation.

## Checkpoint 8

All six radius-30 shards closed. Pivot to free full-square construction beyond that ball. Use four deterministic starts: cyclic translations of the supplied 21-square by one horizontal or vertical cell, an independent 20-by-21 rectangle plus a generated row, and 64 distinct nontrivial cell flips of local71. All 441 positions remain mutable. Search with conflict-weighted min-conflict moves, annealed occasional escapes, dynamic weights on persistent defects, and deterministic iteration quotas of 800,000 moves per start. Stop on a proper board or the iteration limit, or at 45 combined CPU seconds with one worker/400 MiB. Save each initial/best grid and literal defects, actual distance from local71, hash, color-symmetry orbit comparison, and a resume point. Any one-defect board in a different physical orbit requires a literal geometry check. Failure does not exclude any family.

## Checkpoint 9

All four unrestricted hill climbs completed. The best near square from the translated-x start had four defects at distance 300 from local71; the 64-flip best came back within radius 26. Refocus on the three geometrically distant full boards found in the first three arms. Use the exact two-conflict branching checker with *any* legitimate residual single defect allowed (initial board already has >1 defect), so no new site is forbidden. For each of the three, decide the radius-16 Hamming ball under 500,000 nodes, 40 seconds total, one CPU. This can find coordinated multi-cell moves which the single-flip search bypasses. Independently check any new witness and stop on a proper square.
