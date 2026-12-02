# Kimi research and writing plan, 2026-12-01 round 2

**Status: completed with both parent branches UNDECIDED. No new Ramsey bound is claimed.**

## Fixed statement and evidence rules

The forbidden configuration is `(x,y),(x+d,y),(x+d,y+d)` with integer `d > 0`
in one color. A full-square upper bound must exclude every coloring with at most
the stated number of colors. Strict triangles, individual facets, local rainbow
counts, and full-square Ramsey statements remain distinct.

Finite checks are limited to their exact domains. UNKNOWN, timeout, bare UNSAT,
and unchecked proofs remain UNDECIDED. Palette normalization must preserve every
repeated-corner pattern. No conditional S21/G9 statement is treated as an
established bound.

## Base and lane

- Base branch: `kimi/r3-r4-research-20261201`.
- Full base commit: `f3d1d23abe97615edfea9898a410c925e73072ae`.
- New branch: `kimi/r3-r4-research-20261201-round2`.
- New write scope: `research/kimi_r3_r4_20261201_round2/` only.
- All 25 remote branches and 19 open PRs were listed before activation. No
  collaborator head moved beyond the previously reviewed research checkpoint.
- The previous round's 105-cell monolithic T15 run is not repeated with a larger
  conflict budget.

The active R3 lane is a facet-restricted parent experiment. Codex's
binary-source capacity/collision lane and Claude's ternary compatibility/MS*
lane remain untouched. No R4 candidate is activated from an unchanged route
ledger: the previous review's missing universal score, exact shared-cell
accounting, and uncharged full-square consumer are still missing. This is an
R4 non-activation decision, not an R4 result.

## Bounded work packages

| Package | Exact decision | Action and stop condition | Consumer |
| --- | --- | --- | --- |
| WP0. Frontier and mechanism audit | Is the facet decomposition valid and not already computed? | Read the primary local-minimum and extension reports; obtain two independent read-only reviews. Stop on a counterexample to the inference or an existing exact computation. | Prevents a repeated or incomplete experiment. |
| WP1. Parent encoding | Can the necessary T14 parent class be encoded with two-way rainbow and cardinality semantics? | Build all 91 cells and 364 Ls, add the three proved T13 facet floors, and run exhaustive auxiliary-variable and geometry regressions. No solve before regression PASS. | Reusable formula and witness interface. |
| WP2. Budgeted parent experiment | Does a proper T14 coloring with at most 16 rainbows and all three T13 facets at least 13 exist? | Two complete palette-normalized branch classes, at most 20,000 conflicts per branch, proof generation requested. Stop at SAT, checked proof, UNKNOWN, or tool failure; do not enlarge the same run. | SAT supplies a candidate parent. Complete checked nonexistence proves r_14 >= 17 and hence r_15 >= 17 by face restriction. |
| WP3. Conditional extension | Does a verified parent extend to T15 with at most 16 rainbows? | Run only after an independently checked parent SAT witness. Try every required geometric orientation and independently verify any child. A fixed-parent failure does not prove global nonexistence. | A child witness refutes r_15 >= 17. |
| WP4. Writing and delivery | Can another researcher reconstruct the exact scope? | Contract, checker, raw JSON, hashes, review, handoff, English-only check, and remote blob verification. | Reusable handoff for Codex, Claude, and later Kimi rounds. |

## Consequence boundaries

A T14 parent witness alone does not change `r_15` or any full-square bound.
Nonexistence of the encoded parent class would prove `r_14 >= 17` only after
sound encoding, complete branches, and independently checked proofs. Since every
T15 coloring restricts to a proper T14 face with no more rainbows, the same
nonexistence would imply `r_15 >= 17`. A rebuilt side-137 full-square
certificate would still be a separate missing bridge; `R_3 <= 137` is not an
automatic consequence.

## Writing plan

The package will contain `CONTRACT.md`, the experiment and independent checker,
machine-readable regression and run results, a report with explicit status,
`REVIEW.md`, and `HANDOFF.md`. Large CNF, variable-map, and proof intermediates
will not be vendored unless they form a checkable certificate. The report will
lead with whether either Ramsey bound changed and list every unchecked input.
