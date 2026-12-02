# Round-4 handoff

## Branch, package, and result

- Base branch: `kimi/r3-r4-research-20261201-round3`.
- Full base commit: `f42b8577ef5d0c8e8fbd19f2f6e72bc3f61a0d95`.
- Research branch: `kimi/r3-r4-research-20261201-round4`.
- Package: `research/kimi_r3_r4_20261201_round4/`.
- **No new Ramsey bound and no proper parent.**

The one bounded experiment found a valid equality-type rainbow support, then
returned UNSAT for its fixed-support color formula. A subsequent independent
four-L, six-cell certificate proves that this one support cannot be properly
colored with the prescribed rainbow positions. Every other support, the complete
equality type, and the unrestricted parent remain UNDECIDED.

## Exact interfaces

### Candidate support and its verified counts

`results/support_candidate.json` contains these zero-based indices into the
row-major base/d increasing enumeration of the 364 directed Ls:

```text
[272,276,280,284,288,292,296,300,301,324,327,330,350,360,361,362]
```

`results/support_verification.json` independently confirms

```text
(t,n0,n1,n2,n3) = (16,0,0,9,7),
(t0,t1,t2) = (13,13,13),
(v0,v1,v2) = (3,3,3),
(A,B,A2,A3) = (33,27,14,19),
all ten T11 counts >= 7,
all six T12 counts >= 10.
```

Support SHA-256:
`6ff6013d81e916d7c973cb3fedca2da9427aa2596c5997ff63f51f9dbbdce9c1`.
This is a position set, not a proper coloring.

### Fixed-support finite proof

`FIXED_SUPPORT_PROOF.md` gives a branch-free contradiction using only L300,
L301, L330, and the nonselected L332. In the six-cell order
`(p,q,r,s,t,u)=((10,0),(11,0),(11,1),(12,0),(12,1),(12,2))`, the three selected
rainbows force `(A,B,C,C,A,B)`, which makes the required-bichromatic L332
rainbow.

`verify_fixed_support.py` independently reconstructs the core and enumerates
all 729 ternary assignments. Six satisfy the first three rainbows and zero
satisfy all four prescriptions. `results/fixed_support_core.json` records this
complete certificate. It proves infeasibility only for the saved support.

### Raw solver outcome and reconciled status

`results/equality_experiment.json` remains the unchanged raw run record:
support SAT and one fixed-support UNSAT with seven conflicts, no proof trace,
and status

```text
UNVERIFIED_FIXED_SUPPORT_SOLVER_UNSAT
UNDECIDED_OTHER_SUPPORTS_NOT_TESTED
```

The separate core proof, not the bare solver return, certifies the one-support
exclusion. `results/verification_results.json` reconciles this distinction with
status `PASS_SUPPORT_AND_FIXED_SUPPORT_CORE`. There is no
`equality_witness.json`, because no full coloring was returned.

## Inherited inputs

- `research/weak_triangle_20261123/ORDER14_EXTENSIONS.md`: all ten T11 floors
  seven and six T12 floors ten under `r14 <= 16`.
- `research/boundary_certificates_20261115/triangle_literal_examples.json`:
  archived proper 17-rainbow W0 control; SHA-256
  `ab8f711d5d3f41ea6cfa45bbf06cd0d8b234a760c0ac209e2ca8f3dff9db0d71`.
- Round-3 `CONTRACT.md` and `results/intersection_census.json`: central
  identity, equality type, and host multiplicities.

The large inherited extension and proof computations were not rerun.

## What remains open

No other support was tested. The four-L core does not generalize automatically
to another support. A complete support-model refutation would raise only the
parent-class central floor from seven to eight; it would not establish
`r14 >= 17`. The local interval remains `15 <= r14 <= 17`.

No T15 extension was activated. A future parent needs independent full-word
verification and then a separate complete T15 extension. A full-square
side-137 consumer and positive exact margin remain missing for R3. No R4 lane
was activated.

## Recommended next discriminating object

Do not simply ask the same solver for another first support with a larger
budget. Either obtain a complete, independently checkable certificate for a
precisely delimited support subclass, or use the fixed-central-T11 extension
interface with complete exactly-seven source coverage and explicit shard
accounting. The implementation review estimated 352,513 exactly-seven canonical
T11 seeds after removing the archived through-six layer; this is an interface
estimate, not a completed enumeration. Any incomplete shard, timeout, or
first-support failure remains UNDECIDED. Do not stack central-floor and
translated-floor weights as though they were independent savings.

## Reproduction and independent checks

From the repository root, the tested environment used Python 3.12.16 and
python-sat `1.9.dev25` at `../solver-venv/Scripts/python`. The historical target
command was:

```sh
PYTHONDONTWRITEBYTECODE=1 ../solver-venv/Scripts/python \
  research/kimi_r3_r4_20261201_round4/support_experiment.py --run --seconds 120
```

This is a record of the completed preregistered run, not authorization to
repeat it with changed budgets. Independent checks require only standard
Python and do not invoke a solver:

```sh
PYTHONDONTWRITEBYTECODE=1 python \
  research/kimi_r3_r4_20261201_round4/control_checks.py
PYTHONDONTWRITEBYTECODE=1 python \
  research/kimi_r3_r4_20261201_round4/verify_support.py --controls
PYTHONDONTWRITEBYTECODE=1 python \
  research/kimi_r3_r4_20261201_round4/verify_support.py \
  --support research/kimi_r3_r4_20261201_round4/results/support_candidate.json \
  --output research/kimi_r3_r4_20261201_round4/results/support_verification.json
PYTHONDONTWRITEBYTECODE=1 python \
  research/kimi_r3_r4_20261201_round4/verify_fixed_support.py
PYTHONDONTWRITEBYTECODE=1 python \
  research/kimi_r3_r4_20261201_round4/verify_round4.py
PYTHONDONTWRITEBYTECODE=1 python -O \
  research/kimi_r3_r4_20261201_round4/verify_round4.py
```

`results/verification_results.json` and `results/optimization_check.json`
record the reconciled evidence and normal/optimized identity. All tracked
content is English; the repository English-only check is run before delivery.
