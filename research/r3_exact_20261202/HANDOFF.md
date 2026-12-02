# Exact directed L-grid research: first bounded campaign

On a fresh checkout, from the repository root run `python -B research/r3_exact_20261202/diagonal/regenerate.py` first. This regenerates the exact 601 proof traces and verifies the hash of the full uncompressed proof before replay.

## Charter

Determine the least n such that every at-most-three-coloring of the entire zero-based S_n contains (x,y),(x+d,y),(x+d,y+d), d>0, monochromatic. Completion needs a proper S_(n-1) and a universal impossibility proof for S_n. The start and current unconditional interval are **21 <= R3(L) <= 138**. This is an experimental campaign with exact finite and algebraic proofs alongside construction attempts. The relevant unknowns are whether S21 has a proper coloring and which local improvements can reach a strictly positive full-square margin at side 137.

## Canonical sources

1. Primary theorem and witness packages, pinned in frontier/FRONTIER.md, and the exact input commit 5226efedc4ef78a7c383b042611d7987a669dd90. Primary reference for the upper numerical bound is PR 20 at 3679a030cb3858168945efd9d5b4569ebe37cb35. Source and upstream assumptions are specified in the original theorem and provenance manifest.
2. Independent replays in this package, including cross-implementation branch coverage and exact counts. See SHA256SUMS for content integrity; machine timings and paths are not mathematical inputs.
3. Historical research notes and the round-4 handoff provide candidate hypotheses, previously tested restrictions and ownership. They are corroborated at the level actually used.

## Findings ledger

| ID | Claim | Evidence and scope |
|---|---|---|
| F1 | Proper S20; contradiction on S138. | frontier/lower20.json (2,470 physical triples) and frontier/upper138.json (exact margin +1,659,966,634). Reran the final consumer with inherited local catalogs. |
| F2 | Relative to local71, a proper full S21 differs at >=31 cells. A one-defect square with a different physical defect is more than 20 edits away. | construct/HANDOFF.md, six exhaustive radius-30 branches and independent smaller-radius controls. Four unrestricted constructive attempts ended with 4,5,5,3 violations. Three distant starts also exhausted a radius-18 rescue for proper or single-defect targets. |
| F3 | Every proper S21 has >=4 rows outside their local71 word orbits under independent cyclic shifts, reversals and palette changes. | lower/HANDOFF.md. Two implementations checked every choice of three free rows and zero completions. |
| F4 | Any proper S21 breaks equalities on >=10 signed diagonals of local71. | diagonal/HANDOFF.md, upper bound on permitted exceptional lines in the refuted family is nine. 601 implication certificates and all 610 remaining masks rechecked. |
| F5 | Every proper T14 has >=4 rainbow triples outside the specific archived 16-position support. | upper/geometry/HANDOFF.md. Two distinct exhaustive traversals ruled out budgets zero through three. The statement and orientations refer to physical positions. Four as an exact minimum has not been established. |
| F6 | The side-137 score deficit fell from 590,462,058,307 for the exact transport to 289,478,968,456.1875 for the ten-tier consumer. | upper/consumer/transfer137.json and ten137.json. Exact numerator -4,631,663,495,299 on denominator 16. Eight thousand ninety-nine clique charges, revised cap multipliers and explicit nonnegative lower group weights. Two ten-tier runs matched. This compares two explicit consumers and does not give a lower bound on an optimized LP. |
| F7 | The new four-outside rule yields zero direct gain in the tested cardinality prices; different joint subtriangle pricing has a small positive effect. | upper/consumer/joint_support.json and upper/geometry/HANDOFF.md. The separate local lower-score gain of 40,398 is measured at original transported weights, not added to the ten-tier value. |

## Scope filter

Only the directed positive equal-leg pattern and complete three-color square statements enter the interval. Source/triangle estimates retain their domain and inherited hypotheses. Four-color work was excluded from the numerical research. No external literature priority or formal Lean verification is claimed.

## Object filter

Seed-relative restrictions F2-F4 describe necessary conditions on hypothetical proper squares, using three different measures. An unattained hitting set, a quotient-graph coloring, or a board with defects is insufficient for the lower endpoint. The tested local inequality and nonpositive weighted scores in F5-F7 leave the upper endpoint unchanged.

## Conclusions

The exact number remains open in this campaign (F1-F7). Negative repair tests are independently useful because they eliminate broad but precisely defined classes and preserve full failing instances. For S137, intersecting local facts with the previously used prices explains why eliminating many local supports can save nothing; optimizing overlapping global charges gives a measurable gain but retains a strict deficit.

## Next steps and risks

Start from this research branch and the published commit. All commands assume the repository root unless a directory is specified.

1. Verify the package with `(cd research/r3_exact_20261202 && sha256sum -c SHA256SUMS)`. Replay the two endpoints with the commands in frontier/FRONTIER.md. Component HANDOFF/REVIEW files give proof-specific commands.
2. Lower: first prioritize a construction outside the distance-30 seed ball and three verified distant radius-18 balls. Exact next independent shard with an explicit decision rule: from lower/ run `python check.py --degree 4 --start 0 --stop 100 --output /tmp/r3-four-first100.json`. A positive full coloring advances LB after the literal checker. A failed shard is evidence on those masks only. For defect mobility and the archived candidates see construct/HANDOFF.md.
3. Upper: rebuild the S137 residual with upper/consumer/transfer.py as in its handoff. Test 15 groups seeded at ten137.json under the quoted 90-second budget. For a change of mechanism, allow line assignments that share cells only when the colors at each shared cell agree; first test a small high-load row/diagonal intersection with explicit multiplicities and an exact local maximization. A universal side-137 contradiction requires a positive margin, not a gain relative to the current one.
4. Preserve independent proof coverage when extending: the stronger repair distance has a deterministic exhaustive replay with smaller-radius independent controls; no external peer review of these checkpoints. The inherited upper catalogs were not independently regenerated here. New checkers, counts and private scratch files are distinct from the historical solver proofs.
