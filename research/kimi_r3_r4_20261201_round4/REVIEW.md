# Round-4 independent evidence review

## Review outcome

Two read-only post-run reviews were completed. The implementation review found
**no material defect** in coordinates, CNF semantics, equality constraints,
translated-subtriangle geometry, palette normalization, support indices, model
decoding, or saved evidence labels. The mathematical review found a four-L
contradiction for the one fixed support. A separate standalone script now
checks that core exhaustively in normal and optimized modes.

The resulting status is:

```text
one equality support: independently validated;
that one fixed support: proved infeasible by a four-L finite core;
all other supports and the full equality type: UNDECIDED;
unrestricted T14 parent: UNDECIDED;
new Ramsey bound: none.
```

## Independently recomputed support facts

The implementation reviewer used a separate standard-library literal
reconstruction, without importing production code or invoking a solver, and
confirmed:

- 91 cells and 364 directed Ls;
- host multiplicities `[1,33,165,165]`;
- the same 16 distinct zero-based support indices in candidate, experiment, and
  verification JSON;
- host-L SHA-256
  `8c5fe8d3e39852633c797f2520f6a89f2b1f0cad9ecb194cf3df78cf7645c416`;
- support SHA-256
  `6ff6013d81e916d7c973cb3fedca2da9427aa2596c5997ff63f51f9dbbdce9c1`;
- `(n0,n1,n2,n3)=(0,0,9,7)`, facet counts `(13,13,13)`, exclusions
  `(3,3,3)`, and zero count-identity residual;
- `(A,B,A2,A3)=(33,27,14,19)`;
- literal equality of every translated-copy membership test with its gap
  formulation, 165 Ls per T11 copy and 220 per T12 copy;
- all ten T11 counts at least seven and all six T12 counts at least ten.

The application of those floors is hypothesis-compatible because the candidate
has total 16. The inherited exhaustive extension proofs were not rerun.

## Encoding and control audit

The review independently accounted for the local assignment classes as three
monochrome, 18 bichromatic, and six rainbow patterns. Selected-L clauses enforce
pairwise different colors; unselected-L clauses forbid all six rainbow and all
three monochrome patterns, hence enforce exactly two colors. The color-CNF
clause count was independently reconstructed as

```text
91*4 + 364*3 + 16*9 + 348*6 + 3 = 3691.
```

Normalization on selected L272 is lossless because that L is rainbow and the
three unit clauses only select a global palette permutation. Model decoding,
zero-based JSON versus one-based CNF indices, the proper 17-rainbow W0 control,
and malformed-input rejection were also checked.

The production controls additionally passed 16 literal translated-copy
comparisons, 448 cardinality checks, 54 local color checks, and the archived
positive/negative controls.

## Resolution of the bare-UNSAT concern

At the time of the implementation review, the seven-conflict UNSAT had no proof
trace and correctly carried `UNVERIFIED_FIXED_SUPPORT_SOLVER_UNSAT`. The review
properly blocked any nonexistence claim based only on that return.

The separate mathematical review then identified L300, L301, L330, and
nonselected L332 on six cells. `FIXED_SUPPORT_PROOF.md` gives the forced pattern
`(A,B,C,C,A,B)`, which makes the required-bichromatic fourth L rainbow.
`verify_fixed_support.py` independently checks all four literal indices and all
729 ternary assignments: six satisfy the first three rainbows, zero satisfy all
four prescriptions. `verify_round4.py` recomputes this certificate and compares
it with `results/fixed_support_core.json`.

Thus the one fixed-support exclusion is now based on a complete elementary
finite proof, not on bare UNSAT. The raw experiment JSON is intentionally
unchanged as the historical solver record.

## Low-severity diagnostic limitation

The implementation review noted that timer-thread state is not a conclusive
reason diagnosis for a hypothetical future UNKNOWN return, and encoding time is
not a strict hard deadline around every operation. This does not affect the
present definite SAT/UNSAT returns, both with `interrupted=false`, or the
recorded `0.578 < 120` seconds. No UNKNOWN-based claim is made. Future timed
runs should use an explicit interrupt event and include all encoding time in
the deadline rather than reinterpret this diagnostic as a proof boundary.

## Provenance and remaining non-claims

The local archive has no valid `HEAD`, so file-level review alone could not
authenticate the declared base commit. The base identity comes from the
previously verified remote round-3 package and the explicitly created round-4
remote branch; final remote commit and blob checks are a separate delivery
step.

No proper coloring of the saved support exists by the four-L proof. No other
support was tested, so the equality predicate remains undecided. No unrestricted
parent nonexistence, T15 child, full-square certificate, `r14 >= 17`, or R3/R4
improvement is established. Central and translated-subtriangle floors are not
charged as independent savings.

Normal and optimized `verify_round4.py` outputs are byte-identical with SHA-256
`751ef316a9ab228c993d107f4af3cf79cfb0c76e6d6f82852d7ded2e60c70a76`.
