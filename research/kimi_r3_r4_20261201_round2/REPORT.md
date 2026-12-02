# Near-extremal order-14 parent experiment

**Final status: UNDECIDED. No new Ramsey bound is established. Both complete
palette-normalized branches returned UNKNOWN at the predeclared conflict
limit.**

## Exact finite proposition

On

```text
T_14 = {(x,y) : 1 <= x < 14, 0 <= y < x},
```

use all 91 cells and all 364 directed Ls

```text
((x,y), (x+d,y), (x+d,y+d)),  d > 0,  x+d < 14.
```

The decision problem asks for a proper three-coloring with at most 16 rainbow
Ls such that each of the three translated unit-step T13 facets contains at
least 13 internal rainbow Ls. The facets correspond to barycentric margins
`(1,0,0)`, `(0,1,0)`, and `(0,0,1)`, with source-to-host cell map
`(x,y) -> (x+a+b,y+b)`. Each has 78 cells and 286 directed Ls.

The facet floors are necessary, not an extra structural restriction on the
near-extremal target. The inherited extension theorem in
`research/boundary_certificates_20261115/LOCAL_RAINBOW_MINIMA.md` states that
every proper unit-step triangle of order at least 14 with at most 16 rainbows
has at least 13 rainbows in every translated unit-step T13. Its underlying
large enumerations were not rerun in this round.

## Encoding and complete normalized branches

`near_extremal_14.py` reuses the previously reviewed two-way rainbow clauses,
global sequential at-most counter, physical model validation, and extreme-L
palette split from `r15_experiment.py`. It adds one independent at-least-13
sequential counter per facet. All three counters refer to the same global
rainbow variables, so overlapping facets are not treated as disjoint savings.

The extreme L is `((1,0),(13,0),(13,12))`. After palette permutation, every
proper coloring belongs to exactly one of these classes:

- bichromatic: its three colors use exactly `{0,1}`, with every repeated-corner
  position allowed;
- rainbow: its ordered word is `(0,1,2)`.

No geometric symmetry or frozen interior is used. The two formulas have 17,615
variables and respectively 73,820 and 73,818 clauses.

## Review and finite regressions

Two separate read-only reviews checked the mathematical decomposition and the
implementation before solving. The direct lower counters were accepted as
sound. No existing result for this exact formula was found in the searched
repository records. See `REVIEW.md` for reviewer scope and limitations.

The strengthened regression was run in ordinary and optimized Python modes:

```sh
PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python \
  research/kimi_r3_r4_20261201_round2/test_near_extremal_14.py

PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python -O \
  research/kimi_r3_r4_20261201_round2/test_near_extremal_14.py \
  > research/kimi_r3_r4_20261201_round2/results/regression_results_optimized.json
```

Both saved outputs have status `PASS`, and their parsed JSON values are equal.
They verify exact equality of every mapped facet L set with its barycentric
positive-margin definition, a 286/78 internal/external partition for each
facet, exhaustive floor-zero and floor-two auxiliary assignments, and a small
T5 positive/negative control. These are finite encoding checks, not a T14
existence result.

## Budgeted experiment

Environment: Python 3.12.16, `python-sat==1.9.dev25`, `Cadical195`, with proof
generation requested. The exact command was:

```sh
PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python \
  research/kimi_r3_r4_20261201_round2/near_extremal_14.py \
  --conflicts 20000 --branch both
```

Observed results in `results/run_results.json`:

| Branch | Variables | Clauses | Conflicts | Decisions | Propagations | Restarts | Return | Elapsed seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| bichromatic | 17,615 | 73,820 | 20,001 | 99,770 | 42,958,915 | 1,652 | UNKNOWN | 3.266 |
| rainbow | 17,615 | 73,818 | 20,000 | 72,490 | 34,551,402 | 1,074 | UNKNOWN | 2.703 |

The conflict counts are the solver's actual statistics; one branch overshoots
the nominal 20,000 limit by one. Neither return decides existence or
nonexistence.

SHA-256 values:

- bichromatic CNF: `59d3076b51b75f74b0ea1e08a8a8cceaa785988df9ae41c7f95dad59d2ed50c1`;
- rainbow CNF: `c792924eba11d029f233fbc0e3c0c4be839742c229e45e66f405e273e4a55594`;
- run result JSON: `5b6800e5b690b7a706a74d784b80fd09c039f90452c356f721b5b76ce4cbfa7a`;
- ordinary regression JSON: `aef6cf1c1504e9a40bc56c5ae848cd76caf2aee26d9c5057235a2f5da597a60f`;
- optimized regression JSON: `e0d5e3d6bda2316e3ee39022c044c98fe8031b2f7d7eaa4bd0b5a8f28b80badb`.

`audit_results.py` imports no experiment code. It checked both CNF hashes and
header dimensions against the saved run record, confirmed both UNKNOWN statuses
and actual conflict counts, compared ordinary and optimized regression JSON,
and confirmed that no witness or DRAT files exist. Its saved status is `PASS`
in `results/audit_results.json`; this is a saved-record audit, not a SAT witness
check or an UNSAT proof check. Code and result hashes are recorded there.

The task runner reported exit code 127 even though the script printed and saved
the complete JSON above. As in the preceding round, this is recorded as a
runner/process anomaly, not a clean command PASS. It does not change the actual
solver returns. No SAT witness and no UNSAT proof was produced.

## Evidence boundary and stop decision

Because both branches are UNKNOWN:

- the existence of the encoded T14 parent remains UNDECIDED;
- neither `r_14 >= 17` nor its negation is established;
- neither `r_15 >= 17` nor its negation is established;
- the inherited local intervals and all inherited Ramsey bounds remain
  unchanged by this experiment.

`verify_parent_witness.py` was not run on a real parent witness because none
was produced. No conditional T15 extension program was activated. A future
fixed-parent extension failure would not prove global nonexistence in any case.

No side-137 full-square certificate was built, and no `R_3 <= 137` claim is
made. A full-square bound would still require a separate arbitrary-coloring
consumer with exact joint accounting.

The predeclared stop condition is respected. The same formula was not rerun
with a larger conflict budget, and the larger T11/T12 floors were not appended
after UNKNOWN. The next attempt needs a genuinely new complete decomposition,
a proved stronger restriction, or checkable certificates rather than a longer
or relabelled search.

## R4 decision

No R4 computation was activated. The route ledger did not supply a new
nonduplicative candidate with a nonzero universal local score, exact shared-cell
accounting, and a quantitative full-square consumer whose savings are not
already charged. This is a non-activation decision, not an R4 result.

## Local artifacts and delivery scope

Generated CNF and variable-map files remain local run products. They can be
regenerated with the cited encoder and command, and their hashes are recorded
in the machine results. They are not proof objects because both outcomes are
UNKNOWN, and they are not included in the pushed handoff package. The report,
scripts, small JSON results, review, and handoff are included.
