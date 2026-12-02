# Frontier and mechanism review for round 3

## Base identity

- Repository: `Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number`.
- Base branch: `kimi/r3-r4-research-20261201-round2`.
- Full base commit: `5ee312742a4d89013837f48789e3a08e0f8469af`.
- New branch: `kimi/r3-r4-research-20261201-round3`, created at that commit.
- New package: `research/kimi_r3_r4_20261201_round3/`.

All 27 remote branches and 19 open PRs were listed. No collaborator research
head moved beyond the previously reviewed PR 20 checkpoint. The newest added
research head is the round-2 Kimi evidence package at the base above. `main`
remains an older literature snapshot.

## Required skills and read coverage

The governing `lgrid-kimi`, `lgrid-research`, `lgrid-invent`, and `lgrid-verify`
files were loaded before candidate activation. The dated research-state file,
information-loss map, and obstruction ledger were read. The local state-refresh
script was invoked but could not resolve `HEAD` in the inspection-only archive;
this environment limitation does not replace the explicit remote branch/PR
refresh and does not modify the shared state files.

Read for this lane:

- round-2 `CONTRACT.md`, `REPORT.md`, `REVIEW.md`, and `HANDOFF.md` from the
  verified base package;
- `research/boundary_certificates_20261115/LOCAL_RAINBOW_MINIMA.md` and its
  order-13/order-14 extension-floor statement;
- `RAINBOW_ROUTES.md`, `triangle_literal_examples.json`, and
  `verify_rainbow_routes.py` for the literal 11/17-rainbow examples;
- `SOURCE_FLOORS.md`, `ORDER14_BOUNDARY.md`, and `ORDER14_EXTENSIONS.md` for
  inherited multiplicity weights, boundary counts, and translated-T11 floors;
- `.claude/skills/lgrid-invent/references/information-losses.md` and
  `.claude/skills/lgrid-research/references/obstructions.md` for nonduplication
  and repair-failure boundaries.

The upstream large enumeration and proof bundles are not rerun. Their claims
are used only on the finite domains stated in the project records.

## Distinct mechanism and nonduplication check

Round 2 encoded three separate at-least-13 facet counters and returned UNKNOWN
in both normalized branches. Round 3 does not enlarge that search. It names the
triple-facet L set as a central T11, derives the exact outside-incidence
identity, and performs complete radius-two censuses around three archived
17-rainbow witnesses.

The exact identity is

```text
n3 = sum_i(ti) - 2t + 2n0 + n1.
```

It is a linear consequence of inherited facet floors, not an independent saving.
`SOURCE_FLOORS.md` already charges positive-gap multiplicities;
`ORDER14_BOUNDARY.md` uses `d2,d3` corresponding to `n1,n0`; and
`ORDER14_EXTENSIONS.md` already gives the uniform central-T11 floor seven under
the parent budget. Any future encoding must combine these conditions by the
same rainbow incidences and must not charge them twice.

Independent mathematical review confirmed the central embedding, the refined
floors, the 76-vector aggregate relaxation, and its unique `c = 7` equality type
`(t,n0,n1,n2,n3) = (16,0,0,9,7)`. This counting equality type is not a coloring
witness. Excluding it would not exclude the full parent class.

## Witness data review

A separate data reviewer found exactly three distinct saved 17-rainbow T14
words in the two selected archives and independently reconstructed all 364 Ls.
Its reported census was subsequently regenerated and matched by this round's
standalone production and verification scripts:

| Witness | Facet counts | `(n0,n1,n2,n3)` | Facet-count sum | Triple intersection |
| --- | --- | --- | --- | ---: |
| W0 | `(16,17,16)` | `(0,1,0,16)` | 49 | 16 |
| W1 | `(16,17,16)` | `(0,1,0,16)` | 49 | 16 |
| W2 | `(13,15,13)` | `(0,2,6,9)` | 41 | 9 |

Thus W2 refutes any universal claim that a 17-rainbow T14 has triple intersection
at least ten, three facets of at least 16, or facet-count sum at least 49. It
does not refute the candidate floor for totals at most 16.

The data reviewer also identified a real defect in the unused optional CLI of
round-2 `verify_parent_witness.py`: it indexes a coordinate tuple with a cell
tuple while constructing facet Ls. This raises `TypeError` if that CLI is run.
It does not alter the round-2 UNKNOWN outcomes and does not establish a defect
in the production SAT encoder. The CLI is not reused or modified in this round.

## R4 and full-square boundaries

No R4 experiment is activated. The remote route ledger has not changed since
the previous review, and no new candidate supplies the required nonzero
universal local score, exact shared-cell accounting, and quantitative uncharged
full-square consumer. This round makes no R4 claim.

Likewise, neither a central-floor inequality nor a local repair result is a
full-square Ramsey theorem. A side-137 consumer would require a separate
reconstruction and positive exact margin.
