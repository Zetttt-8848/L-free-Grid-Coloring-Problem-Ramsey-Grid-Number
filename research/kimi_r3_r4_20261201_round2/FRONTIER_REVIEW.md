# Frontier and mechanism review for round 2

## Base identity

- Repository: `Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number`.
- Base branch: `kimi/r3-r4-research-20261201`.
- Full base commit: `f3d1d23abe97615edfea9898a410c925e73072ae`.
- New branch: `kimi/r3-r4-research-20261201-round2`, created at that commit.
- New package: `research/kimi_r3_r4_20261201_round2/`.

All 25 remote branches and 19 open PRs were listed. No collaborator research head
has moved beyond the previously reviewed PR 20 checkpoint. The newest added
head is the previous Kimi evidence package at the base above. `main` remains an
older literature snapshot.

## Read coverage

Read from the local snapshot of the base or the governing project copies:

- root `AGENTS.md`, `.agents/skills/lgrid-kimi/SKILL.md`, and the
  directed-l-grid-research pointer;
- `.claude/skills/lgrid-research/SKILL.md`, `references/state.md`,
  `.claude/skills/lgrid-invent/SKILL.md`, and
  `.claude/skills/lgrid-verify/SKILL.md`;
- `research/boundary_certificates_20261115/LOCAL_RAINBOW_MINIMA.md` and
  `verify_minimizer_extensions.py`;
- `research/weak_triangle_20261123/ORDER14_MIN15.md`,
  `ORDER14_EXTENSIONS.md`, `BOUNDARY_LAYERS.md`, and `SOURCE_FLOORS.md`;
- the complete previous Kimi `research/kimi_r3_r4_20261201/` report, contract,
  review, handoff, encoder, and semantic tests.

The dated state-refresh script is not rerun in the inspection-only archive
because its temporary git metadata has no `HEAD`; this known environment limit
does not replace the explicit remote branch/PR refresh above.

## Inherited local statements

- `r_14 >= 15` is the later unconditional computer-assisted result; the older
  lower values in historical extension text are superseded.
- A 17-rainbow T14 witness exists, leaving the recorded local range
  `15 <= r_14 <= 17` before this experiment.
- Every proper unit-step triangle of order at least 14 with at most 16 rainbows
  has at least 13 rainbows in every translated unit-step T13.
- Every proper T15 with at most 16 rainbows restricts to any T14 face with at
  most 16 rainbows. The three T13 facets of that face therefore satisfy the
  same floor.
- The previous 105-cell T15 experiment used only the global rainbow budget and
  returned UNKNOWN in both complete palette-normalized branches. It neither
  proves nor refutes `r_15 >= 17`.

These inherited claims are used with their original finite domains. The
upstream enumeration and proof bundles are not rerun in this round.

## Distinct mechanism and nonduplication check

The proposed experiment is the 91-cell T14 parent problem with a global
at-most-16 counter and three labelled at-least-13 facet counters. It is not the
previous 105-cell monolithic formula with a larger budget. Repository searches
found no existing result for this exact parent formula. Existing order-14
extension tables decide minima conditional on specified low-rainbow source
copies, not this global parent class.

A separate mathematical reviewer confirmed that T14 has exactly three
translated unit-step T13 copies, corresponding to barycentric margins summing
to one. The reviewer also confirmed the consequence boundary: checked parent
nonexistence would prove `r_14 >= 17` and `r_15 >= 17`, not `r_15 >= 18`. A
parent SAT witness alone has no T15 consequence until extended and checked.

## R4 and full-square boundaries

No R4 experiment is activated. The remote route ledger has not changed since
the previous review, and no new candidate supplies the required nonzero
universal local score, exact shared-cell accounting, and quantitative uncharged
full-square consumer. This round makes no R4 claim.

Likewise, neither a parent witness nor parent nonexistence is itself a
full-square Ramsey theorem. A side-137 consumer would require a separate
reconstruction and positive exact margin.
