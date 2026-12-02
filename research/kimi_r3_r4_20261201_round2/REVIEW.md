# Independent review record

## Scope and reviewer roles

Two separate read-only reviewers examined the candidate before the order-14
experiment. One reviewed the mathematical decomposition and consequence chain;
the other reviewed implementation reuse, literal facet geometry, counter
semantics, duplication, and evidence boundaries. The author ran the executable
regressions and the budgeted experiment. These are independent in-process
reviews, not external peer review or formal verification.

Neither reviewer reran the inherited large enumerations or proof bundles. Their
statements about those inputs are limited to the cited project records.

## Mathematical review

The mathematical reviewer confirmed the following points.

- A unit-step T14 host has exactly three translated unit-step T13 facets,
  indexed by the three barycentric margin vectors `(1,0,0)`, `(0,1,0)`, and
  `(0,0,1)`. The source-to-host cell map is `(x,y) -> (x+a+b,y+b)`.
- The inherited extension theorem implies that, in any proper triangle of order
  at least 14 with at most 16 rainbows, every translated unit-step T13 contains
  at least 13 rainbows. Imposing all three facet floors therefore loses no
  eligible parent.
- A verified T14 parent witness alone has no T15 consequence. A checked child
  with at most 16 rainbows is required before `r_15 >= 17` is refuted.
- Complete checked nonexistence in both normalized branches would prove
  `r_14 >= 17`; face restriction would then imply `r_15 >= 17`, not
  `r_15 >= 18`. Neither statement is itself a full-square Ramsey bound.

No existing result for this exact parent formula was found in the searched
repository records. This is a bounded nonduplication statement, not a claim of
literature-wide novelty.

## Implementation review

The implementation reviewer inspected `near_extremal_14.py`,
`test_near_extremal_14.py`, and `verify_parent_witness.py`, together with the
reused encoder and inherited extension records.

The reviewer accepted the direct 286-flag, at-least-13 sequential counter for
each facet as sound. The facets overlap, and the implementation correctly maps
all of them to the same global rainbow variables rather than treating their
counts as disjoint. The existing bidirectional rainbow clauses, global
at-most-16 counter, and palette-normalized extreme branches are reused without
changing their finite semantics. In particular, the bichromatic branch retains
every repeated-corner position.

For facet margin vector `e_i`, an L with base `(x,y)` and step `d` is internal
exactly when its corresponding base gap is positive, where

```text
g = (x-y-1, y, 13-x-d).
```

The reviewer explained that this yields 286 internal and 78 external Ls for
each facet. At the reviewer's suggestion, the author strengthened the geometry
regression from subset and cardinality checks to exact set equality against
this barycentric-margin definition, and added the 78-external-L assertion. The
production encoding was not changed.

The reviewer also described a possible smaller outside-plus-slack counter. It
was not adopted: the direct counter was already implemented and reviewed, and
changing cardinality encodings would add new signed-auxiliary semantics without
changing the mathematical proposition. The reviewer explicitly noted that a
plain outside-count bound of three would be unsound; no such shortcut is used.

No implementation error likely to change the interpretation of a SAT or UNSAT
return was identified. UNSAT still requires independently checked proofs for
both complete branches. A fixed-parent extension failure, UNKNOWN, or an
unchecked proof remains UNDECIDED for the unrestricted target.

## Executable regression evidence

After the review-driven geometry strengthening, the author ran:

```sh
PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python \
  research/kimi_r3_r4_20261201_round2/test_near_extremal_14.py

PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python -O \
  research/kimi_r3_r4_20261201_round2/test_near_extremal_14.py \
  > research/kimi_r3_r4_20261201_round2/results/regression_results_optimized.json
```

Both returned status `PASS`. Parsed JSON values are equal; this is not a claim
that the redirected files are byte-identical. The checks cover:

- all 91 host cells and 364 host directed Ls;
- all three translated facets, each with 78 cells, 286 internal Ls, and exactly
  78 external host Ls;
- exact equality of mapped facet L sets with the positive-margin definition;
- all 16 assignments for floor zero;
- all 4,096 flag/auxiliary assignments for a four-flag floor-two counter, with
  11 accepted flag words and uniquely determined counter values;
- a small proper T5 parent with total two and facet counts `(1,1,1)`, accepted
  at floor one and rejected at floor two by direct clause evaluation.

These are finite encoding tests, not a T14 existence or nonexistence theorem.
The inherited semantic, branch-coverage, global-counter, and small-order
regressions were previously passed for the unchanged reused encoder. They were
read as prior evidence, not silently treated as new independent reruns.

## Independent witness-check boundary

`verify_parent_witness.py` imports no experiment code. Given a SAT witness, it
rebuilds the 91 cells and all 364 directed Ls from literal coordinates, checks
properness, the total budget, each facet count, and the normalized extreme-L
branch. It also includes an all-zero monochromatic negative control. Until such
a witness exists and passes this checker, it supplies no T14 witness evidence.

## Final outcome review

The implementation reviewer returned for a focused read-only check of the
strengthened geometry regression and the actual saved run. It confirmed that
`mapped` and `expected` use the same host-index representation, that the margin
classification and 78-external-L counts are correct, and that the ordinary and
optimized regression JSON records agree.

The reviewer also checked `results/run_results.json` against the saved-record
audit: both branches have `solver_return="UNKNOWN"`, overall status is
`UNDECIDED`, and the parameters, formula dimensions, conflict counts, and CNF
hashes agree. No witness or proof file exists. The outer runner's exit code 127
does not alter these solver returns and supplies no SAT/UNSAT evidence.

**Acceptance decision:** finite encoding regressions and saved-record audit are
accepted only within their stated scopes. The T14 parent proposition remains
**UNDECIDED**. No change to `r_14`, `r_15`, `R_3`, or `R_4` is accepted from
this run. No T15 extension, independent witness check, or proof verification
was performed because the required objects do not exist.
