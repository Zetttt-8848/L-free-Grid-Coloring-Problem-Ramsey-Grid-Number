# Round-3 handoff

## Branch and scope

- Repository: `Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number`.
- Base branch: `kimi/r3-r4-research-20261201-round2`.
- Full base commit: `5ee312742a4d89013837f48789e3a08e0f8469af`.
- Research branch: `kimi/r3-r4-research-20261201-round3`.
- Package: `research/kimi_r3_r4_20261201_round3/`.

Only this dated package was added. The shared manuscript and collaborator files
were not modified. No R4 lane was activated.

## Exact inputs

1. `research/boundary_certificates_20261115/triangle_literal_examples.json`
   - W0 is the concatenated order-14 row word.
   - SHA-256: `ab8f711d5d3f41ea6cfa45bbf06cd0d8b234a760c0ac209e2ca8f3dff9db0d71`.
2. `research/weak_triangle_20261123/data/order14_extension_minima.json`
   - W1 is `source_order = 11`, `cutoff = 5`, `minimum = 17`.
   - W2 is `source_order = 12`, `cutoff = 8`, `minimum = 17`.
   - SHA-256: `c80d36a4f4de445074d4f352cdfa59c7c7759c6e95c6ea78cec22d7c52098496`.
3. Inherited theorem statements, not rerun here:
   - `LOCAL_RAINBOW_MINIMA.md` for facet floors;
   - `SOURCE_FLOORS.md`, `ORDER14_BOUNDARY.md`, and `ORDER14_EXTENSIONS.md` for
     nonduplication and the existing translated-T11 floor.

All coordinate words use `T_n = {(x,y): 1 <= x < n, 0 <= y < x}` in row-major
order. A directed L is `((x,y),(x+d,y),(x+d,y+d))`, `d > 0`.

## Outputs and consumer interface

- `results/intersection_census.json`: host multiplicities, central embedding,
  aggregate relaxation, all three literal witness records, and source hashes.
- `results/repair_results.json`: exact domain metadata, per-source proper counts
  and histograms, minima, best colorings, aggregate counts, and source hashes.
- `results/verification_results.json`: independently recomputed comparison,
  status `PASS`, and evidence hashes.
- `results/optimization_check.json`: normal versus optimized verification
  identity.

There is no `radius2_parent_witness.json`, because no coloring at Hamming
distance at most two from W0, W1, or W2 is proper with at most 16 rainbows.

## What this result does and does not imply

It proves exact finite geometry and counting identities and completely decides
three explicit radius-two repair questions. The unrestricted T14 parent
question is UNDECIDED. There is no T15 child, no new full-square certificate,
and no change to `R_3` or `R_4`.

The central floor is inherited information rearranged through an exact identity.
Do not add it on top of `SOURCE_FLOORS.md` as though it were independent. The
`ORDER14_BOUNDARY.md` symbols `d2,d3` correspond to `n1,n0` here.

## Negative results to preserve

Do not rerun the same three radius-two neighborhoods expecting a different
answer. Their complete counts are 233, 215, and 290 proper evaluations, with
minima 17 and no parent candidates. Cross-neighborhood occurrences are counted
separately. A radius-three search is not authorized by this failed experiment;
it would require a new candidate card, budget, and consumer.

Do not reuse the optional CLI in round-2 `verify_parent_witness.py` without
fixing its coordinate-tuple indexing defect. That defect was not used by and
does not change the earlier UNKNOWN solver results. The present
`verify_round3.py` is the correct standalone coordinate-checking interface for
this package.

## Cheapest future discriminating object

At the level of the current counting constraints, the unique minimum-central
equality type is

```text
(t,n0,n1,n2,n3) = (16,0,0,9,7),
t0 = t1 = t2 = 13,
v0 = v1 = v2 = 3,
```

where `v_i` counts type-`n2` rainbows excluded exactly from facet `i`. A future
candidate may test this precise equality type, but finding no such coloring
would only strengthen the central-floor restriction inside the parent class; it
would not prove parent nonexistence. A proper coloring of this type would be a
T14 parent candidate requiring full independent verification and, separately,
a T15 extension before any `r_15` consequence.

## Reproduction

From the repository root, run:

```sh
PYTHONDONTWRITEBYTECODE=1 python \
  research/kimi_r3_r4_20261201_round3/intersection_census.py
PYTHONDONTWRITEBYTECODE=1 python \
  research/kimi_r3_r4_20261201_round3/repair_radius2.py
PYTHONDONTWRITEBYTECODE=1 python \
  research/kimi_r3_r4_20261201_round3/verify_round3.py
PYTHONDONTWRITEBYTECODE=1 python -O \
  research/kimi_r3_r4_20261201_round3/verify_round3.py
```

No compiled binaries, external solver, or third-party Python packages are
required.
