# Kimi research and writing plan, 2026-12-01 round 3

**Final status: WP0-WP2 complete; WP3 not activated because no parent was found; WP4 evidence package prepared. No new Ramsey bound is claimed.**

## Fixed statement and evidence rules

The forbidden configuration is `(x,y),(x+d,y),(x+d,y+d)` with integer `d > 0`
in one color. A full-square upper bound must exclude every coloring with at most
the stated number of colors. Strict triangles, central subtriangles, local repair
neighborhoods, and full-square Ramsey statements remain distinct.

Finite checks are limited to their exact domains. UNKNOWN, timeout, bare UNSAT,
unchecked proofs, and unsuccessful local repair remain UNDECIDED for the
unrestricted target. Palette normalization must preserve every repeated-corner
pattern. No conditional S21/G9 statement is treated as an established bound.

## Base and lane

- Base branch: `kimi/r3-r4-research-20261201-round2`.
- Full base commit: `5ee312742a4d89013837f48789e3a08e0f8469af`.
- New branch: `kimi/r3-r4-research-20261201-round3`.
- New write scope: `research/kimi_r3_r4_20261201_round3/` only.
- All 27 remote branches and 19 open PRs were listed before activation. No
  collaborator head moved beyond the previously reviewed research checkpoint.
- The previous T14/T15 budgeted SAT formulas are not rerun with larger budgets.

The active R3 lane retains the labelled intersection of the three T13 facets,
rather than only their three separate cardinalities. Codex's binary-source
capacity/collision lane and Claude's ternary compatibility/MS* lane remain
untouched. No R4 candidate is activated from an unchanged route ledger: the
previous missing universal score, exact shared-cell accounting, and uncharged
full-square consumer are still missing.

## Bounded work packages

| Package | Exact decision | Action and stop condition | Consumer |
| --- | --- | --- | --- |
| WP0. Intersection mechanism | Is the triple-facet L set exactly a central T11, and what is the strongest direct count consequence? | Prove `n3 = sum(ti)-2t+2n0+n1`, hence `n3 >= 39-2t+2n0+n1 >= 39-2t`. Check the aggregate relaxation and its unique minimum-count equality type. Independent mathematical review has passed; stop if coordinate checks disagree. | A necessary restriction for near-extremal parents, not an independent saving. |
| WP1. Literal census | Do coordinate reconstructions agree with the inherited 11/17-rainbow examples and the intersection identity? | Reconstruct all host Ls and multiplicities. Audit `W0`, `W1`, and `W2`, including pairwise intersections and exact central identities. Run a negative control and stop on any mismatch. | Reusable finite geometry and arithmetic evidence. |
| WP2. Radius-two repair census | Can any of the three archived 17-rainbow T14 colorings be changed in at most two cells into a proper coloring with at most 16 rainbows? | For each source enumerate the original, 182 one-cell alternatives, and 16,380 two-cell alternatives: 16,563 per source and 49,689 total. Stop after this complete radius; do not enlarge to radius three. | A checked parent witness if successful; otherwise only three finite local-neighborhood obstructions. |
| WP3. Conditional extension | Does a verified parent extend to T15 with at most 16 rainbows? | Activate only after an independently checked parent witness. Cover every required geometric orientation and independently verify any child; otherwise mark not activated. | A checked child would establish `r_15 = 16` using the inherited lower bound. |
| WP4. Writing and delivery | Can another researcher reconstruct the exact domain and non-claims? | Contract, standalone code, raw JSON, hashes, independent review, report, handoff, English-only check, and remote blob verification. | Reusable handoff for later Kimi rounds and other agents. |

## Consequence boundaries

A central-floor inequality is only a necessary condition on the already defined
parent class. It does not prove parent nonexistence and does not change `r_14`
or `r_15` by itself. A radius-two failure applies only to the three explicit
neighborhoods, not to the unrestricted parent proposition.

A newly found T14 parent must pass an independent coordinate checker before it
is evidence. It still has no T15 consequence until extended and checked. Complete
checked nonexistence of the unrestricted parent class would be required for
`r_14 >= 17` and the face-restriction consequence `r_15 >= 17`; this round's
local repair census cannot supply that nonexistence. A side-137 full-square
certificate remains a separate missing bridge.

## Writing plan

The package will contain `CONTRACT.md`, standalone census/repair code, an
independent witness interface, machine-readable outputs, a report with explicit
status, `REVIEW.md`, and `HANDOFF.md`. The report will distinguish mechanism,
technical finite check, and numerical Ramsey bound. It will lead with whether
either Ramsey bound changed and list every unchecked input. It will also record
the unused round-2 optional CLI defect without misattributing it to the solver
or changing the earlier UNKNOWN status.
