# Review record

## Scope and reviewers

The author ran the executable checks. A separate read-only reviewer inspected
the encoder, branch contract, tests, and saved test outputs in two rounds. The
reviewer did not modify files, run the order-15 solver, or rerun the full small-
order regression. This is an independent in-process code review, not external
peer review or formal verification.

## Round 1: coverage defect found and corrected

The review rejected the initial extreme-L split into fixed words `(0,0,1)` and
`(0,1,2)`. Palette permutations preserve which corners are equal, so the fixed
bichromatic word omitted the two other repeated-corner positions. The reviewer
supplied the explicit T4 coloring

```text
cells  = ((1,0),(2,0),(2,1),(3,0),(3,1),(3,2))
colors = (0,0,1,1,1,0)
```

It is proper, has zero rainbow Ls, and has extreme word `(0,1,0)`. The initial
two fixed-word branches therefore did not cover all proper colorings. This was
classified as an implementation/coverage error, not a refutation of the local
rainbow statement.

The bichromatic branch was corrected before order-15 solving to allow every
word using exactly colors `{0,1}`. The rainbow branch still fixes `(0,1,2)`.
`CONTRACT.md` now states why these two branch classes are complete.

The same review corrected a preliminary suspicion about the rainbow indicator:
the six permutation clauses already implement `rainbow -> q`, while the
pairwise-different clauses implement `q -> rainbow`. No indicator repair was
needed. The sequential-counter recurrence was also found to be bidirectional.

The review further observed that the old T4--T6 zero-budget regression did not
exercise the positive-budget counter and that an any-branch-SAT assertion alone
could miss an omitted witness class. The new semantic regression and positive
control address these specific gaps.

## Round 2: finite-scope PASS after correction

The reviewer inspected the corrected production code and reported PASS for:

- exact agreement between the two normalized branch classes and
  `decode_and_check`;
- exhaustive indicator tests that call the production clause constructors and
  evaluate the actual clauses for all 54 assignments;
- exhaustive four-flag counter tests that enumerate every auxiliary assignment
  and require the unique mathematically defined counter model;
- the formerly omitted T4 witness and the one-rainbow positive control;
- consistency between the saved semantic-test output and the reviewed claims.

No remaining error likely to change the mathematical interpretation of a T15
SAT or UNSAT result was found in the reviewed encoder. This is not a blanket
proof of every implementation detail or an arbitrary-scale counter theorem.

## Independent-evidence limitation retained

The internal `physical_counts()` check and the brute-force small-order minimum
computation share `triangle()` with the encoder. They are useful regression
checks, not independent coordinate reconstructions. `CONTRACT.md` now says this
explicitly. A SAT witness promoted to evidence must additionally pass
`verify_r15_witness.py`, which imports no experiment code and reconstructs its
cells and directed Ls directly from coordinates. No order-15 SAT witness was
produced, so that independent witness check was not run.

The saved semantic-test PASS records the author's actual run; the second-round
reviewer statically inspected that record and the test assertions but did not
rerun them. The author's final rerun commands and outcomes are documented in
`R15_REPORT.md`.

## Acceptance decision for this round

- Encoding correction and listed finite regressions: accepted only within their
  stated finite scope.
- Order-15 existence/nonexistence at rainbow budget 16: **UNDECIDED** because
  both branches returned `UNKNOWN` at the conflict limit.
- `r_15 >= 17`: not established.
- `R_3 <= 137` or any other new full-square bound: not established.
- Any future T15 UNSAT claim: still requires complete final branch coverage and
  independent DRAT/LRAT checks bound to the exact CNF hashes. Bare UNSAT,
  UNKNOWN, timeout, or an unchecked proof is insufficient.

The review found no basis for changing either inherited Ramsey upper bound.
