# Kimi research and writing plan, 2026-12-01

**Status: active research round. No new Ramsey bound is claimed.**

## 1. Fixed problem and evidence contract

For integer `d > 0`, the forbidden configuration is

```text
(x, y), (x + d, y), (x + d, y + d)
```

in one color. For `k in {3, 4}`, `R_k` quantifies over every coloring of the
full `n by n` square with at most `k` colors. Coordinates are zero-based unless
a cited input says otherwise. Strict sources, weak sources, triangles,
individual fibers, partial colorings, and full squares are distinct domains.

A result is recorded separately as a mechanism, a technical improvement, or a
numerical bound. Finite checks remain finite. A solver status without a checked
proof and complete branch coverage is `UNDECIDED`. Conditional source-level
assertions, including S21 and G9, are never treated as established bounds.
Savings that constrain the same cells are intersected unless joint accounting
is proved.

## 2. Base and lane discipline

- Base branch: `codex/swarm-r3-r4-20261126` (PR 20).
- Base commit: `3679a030cb3858168945efd9d5b4569ebe37cb35`.
- Working branch: `kimi/r3-r4-research-20261201`.
- New write scope: `research/kimi_r3_r4_20261201/` only.
- The shared manuscript and collaborators' packages are not modified.
- Occupied lanes not duplicated: Codex binary-source capacity/collision work;
  Claude ternary grid compatibility/MS* work; earlier Kimi quotient-color,
  off-diagonal product-class, and direct small-order four-color rainbow routes.

The dated state file and the cited theorem/proof packages, rather than PR
titles, are authoritative. PR 20 reports `R_3 <= 138` and
`R_4 <= 21,947,741`; these are inherited claims until the relevant evidence is
reread or rerun. They are not claims of this round.

## 3. Bounded work packages

| Package | Exact decision sought | Cheapest discriminating action | Stop condition | Possible consumer |
| --- | --- | --- | --- | --- |
| WP0. Frontier audit | Which inherited statements and tools are actually available at the base commit? | Reread the changed proof reports; rerun the standalone R3, R4, and binary-source checkers with explicit outcomes. | After each checker is classified as PASS, FAIL, or local-run TIMEOUT; no automatic enlargement. | Prevents building on a stale or misunderstood checkpoint. |
| WP1. R3 local structure | Can the proved order-15 rainbow floor be raised from 16 to 17, or can that target be refuted by a proper coloring with at most 16 rainbows? | First reconstruct the existing order-14/extension machinery and test the smallest missing shell or extension class. Do not begin with a monolithic order-15 solve. | Pivot immediately on a verified witness; record a bare UNSAT or timeout as UNDECIDED; stop a subroute after its cheapest class is resolved. | PR 20 identifies `r_15 >= 17` as a possible local input for a side-137 attempt. A full side-137 contradiction remains a separate missing bridge. |
| WP2. R4 independent structure | Is there a nonduplicative exact statement that retains information lost by the current nested binary-source argument? | Compare at most two candidate cards against previous Kimi refutations and run only a small exact test with a stated consumer. | Do not run a candidate whose only outcome is a heuristic improvement or whose consumer is missing. Preserve any counterexample and stop the refuted statement. | A candidate must name its insertion into the full-square R4 proof and its quantitative effect before activation. |
| WP3. Verification and writing | Can another implementation reconstruct every new object and decisive number? | Independent checker, explicit raw result, hashes, commands, actual ranges, and a review against the definitions. | No delivery with an unresolved checker error or ambiguous quantifier. | Reusable handoff for Codex, Claude, and later Kimi rounds. |

## 4. Candidate-card requirement

Before a computation beyond WP0, the activated candidate must specify:

```text
Limitation:   information discarded by the incumbent proof
Mechanism:    object or invariant retained instead
Statement:    domain, quantifiers, color count, span/order range, constants
Cheapest test: exact computation or proof attempt and the adverse outcome
Consequence:  every remaining link to R3 or R4, or structural value only
Status links: proved, conditional, conjectural, or unchecked
Color scope:  R3/R4 and, for R4, the exact recursion level
```

The statement is attacked first on the smallest cases and known extremal
examples. A failed statement, a failed implementation, an exhausted budget,
and an undecided search are reported as different outcomes.

## 5. Writing plan

The final package will contain, as applicable:

1. `FRONTIER_REVIEW.md`: base, read coverage, inherited claims, local rerun
   outcomes, and unchecked dependencies.
2. `CONTRACT.md`: the activated candidate card and exact coordinate dictionary.
3. A theorem, witness, or bounded search report with an explicit status line.
4. Standalone standard-library checker and machine-readable raw results.
5. `REVIEW.md`: independent review, including what was not checked.
6. `HANDOFF.md`: exact statement, domain, certificate path, consumer, missing
   bridge, non-claims, and the next discriminating experiment.

The opening of the report will answer whether either upper bound changed. If
not, it will say **No new Ramsey bound** and explain the structural or negative
result without converting activity into a proximity-to-proof estimate.

## 6. Delivery checks

Before pushing the evidence package:

```sh
python3 <new standalone checker>
python3 scripts/check_english_only.py
```

The main manuscript verifier is required only if the manuscript is affected;
this round does not modify it. Delivery records the actual branch head and the
checks that genuinely ran. A timeout is not a PASS, and an internally reviewed
computer-assisted argument is not external peer review or formalization.
