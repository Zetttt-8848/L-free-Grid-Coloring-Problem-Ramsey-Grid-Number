# Order-15 rainbow-budget experiment

**Status: UNDECIDED. No new Ramsey bound. Neither `r_15 >= 17` nor its negation
is established by this experiment.**

## Exact finite statement

On

```text
T_15 = {(x,y) : 1 <= x < 15, 0 <= y < x},
```

use all 105 cells and all 455 triples

```text
((x,y), (x+d,y), (x+d,y+d)),  d > 0,  x+d < 15.
```

The decision problem is whether a three-coloring with no monochromatic triple
can have at most 16 rainbow triples. Nonexistence is equivalent to the local
statement `r_15 >= 17`. This is a strict-triangle statement, not a statement
about every coloring of a full square.

## Encoding correction before the order-15 run

The first draft split the extreme L

```text
E = ((1,0), (14,0), (14,13))
```

into fixed words `(0,0,1)` and `(0,1,2)`. Independent read-only review found
that palette permutations preserve the repeated-corner position, so the first
branch omitted the bichromatic patterns `(0,1,0)` and `(0,1,1)` and their color
swaps. This was an **implementation error in branch coverage**, not a
mathematical counterexample to `r_15 >= 17`.

Before any order-15 solving, the bichromatic formula was changed to require
exactly colors `{0,1}` on E while allowing every equal-corner pattern. The
rainbow branch retains the normalized word `(0,1,2)`. Every proper coloring
now has a palette-permuted representative in exactly one of these two branch
classes. No geometric symmetry is used.

The same review confirmed that the six color-permutation clauses already give
`rainbow -> q`; together with the pairwise-different clauses, the indicators
have two-way semantics. The sequential-counter recurrence was also checked.

## Finite encoder regressions

Commands, run from the repository snapshot root:

```sh
PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python \
  research/kimi_r3_r4_20261201/test_r15_encoding.py

PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python \
  research/kimi_r3_r4_20261201/r15_experiment.py --regression
```

Both commands completed with exit code zero and status `PASS` within their
explicit finite scopes.

`r15_results/encoding_regression_results.json` records:

- exhaustive evaluation of all 54 color-word/indicator assignments for one L,
  with exactly the 24 expected proper assignments accepted;
- all 16 assignments for each of budgets `-1` and `0`, and all 4,096
  flag/auxiliary assignments for four flags with budget 2;
- all 24 non-monochromatic extreme words under all six palette permutations,
  with complete and disjoint branch-class coverage;
- a proper zero-rainbow T4 coloring whose extreme word is `(0,1,0)`, directly
  covering the formerly omitted case;
- a proper one-rainbow T4 coloring, accepted at budget 1 and rejected at
  budget 0 by direct evaluation of the actual CNF clauses.

`r15_results/regression_results.json` records exhaustive physical-coloring
minima for T4, T5, and T6. All three minima are zero; the respective numbers
of proper colorings enumerated are 450, 17,316, and 1,175,640. For each order,
budget `-1` gives UNSAT in both normalized branches and budget 0 gives SAT in
at least one branch, agreeing with the enumeration. The added rainbow-branch
positive control is UNSAT at budget 0 and SAT with exactly one rainbow at
budget 1. These small bare UNSAT returns are regression comparisons, not
stand-alone proof certificates.

The semantic-test result SHA-256 is
`6b7aeae7b59e163eafecc7bedc30590794aedf881514afb0662795d5b4347863`.
The small-order regression result SHA-256 is
`e32b751583bd281165f8db3ed1010bf01f35f959f110174b609895c4b31ebf83`.

## Budgeted order-15 run

Environment: Python 3.12.16, `python-sat==1.9.dev25`, `Cadical195`, with proof
generation requested. The exact command was:

```sh
PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python \
  research/kimi_r3_r4_20261201/r15_experiment.py \
  --n 15 --budget 16 --conflicts 20000 --branch both
```

Observed machine-readable results in `r15_results/run_results.json`:

| Branch | Variables | Clauses | Conflicts | Decisions | Propagations | Return | Elapsed seconds |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| bichromatic | 8,050 | 37,688 | 20,000 | 72,920 | 22,333,776 | UNKNOWN | 1.844 |
| rainbow | 8,050 | 37,686 | 20,001 | 80,105 | 24,206,689 | UNKNOWN | 2.015 |

Both formulas contain all 455 directed Ls. Their SHA-256 values are:

- bichromatic CNF: `38895d1c8ef41d9dba0a54f2cb57727584ab2bad7a1c44960f6050d53cddebef`;
- rainbow CNF: `dc9171554b4f2c7ee12f70fa5af4e99e2e99d6769c6671a102614c994267bc1b`;
- result JSON: `c7114d21ed5168022de7870eedf06f7f9a4c759a45d085a639f9a6e12d4d6f61`.

The CNF and variable-map files are local run products and are not vendored in
the handoff package. They can be regenerated with the cited encoder and command.
Because both runs are UNKNOWN, these intermediate files are not proof objects.

The task runner reported exit code 127 even though the script printed and
saved the complete JSON above. This is recorded as a runner/process anomaly,
not as a clean command PASS. It does not change the solver returns: both
branches stopped at their conflict limits with `UNKNOWN`. No SAT witness and
no UNSAT proof file was produced. The SAT-only `verify_r15_witness.py` checker
was therefore not run on an order-15 witness and supplies no evidence here.

## Consequence and stop decision

The experiment neither refutes nor proves `r_15 >= 17`. It does not change the
inherited local floor `r_15 >= 16`, and it gives no new `R_3` or `R_4` bound.
In particular, no side-137 certificate was constructed, so `R_3 <= 137` is not
claimed.

The predeclared stop condition is respected: the same CNF is not rerun with a
larger conflict budget. A future attempt needs a genuinely new, complete
decomposition or additional proved structure, together with independently
checkable certificates for every branch. Merely reporting a longer search,
bare UNSAT, or an unchecked DRAT file would not upgrade the status.

## R4 decision

No R4 computation was activated. The reviewed candidates remained inside
Codex's binary-source capacity/collision lane, Claude's ternary compatibility/
MS* lane, or the direct four-color local-rainbow route already blocked by
zero-rainbow witnesses. No nonduplicative candidate supplied the required
nonzero universal local score, exact shared-cell accounting, and quantitative
uncharged full-square consumer.
