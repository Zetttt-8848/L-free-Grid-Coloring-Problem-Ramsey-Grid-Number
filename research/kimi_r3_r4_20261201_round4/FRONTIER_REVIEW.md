# Frontier and mechanism review for round 4

## Base identity and process

- Repository: `Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number`.
- Base branch: `kimi/r3-r4-research-20261201-round3`.
- Full base commit: `f42b8577ef5d0c8e8fbd19f2f6e72bc3f61a0d95`.
- Research branch: `kimi/r3-r4-research-20261201-round4`.
- New package: `research/kimi_r3_r4_20261201_round4/`.

Remote branches and all open PRs were inspected before branch creation. The
reviewed collaborator heads had not moved; PR 20 remained
`codex/swarm-r3-r4-20261126` at
`3679a030cb3858168945efd9d5b4569ebe37cb35`. The research-state snapshot
reports `R_3 <= 138` and `R_4 <= 21,947,741`; this package does not re-certify
those inherited upper-bound packages and does not treat conditional numbers
as established bounds.

The governing `lgrid-kimi`, `lgrid-research`, `lgrid-invent`, and `lgrid-verify`
files were loaded. The state-refresh script was invoked, but the local archive
has no valid `HEAD`, so its `git rev-parse` step fails. No root commit, shared
state edit, or local push was used to work around this inspection-only archive.
The explicit remote branch and PR review supplies the frontier checkpoint.

## Read coverage and nonduplication

Read for this round:

- round-3 `HANDOFF.md`, `CONTRACT.md`, and `KIMI_RESEARCH_PLAN.md`;
- the dated state snapshot, the information-loss map, and the obstruction
  ledger;
- the inherited facet-floor, order-14 boundary, and extension records assigned
  for the two independent equality-type reviews.

Round 3 proved that the triple-facet L set is the central T11 under
`(X,Y) -> (X+2,Y+1)` and derived

```text
n3 = sum_i(ti) - 2t + 2n0 + n1.
```

The minimum-central aggregate type is uniquely

```text
(t,n0,n1,n2,n3) = (16,0,0,9,7),
t0 = t1 = t2 = 13,
v0 = v1 = v2 = 3,
```

where `v_i` counts type-`n2` rainbows excluded exactly from facet `i`. This is
an integer-counting type, not a coloring witness. The proposed fourth-round
question is literal compatibility at this equality boundary, not a repetition
of the round-2 UNKNOWN budget formula or the round-3 radius-two census.

The central floor is inherited information and cannot be charged again as an
independent saving. In particular, the earlier `SOURCE_FLOORS.md` weights and
translated-T11 extension theorem already overlap this counting mechanism. A
new result must retain coordinate compatibility or prove a genuinely stronger
statement, not just restate the same lower bound.

## Equality-type review outcome

Two independent pre-experiment reviews found no inherited theorem or catalog
that decides the equality type. Within the `t <= 16` parent class, central
count seven is equivalent to the full equality tuple. The rainbow-extreme
branch cannot realize it because that branch has `n0=1`; any realization must
have a bichromatic extreme L.

The mathematical review derived additional necessary support conditions from
the ten T11 floors seven and six T12 floors ten in
`research/weak_triangle_20261123/ORDER14_EXTENSIONS.md`. It recommended a
position-only feasibility test before cell colors. The implementation review
independently identified the fixed-central-T11 extension interface, while
warning that the archived 411,914 T11 catalog is through seven rather than
exactly seven and that 352,513 exactly-seven canonical seeds would be needed
for complete coverage. That larger enumeration was not activated.

Accordingly, the preregistered experiment was narrowed before activation to
one support solve and, conditionally, one fixed-support color solve with a
combined 120-second limit. The full-color generic prototype was removed without
being run. The selected support-first experiment does not duplicate the
round-2 global UNKNOWN search or generate a partial central catalog.

## Evidence boundaries

A proper realization of the equality type, after independent checking, would
be a T14 parent candidate supporting only the local `r_14 <= 16` endpoint. It
would not automatically supply a T15 child or an arbitrary-full-square
certificate. A finite exclusion of only this equality type would leave other
parent count vectors undecided. Neither outcome alone proves `r_14 >= 17` or
changes `R_3` or `R_4`.

The three completed radius-two neighborhoods remain exhausted evidence: 49,689
aggregate evaluations, 738 proper occurrences, and minima 17 for W0, W1, and
W2. They are not rerun. The unrestricted T14 parent proposition and the
unactivated T15 extension remain separate questions.

## R4 boundary

No R4 lane is activated. The reviewed frontier supplies no new universal local
score, exact shared-cell accounting, or uncharged quantitative consumer that
would turn this three-color finite triangle question into a four-color
full-square improvement. Any such consumer would require a new candidate card.
