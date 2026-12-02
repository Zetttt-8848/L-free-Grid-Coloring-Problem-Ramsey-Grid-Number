# Side-21 row-pattern trades

## Checkpoint and evidence

Base `codex/research-handoff-20261202`, commit `5226efedc4ef78a7c383b042611d7987a669dd90`. Interval **21 <= R3(L) <= 138**. The seed is the complete one-defect square `research/coupled_budget_20261108/lower/runs/local71.json` at that commit. The grid is indexed `[x][y]`. Its unique bad triple has positions (14,6), (17,6), (17,9). The earlier radius-10 exclusion in the original package was strengthened by `research/boundary_certificates_20261115/REPAIR_21.md`, which gives distance at least 18. This research uses a different distance: how many rows lie outside specified word orbits.

**FINITE-CHECKED theorem.** For any proper three-coloring of the full square S21, at least four physical rows must have words outside the corresponding seed-row orbits. The orbit of the word on row x consists of all pi(seed[x][(s + sign*y) mod 21]), with a free palette permutation pi, either sign, and any shift s, independently chosen for each x. Each of up to three exceptional rows can have all 21 cells recolored arbitrarily and simultaneously. This statement concerns one seed and does not imply that a proper square exists or that four exceptional rows suffice.

The earlier `LINE_PALETTE_OBSTRUCTIONS.md` considered two successive families of palette permutations by rows and columns. Cyclic row translations and reversals here change the column positions of entries. We do not use an invariance of the physical square under these transformations. Each candidate is checked against the original nonperiodic grid.

| Number of freely recolorable rows | Branches | Restricted-row assignments before extension, grouped by labeled count | Successful full completions |
| --- | ---: | --- | ---: |
| 0 | 1 | none | 0 |
| 1 | 21 | For 19 choices none, for 2 choices one up to palette | 0 |
| 2 | 210 | 171 choices with zero, 39 with six | 0 |
| 3 | 1,330 | 969 choices with zero, 357 with six, 4 with twelve | 0 |

A partial coloring using only the orbit rows is possible exactly when the omitted rows hit 14 or 17 for all pairs and triples. Necessity here comes from complete enumeration. Sufficiency follows by leaving the inherited seed on retained rows. The four exceptional triples, up to which a second inequivalent projection appears, are {2,14,17}, {8,14,18}, {12,14,20}, and {12,17,20}. They explain why counting only copies of the original seed would omit valid projections. See `reconciled.json`. All negative results apply to row-pattern trades about this one seed. The full square decision remains UNDECIDED.

## Proof of complete finite reduction

For two physical rows a < b at gap d=b-a, the forbidden patterns are exactly
(old[y], new[y], new[y+d]) monochromatic, for 0 <= y < 21-d. Every L identifies exactly one such row pair and column y. For each unreleased row enumerate all signed cyclic shifts and all six relabelings, retaining each distinct string once. A partial assignment to the retained rows is proper iff every pair belongs to its compatibility relation. A recursive branch chooses one unassigned row and tries all its remaining admissible words. It discards precisely incompatible words on other unassigned rows. This covers every assignment and terminates since one row is assigned per level. The Python checker fixes a canonical global palette on one anchor orbit row. Every seed row uses three colors, hence the global palette group acts freely on these partial assignments and each orbit has exactly one canonical-anchor labeling. The independent C++ run does not normalize and matched six times the count on every branch.

For each surviving assignment, unreleased cells are fixed. Every physical L meeting a released row is enforced. Python substitutes fixed colors to build forbidden joint assignments and then deletes forced colors and branches over every remaining color of a selected cell. Independently, the C++ checker reconstructs triples from the bend and only propagates the sound rule that two equal singleton domains force that color off the third cell. If a cell has multiple colors after propagation, it branches for each one. Each step shrinks a finite domain or reduces the number of undecided cells. Consequently, no valid completion is lost. Any grid with fewer than three exceptional rows is included by adding arbitrary rows to the exceptional set.

Both implementations passed the 20-square witness and impossible unrestricted binary S5 controls. See `paper.json`, `impossible.json`, and the C++ control records. The 210 pair cases and 1,330 triple cases were compared individually in `reconcile.py`, including the labeled survivor count on each set, not only the zero final totals. Roles were two separately written implementations by the same agent; no external peer review or Lean proof is claimed.

## Reproduce

From this directory with Python 3.10+ and a C++17 compiler. The Python limits below bound the attempted computation; before accepting a replay check all expected branches completed and reconcile the outcomes. Elapsed seconds in discovery JSON are observational and need not match on another machine.

```sh
export PYTHONDONTWRITEBYTECODE=1
ulimit -v 768000
python row_search.py proper --output /tmp/r3-paper.json
python row_search.py impossible --output /tmp/r3-impossible.json
python row_search.py target --output /tmp/r3-full.json
python free_rows.py --free 1 --output /tmp/r3-one.json
python free_rows.py --free 2 --output two_free.json
python free_rows.py --free 3 --total 150 --output three_free.json
timeout 180 python check.py --degree 2 --output checked_pairs.json
timeout 150 python check.py --degree 3 --output checked_triples.json
python reconcile.py
```

## Next checkpoint

First extension for four freely recolorable rows: replay a fixed finite shard of the new Hamming-weight-four masks in increasing integer order (bit x releases row x, half-open ordinal bounds). The 21-choose-4 total is 5,985. A shard may fail to settle the complete class. Preserve any completed shard, test a positive grid by direct geometric enumeration and independently replay any claimed exclusion. Another justified selection is to prioritize supersets of the four nonrigid triples listed above.

```sh
timeout 120 python check.py --degree 4 --start 0 --stop 100 --output /tmp/r3-four-first100.json
```

The construction question remains the existence of any proper S21; after further restricted-family failures, switch to a structurally distinct seed or row dictionary. Bound participants should use the lower interval endpoint 21 until a full valid S21 is obtained.
