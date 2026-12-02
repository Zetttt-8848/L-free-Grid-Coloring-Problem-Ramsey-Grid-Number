# Kimi research and writing plan, 2026-12-01 round 4

**Final research status: WP0-WP2 complete; WP3 not activated because no proper
parent was found; WP4 evidence package prepared. One support was validated and
then proved infeasible by a four-L core. All other supports and the full
equality type remain UNDECIDED. No new Ramsey bound is claimed.**

## Fixed statement and evidence rules

The forbidden configuration is `(x,y),(x+d,y),(x+d,y+d)` with integer `d > 0`
in one color. A full-square Ramsey upper bound must exclude every coloring of
the full square with at most the stated number of colors. Strict triangles,
individual facets, central subtriangles, and finite searches are not full
squares.

All finite results will name their complete input domain and quantifiers.
UNKNOWN, timeout, an unchecked solver result, an unsuccessful restricted
search, and a realizable set of rainbow positions that has no proper coloring
remain distinct outcomes. No conditional S21/G9 value is an established bound.
The round-3 radius-two neighborhoods and the earlier budgeted global SAT runs
will not be repeated.

## Base and lane

- Base branch: `kimi/r3-r4-research-20261201-round3`.
- Full base commit: `f42b8577ef5d0c8e8fbd19f2f6e72bc3f61a0d95`.
- Research branch: `kimi/r3-r4-research-20261201-round4`, created at that
  commit before this package was written.
- New write scope: `research/kimi_r3_r4_20261201_round4/` only.
- Inherited local interval: `15 <= r_14 <= 17`. No R4 consumer is activated.

The proposed lane is the compatibility of the three simultaneously minimal
facet projections in the unique minimum-central equality type from round 3.
It is not another open-budget run of the previous parent formula. Codex's
binary-source capacity/collision lane and Claude's ternary compatibility/MS*
lane remain untouched.

## Candidate card

- **Limitation:** separate facet floors and their aggregate multiplicity
  identity discard the shared cell colors and the compatibility of minimal
  facet configurations.
- **Mechanism:** require all inherited floors to hold simultaneously at
  equality, then test their literal coordinate compatibility rather than add
  another aggregate inequality.
- **Exact candidate predicate:** a proper three-coloring of `T14` with
  `(t,n0,n1,n2,n3) = (16,0,0,9,7)`, `t0=t1=t2=13`, and exactly three type-`n2`
  rainbows excluded from each facet. The `n0=0` branch has a bichromatic
  extreme L. These conditions are restrictions, not a claim of existence.
- **Cheapest discriminating test:** first check whether an inherited finite
  theorem already decides this predicate or supplies a smaller forced
  boundary/position subproblem. If not, implement the smallest literal exact
  test selected in `CONTRACT.md`, including positive and negative controls.
- **Stop condition:** a checked contradiction; a checked witness; a
  quantitatively failed consumer; or the preregistered finite search limit.
  Do not enlarge a failed or UNKNOWN search and do not infer global
  nonexistence from a restricted subproblem.
- **Consumer chain:** a verified witness would establish only the local
  `r_14 <= 16` endpoint after independent checking. It would require a
  separately verified T15 extension before any `r_15` conclusion. A complete
  arbitrary-full-square certificate and a positive uncharged margin are still
  missing for `R_3`. No three-color local statement transfers automatically
  to R4.

## Bounded work packages

| Package | Exact decision | Action and stop condition | Evidence and consumer |
| --- | --- | --- | --- |
| WP0. Inheritance and counterexample screen | Is the equality predicate already decided, or reduced to a cheaper exact finite question? | Review the inherited order-13/14 floor hypotheses and equality conclusions, with independent mathematical and implementation reviews. Stop the proposed search if the theorem decides it or if its hypotheses do not apply. | Proof or finite corollary if available; otherwise an exact reduced experiment contract. |
| WP1. Literal support encoder and controls | Do coordinates, translated-subtriangle floors, counts, properness, and normalization agree on known examples and deliberately invalid inputs? | Reconstruct all 364 host Ls, ten T11 and six T12 placements. Validate cardinality and local color clauses by exhaustive small controls; require archived and monochrome controls to behave exactly as their counts dictate. | Reusable code, small raw JSON, and independent support/coordinate checkers. |
| WP2. Preregistered support-first experiment | Is there a rainbow support satisfying the equality counts and all translated-subtriangle floors; if so, can one selected support be realized by a proper coloring? | Run one support solve and, only after a support model, one fixed-support color solve. Their combined target-search wall limit is 120 seconds. Stop after the first support and do not enumerate additional supports or enlarge the budget. | A checked support, a checked full witness, or an explicitly limited/UNDECIDED result. No bare UNSAT promotion. |
| WP3. Conditional witness and extension interface | If WP2 finds a witness, does it pass independent checking, and can it be extended to T15? | Activate only for a proper candidate with the required exact counts. The T15 extension needs its own candidate card and geometric coverage before any claim. | At most a local parent and then a separately checked child; no automatic Ramsey consequence. |
| WP4. Review, writing, and delivery | Can another researcher reproduce the finite result and its non-claims? | Save raw results, commands, interpreter and dependency versions, input/output hashes, independent read-only review, report, and handoff. Run normal and optimized verification plus `python scripts/check_english_only.py`; push and compare every remote blob. | An auditable dated package with explicit missing bridges. |

## Consequence boundaries

Excluding only the equality type would strengthen the minimum-central
restriction inside the parent class; it would not prove parent nonexistence,
`r_14 >= 17`, or a bound on `r_15`. Finding a witness would not by itself
improve an established full-square upper bound. A finite lower bound on
rainbow positions is not a proper-coloring construction.

No R4 experiment is justified by this candidate: the route ledger still lacks
an applicable universal local score, exact shared-cell accounting, and an
uncharged quantitative full-square consumer. Both R3 and R4 numerical bounds
remain unchanged unless a separate complete proof closes those gaps.

## Writing plan

The package will contain `CONTRACT.md`, this plan, `FRONTIER_REVIEW.md`, a
standalone experiment and independent verifier, compact raw outputs,
`REPORT.md`, `REVIEW.md`, and `HANDOFF.md`. Reports will lead with whether a
Ramsey bound changed and will separate proved mathematics, finite-checked
computations, UNDECIDED questions, and conditional consumer interfaces. The
final delivery will identify the full remote commit and verify each pushed
file rather than relying only on a successful push response.
