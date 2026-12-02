# Handoff: Kimi R3/R4 research round 2, 2026-12-01

## Identity and write scope

- Base branch: `kimi/r3-r4-research-20261201`.
- Full base commit: `f3d1d23abe97615edfea9898a410c925e73072ae`.
- Working branch: `kimi/r3-r4-research-20261201-round2`.
- New package: `research/kimi_r3_r4_20261201_round2/`.
- The shared manuscript, shared research-state files, and collaborator packages
  were not modified.

The fixed forbidden configuration remains `(x,y),(x+d,y),(x+d,y+d)` with
integer `d > 0`. Strict-triangle existence, local rainbow minima, and arbitrary
colorings of a full square are not interchanged.

## Main outcome: UNDECIDED, no new Ramsey bound

The experiment asked for a proper three-coloring of T14 with at most 16 rainbow
Ls and at least 13 internal rainbows in each of its three translated unit-step
T13 facets. The facet floors follow from the inherited extension theorem and
therefore retain every near-extremal parent eligible for a T15 restriction.

Both complete palette-normalized branches stopped at the predeclared limit of
20,000 conflicts with solver return UNKNOWN:

- bichromatic: 20,001 actual conflicts, CNF SHA-256
  `59d3076b51b75f74b0ea1e08a8a8cceaa785988df9ae41c7f95dad59d2ed50c1`;
- rainbow: 20,000 actual conflicts, CNF SHA-256
  `c792924eba11d029f233fbc0e3c0c4be839742c229e45e66f405e273e4a55594`.

The run result SHA-256 is
`5b6800e5b690b7a706a74d784b80fd09c039f90452c356f721b5b76ce4cbfa7a`.
The runner reported exit code 127 despite complete saved JSON and stdout. This
process anomaly is documented in `REPORT.md` and is not called a clean PASS.

No parent witness or proof exists. Consequently `verify_parent_witness.py` was
not exercised on a real parent, no T15 extension was attempted, and this round
proves neither `r_14 >= 17`, `r_15 >= 17`, nor either negation. It gives no new
`R_3` or `R_4` bound and does not establish `R_3 <= 137`.

## Reusable interface

- Exact proposition and consequence chain: `CONTRACT.md`.
- Frontier, nonduplication, and R4 non-activation review: `FRONTIER_REVIEW.md`.
- Production encoder: `near_extremal_14.py`.
- Finite geometry/counter tests: `test_near_extremal_14.py`.
- Ordinary and optimized test records: `results/regression_results.json` and
  `results/regression_results_optimized.json`.
- Actual solver statistics and CNF hashes: `results/run_results.json`.
- Independent saved-record/CNF-hash audit: `audit_results.py` and
  `results/audit_results.json`.
- SAT-only independent coordinate checker for a future witness:
  `verify_parent_witness.py`. It was not run on a real witness in this round.
- Reviewer scope and limitations: `REVIEW.md`.
- Execution detail, hashes, anomaly, and stop decision: `REPORT.md`.

The local `results/` directory also contains generated CNF and variable-map
files. They are deliberately excluded from the pushed package because UNKNOWN
makes them non-certificates. Regenerate them with the command in `REPORT.md`
before rerunning `audit_results.py`; the audit checks the actual local CNF bytes
against the recorded hashes and dimensions.

## Input and quantifiers for a future consumer

A future parent witness must assign one of three colors to every one of the 91
strict-triangle cells. It must be checked over all 364 directed Ls, have no
monochromatic L, have at most 16 rainbow Ls, and meet each of the three facet
floors. Palette normalization alone is allowed; no geometric reflection or
transposition may be silently applied to the fixed directed orientation.

A T15 consequence requires extending a checked parent in the required geometric
orientation to all 105 cells and all 455 directed Ls while retaining at most 16
rainbows, followed by an independent child check. Failure to extend one fixed
parent or one fixed orientation is only a restricted-family failure.

Conversely, a future nonexistence claim requires both normalized branch classes,
complete CNF coverage, and independently checked DRAT/LRAT proofs bound to the
exact CNF hashes. Only then would the encoded parent obstruction prove
`r_14 >= 17` and, by face restriction, `r_15 >= 17`. It would not prove
`r_15 >= 18` or any full-square upper bound. The side-137 consumer remains a
separate missing bridge.

## Next discriminating work

Do not repeat this exact formula with a larger budget and present the outcome
as new evidence. A future round should first supply a new complete structural
decomposition, a proved stronger necessary restriction, or an independently
checkable certificate strategy. Any new savings must identify shared cells and
avoid charging the same rainbow or source cell twice.

## R4 decision

No R4 computation was activated. The unchanged route ledger lacks a candidate
that simultaneously supplies a nonzero universal local score, exact global
incidence/shared-cell accounting, and an uncharged quantitative full-square
consumer. Codex's binary-source capacity/collision lane and Claude's ternary
compatibility/MS* lane were left untouched.

## Verification limits

- Ordinary and optimized finite regressions passed, with equal parsed JSON.
- The saved-record audit passed; it is not witness or proof verification.
- Upstream large enumerations and inherited proof bundles were not rerun.
- No independent DRAT/LRAT checker was available, and no proof was produced.
- The main manuscript was not changed, so its verifier was not required.
- The temporary archive's git metadata has no `HEAD`; GitHub delivery and
  verification are performed on the explicitly named remote branch instead of
  manufacturing a repository-root commit from this archive.
