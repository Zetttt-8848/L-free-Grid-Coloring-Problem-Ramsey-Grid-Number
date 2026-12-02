# Audit of the claimed three-color upper bound 158

Audit date: 2026-11-14 (America/Los_Angeles).

## Verdict and scope

The author presents an unconditional computer-assisted proof, not an implication
from S21, G9, or another named open conjecture. The proof replaces speculative
rainbow minima with exhaustive finite catalogs and square-extension refutations.
This audit has NOT completed independent verification of catalog completeness,
and has NOT produced an end-to-end Lean proof of the Ramsey bound.

Thus: **no open mathematical hypothesis identified in the claimed proof;
partial independent verification passed; full acceptance remains pending.**
Trust in an unchecked exhaustive computation must not be confused either with
a proved finite theorem or with an explicitly conjectural assumption.

Target revision: `89f9856ea5c5ff5239602cc8bc23b88331037593` from PR 11.
The later fetched head `3590caeff9287037628e135410b3dd1ae0f0c3a3` claims 152,
while the fetched PR title still says 153. Those stronger versions were not
audited here. The old local skill snapshot's bound 464 is stale for this line.

## Dependency chain read

1. Arbitrary proper three-coloring of the entire 158-square.
2. Its strict triangle T_158 is proper. The three-color line identity gives
   at most 12,298 rainbow Ls (formal/LineCounting.lean: rainbowCount_upper).
3. Complete low-rainbow catalogs for T_11 through 5, T_12 through 9,
   T_13 through 11, T_14 through 12, and T_15 through 13.
4. All 126 oriented T_13 minimizers fail to extend to a 17-square at (5,0)
   and an 18-square at (0,0). Palette permutations, positive dilations, and
   antidiagonal reflection transfer these exclusions to eligible placements.
5. Nonnegative, geometric-orbit-invariant weights give lower scores for every
   local coloring: catalog scores for low counts, and (cutoff+1)*minimum_weight
   for unseen higher counts. Square restrictions improve eligible placements.
6. Sum over the selected translations to obtain a lower score J. Count each
   host L's full incidence and sum the 12,298 largest incidences to obtain V.
7. J > V is a contradiction.

No OGR-24/25 input, S21, G9, or false F11(5)/F12(7) minimum is required by this
158 route. In particular, the order-12 square-patch rule is NOT used: the
side-158 certificate has square_patches=2, not 3.

The weighted proof, local-minima account, square-patch account, weighted
checker, square checker, boundary driver, relevant enumeration source excerpts,
and existing line-bound and old weighted-consequence Lean statements were read.
This is not a full repository or full C-code audit.

## Checks performed in this session

- Author's `verify_triangle_grid.py`: PASS at the pinned revision.
- `independent_score.py`: PASS. Independently enumerates literal local Ls and
  every selected translation, validates catalog entries, and accumulates host
  incidences directly. It imports none of the author's checker functions and
  does not use the signed-region or interval-addition algorithm.
- Both implementations obtain J=12,042,897,554,784,301,
  V=12,013,455,799,646,260, and J-V=29,441,755,138,041.
- All seven square-refutation groups used by the certificate were regenerated
  with Glucose4 and checked with drat-trim, including a second check of the
  emitted compressed RUP traces. The 126 oriented words were covered for both
  square placements. See patch_replay.log and patch_proofs/.
- drat-trim revision: `2e3b2dc0ecf938addbd779d42877b6ed69d9a985`.
  Windows compilation: gcc -O2 -Dgetc_unlocked=getc drat-trim.c -o drat-trim.exe.
- Initial Windows python-sat proof extraction was truncated before the final
  empty clause. Flushing the C runtimes before get_proof() fixes this transport
  issue. The adapter preserves the actual solver proof and still requires the
  independent proof checker to accept it. The initial failed check was not
  evidence against the mathematical claim.

## Lean result: partial, explicitly conditional bridge

Portable Lean 4.19.0 was downloaded from the official leanprover/lean4 release
and executed on CertificateBoundary.lean. Compilation passed.

The file checks the exact margin and rainbow-ceiling arithmetic, formalizes the
directed square predicate and monotonicity, and proves a contradiction theorem
with the two universal score inequalities as EXPLICIT HYPOTHESES.

The arithmetic theorems have no axioms. The monotonicity and implication use
only propext and Quot.sound. There are no custom axioms or sorry placeholders.
Nevertheless, absence of custom axioms does not discharge theorem hypotheses:
`ramsey158_of_score_bounds` is not a proof of RamseyAt 158 on its own.

The existing mathlib-dependent formal library was inspected, not rebuilt.
The old conditional_weighted_459 and conditional_weighted_455 theorems do not
certify this newer 158 result. No new 158 theorem was found in formal/.

## Outstanding work for full acceptance/formalization

- Independently reconstruct all five low-rainbow catalogs, including proofs
  of coverage of every symmetry class and the empty T_14/T_15 catalogs.
  Checking stored words proves validity, not completeness.
- Formalize the finite search or use a Lean-verified certificate checker whose
  soundness is proved and whose encoding is connected to the triangle definition.
- Connect checked square refutations to the exact Lean square-coloring model.
- Formalize the weighted placement identity, local floors, and top-incidence
  bound, and connect the generated exact certificate to those theorems.
- Build the needed existing line-counting dependency chain and inspect the
  final theorem's full statement and axioms.

These obligations cannot honestly be replaced with axioms named after the
desired facts. This report and its checks remain local; no remote writes,
manuscript changes, or modifications of the user's original dirty worktree
were made.
