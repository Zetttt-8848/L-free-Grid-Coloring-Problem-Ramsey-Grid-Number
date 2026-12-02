# Handoff: Kimi R3/R4 research round, 2026-12-01

## Base and write scope

- Base branch: `codex/swarm-r3-r4-20261126`.
- Full base commit: `3679a030cb3858168945efd9d5b4569ebe37cb35`.
- Working branch: `kimi/r3-r4-research-20261201`.
- New package: `research/kimi_r3_r4_20261201/`.
- The shared manuscript and collaborator packages were not modified.

The fixed forbidden configuration is `(x,y),(x+d,y),(x+d,y+d)` with integer
`d > 0`. Full-square Ramsey quantifiers, strict sources, strict triangles, and
individual finite witnesses are kept distinct throughout.

## Main R3 outcome: UNDECIDED at order 15

The exact target was existence of a proper three-coloring of the 105-cell
strict triangle `T_15`, over all 455 directed Ls, with at most 16 rainbow Ls.
Both complete palette-normalized branch classes returned `UNKNOWN` at the
predeclared conflict limit of 20,000 per branch. The machine result is
`r15_results/run_results.json`; the detailed scope and execution anomaly are
in `R15_REPORT.md`.

This experiment does **not** prove or refute `r_15 >= 17`. It leaves the
inherited floor `r_15 >= 16` unchanged and gives no new Ramsey bound. No
side-137 full-square certificate was produced, and no `R_3 <= 137` claim is
made.

### Reusable interface

- Encoder: `r15_experiment.py`.
- Exhaustive semantic tests: `test_r15_encoding.py` and
  `r15_results/encoding_regression_results.json`.
- Small-order solver/enumeration comparisons: `r15_results/regression_results.json`.
- Exact branch contract: `CONTRACT.md`.
- Local generated inputs, not vendored in the handoff package:
  `T15_B16_bichromatic.cnf`, `T15_B16_rainbow.cnf`, and their companion
  variable maps. The cited encoder and command regenerate them; their hashes
  are recorded in `run_results.json` and `R15_REPORT.md`. They are not proof
  objects because both outcomes are UNKNOWN.
- SAT-only independent witness checker: `verify_r15_witness.py`. It was not
  exercised on an order-15 witness because none was produced.

The two branch classes are: the extreme L uses exactly colors `{0,1}` with any
repeated-corner position, or its ordered word is `(0,1,2)`. This corrects an
initial implementation that wrongly fixed only `(0,0,1)` for the bichromatic
case. The correction predates all order-15 solving. Do not use any earlier
fixed-word formula as a complete split.

### Consumer and missing bridge

A future independently checked nonexistence proof would establish only the
local statement `r_15 >= 17`. Its possible consumer is a rebuilt side-137
packing/certificate. Existing order-15 directional ray constants do not change
automatically, and replacing only `gen[15]: 16 -> 17` in the incumbent packing
was observed to alter `r15` and the seven-step-clearance value `r28: 70 -> 71`.
No existing side-137 LP generator or positive exact full-square margin was
found. Thus the local statement and the full-square consumer remain separate.

The next discriminating work should add a complete structural decomposition or
new proved local constraints, with independently checkable proof objects for
all branches. Do not merely enlarge the same 20,000-conflict run and relabel
its outcome.

## Binary-source witness audit: FINITE-CHECKED existence only

`verify_binary_witnesses.py` independently checks the public witnesses in the
base package without importing upstream research code. Ordinary and optimized
Python runs both checked 15 witnesses, 680 source cells, and 1,257 directed Ls,
with zero monochromatic Ls. The 16-mark witness has span 27. See
`WITNESS_AUDIT.md`, `witness_check_results.json`, and
`witness_check_results_optimized.json`.

This proves the displayed witness existence and `e_16 <= 27`, not minimality.
The documentation suggestion to align the R4 README with the dedicated
package's exact claim `e_16 = 27` relies on that upstream exact claim; this
audit does not exclude a span-26 witness. The complete refutation-tree check
was not rerun locally.

## R4 decision: no computation activated

No R4 experiment was run. Reviewed candidates either duplicated Codex's
binary-source capacity/collision lane or Claude's ternary compatibility/MS*
lane, or belonged to the direct four-color local-rainbow route blocked by
zero-rainbow witnesses. A future candidate must name all of the following
before activation:

1. a nonzero universal local score on an exact domain;
2. exact global incidence and shared-cell accounting;
3. a quantitative full-square consumer whose savings have not already been
   charged by the incumbent certificate.

No `R_4` numerical or structural improvement is claimed this round.

## Verification limits and environment

- The inherited side-138 checker was rerun locally with PASS and exact margin
  1,659,966,634; this is an inherited bound check, not a new bound.
- The inherited R4 verifier and pure-Python binary-source refutation verifier
  reached local TIMEOUT outcomes. They are neither PASS nor mathematical
  failures.
- No C99 compiler was available.
- The dated research-state file was read. Its refresh script could not run in
  the temporary archive snapshot because the inspection-only git metadata has
  no `HEAD`; this environment limitation is not a repository research result.
- The main manuscript was not changed, so its verifier was not required.

All conclusions are limited to the exact finite objects and actual runs above.
No timeout, `UNKNOWN`, bare small-order UNSAT, partial coloring, or public-witness
check has been promoted to a full-square Ramsey theorem.
