# Round-3 report: central-T11 accounting and three radius-two repair censuses

## Outcome

**No new upper bound for `R_3` or `R_4` is obtained.** The established
full-square results and the local interval `15 <= r_14 <= 17` are unchanged.
No parent with at most 16 rainbows was found in the three tested finite
neighborhoods, so the unrestricted parent proposition remains **UNDECIDED**.
The local repair failures do not prove `r_14 >= 17`, do not change `r_15`, and
do not supply a side-137 full-square certificate.

The useful outputs are an exact facet-intersection identity, an independently
checked central-T11 characterization, a precise census of three archived
17-rainbow witnesses, and complete negative results for their Hamming-radius-two
repair neighborhoods.

## P1. The triple facet intersection is exactly a central T11

For a T14 directed L with base `(x,y)` and step `d > 0`, write

```text
g = (x-y-1, y, 13-x-d).
```

Facet `F_i` contains the L exactly when `g_i > 0`. Literal reconstruction gives
91 cells and 364 directed Ls. The numbers of host Ls belonging to exactly
`0,1,2,3` facets are respectively

```text
1, 33, 165, 165.
```

Each facet contains 286 Ls and each facet exterior contains 78. The triple
intersection is exactly the 165-L set of the central T11 embedded by

```text
(X,Y) -> (X+2,Y+1).
```

The central triangle has 55 cells. Both production and standalone verification
constructed the two coordinate sets independently and compared them literally.

## P2. Exact count identity and its boundary

Let `t` be the total rainbow count, `t_i` the three facet counts, and `n_j` the
number of rainbows belonging to exactly `j` facets. Then

```text
sum_i(t_i) = n1 + 2*n2 + 3*n3,
n3 = sum_i(t_i) - 2t + 2*n0 + n1.
```

For every proper T14 with `t <= 16`, the inherited extension theorem gives
`t_i >= 13`. Consequently,

```text
n3 >= 39 - 2t + 2*n0 + n1 >= 39 - 2t.
```

At totals 15 and 16, the uniform floors are respectively 9 and 7. The unique
extreme L is the only type-`n0` position. In the bichromatic extreme branch
`n0 = 0`; in the rainbow extreme branch `n0 = 1`, strengthening the two floors
to `11+n1` and `9+n1`, respectively.

The complete aggregate projection with `n0 in {0,1}` has 76 integer vectors:
`1,7,22,46` at totals `13,14,15,16`. Every vector admits a labelled refinement
satisfying all three individual facet floors. The minimum central count is
seven, and the only equality type is

```text
(t,n0,n1,n2,n3) = (16,0,0,9,7),  t0 = t1 = t2 = 13.
```

This is a counting-position equality type, not a proper-coloring witness.
Excluding it alone would not exclude the full parent class.

### Inheritance and nonduplication

This is not an independent new saving. `SOURCE_FLOORS.md` already weights an L
by its positive-gap multiplicity; `ORDER14_BOUNDARY.md` uses `d2,d3`
corresponding to `n1,n0`; and `ORDER14_EXTENSIONS.md` already implies the
uniform central-T11 floor seven under the same budget. The present contribution
is the exact central coordinate representation and refined bookkeeping. These
incidences must not be charged again in a weighted score.

## Literal witness census

The three distinct archived words are:

- `W0` from `triangle_literal_examples.json`;
- `W1` from `order14_extension_minima.json`, `source_order = 11`, `cutoff = 5`;
- `W2` from the same file, `source_order = 12`, `cutoff = 8`.

All were independently checked as proper three-colorings on all 364 Ls.

| Witness | Total rainbows | Facet counts | `(n0,n1,n2,n3)` | Pairwise intersections | Central T11 |
| --- | ---: | --- | --- | --- | ---: |
| W0 | 17 | `(16,17,16)` | `(0,1,0,16)` | `(16,16,16)` | 16 |
| W1 | 17 | `(16,17,16)` | `(0,1,0,16)` | `(16,16,16)` | 16 |
| W2 | 17 | `(13,15,13)` | `(0,2,6,9)` | `(11,10,12)` | 9 |

W2 therefore refutes stronger universal claims that every 17-rainbow T14 has a
triple intersection of at least ten, three facets of at least 16, or facet-count
sum at least 49. It does not refute the floor for the open totals at most 16.

## Complete radius-two repair experiment

Each source neighborhood contains the original word, all `91*2 = 182` one-cell
alternatives, and all `C(91,2)*4 = 16,380` two-cell alternatives. Thus each has
16,563 evaluations and the three have 49,689 evaluations in total. Repetitions
across source neighborhoods are counted separately.

| Source | Evaluations | Proper evaluations | Minimum rainbows | Proper minima at 17 | Candidates at most 16 |
| --- | ---: | ---: | ---: | ---: | ---: |
| W0 | 16,563 | 233 | 17 | 2 | 0 |
| W1 | 16,563 | 215 | 17 | 2 | 0 |
| W2 | 16,563 | 290 | 17 | 6 | 0 |
| Total occurrences | 49,689 | 738 | 17 | 10 | 0 |

For every source, the first minimum recorded is the unmodified original at
Hamming distance zero. No recoloring in any tested neighborhood lowers the
rainbow count. No `radius2_parent_witness.json` was generated.

This is only a finite local-repair result. It does not decide whether a distant
proper T14 with at most 16 rainbows exists. The conditional T15 extension work
package was therefore **not activated**.

## Independent verification and reproducibility

`verify_round3.py` imports no experiment code. It reads both source archives,
reconstructs the three words and all coordinates, recomputes the complete
76-vector relaxation, repeats all 49,689 evaluations, and compares every saved
histogram, proper count, minimum, best coloring, and intersection metric. Its
status is `PASS`. The all-zero T4 negative control is rejected as improper.

Run from the repository root:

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

The normal and `-O` verification result files were byte-identical, with SHA-256
`ee2475f5f10a4ab5dc9b8ee237336222e81ff6758a1bb000b3c6ea49736b11e9`.
The optimized stdout also parsed to the same JSON value. See
`results/optimization_check.json`.

### Evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| `intersection_census.py` | `8da69c1c0466673095c37f49c78243376b3f0786e5c116032a8e2d5afe3d37d2` |
| `repair_radius2.py` | `6b06bb57bbe173037acb62a748e1929253cb49fdca0c51a1f70bc7eac535dcbe` |
| `verify_round3.py` | `ee2db0cfc8e992dba93394cfb83424def7ab596f3ed6ea4b7690c109085ffb5c` |
| `results/intersection_census.json` | `de029c714ce5e9420060313e6039f25a7c5c16221bd9b0a424cc5150c2dcf518` |
| `results/repair_results.json` | `e94410a97f2fc8e132885f5ebe7b68fc4fcca906d3c6bea0e4697ba4987b639e` |
| `results/verification_results.json` | `ee2475f5f10a4ab5dc9b8ee237336222e81ff6758a1bb000b3c6ea49736b11e9` |
| `triangle_literal_examples.json` | `ab8f711d5d3f41ea6cfa45bbf06cd0d8b234a760c0ac209e2ca8f3dff9db0d71` |
| `order14_extension_minima.json` | `c80d36a4f4de445074d4f352cdfa59c7c7759c6e95c6ea78cec22d7c52098496` |

## Limitations and implementation notes

- No SAT solver was run and no UNSAT or global nonexistence claim is made.
- The large inherited enumeration and proof bundles were not rerun; their claims
  are used only on the finite domains stated in their project records.
- The shared manuscript was not modified.
- A data reviewer found that the unused optional CLI in round-2
  `verify_parent_witness.py` indexes a coordinate tuple with a cell tuple and
  raises `TypeError`. That defect does not alter the earlier UNKNOWN outcomes,
  does not implicate the production SAT encoder, and is not reused here.
- During development, the new verifier initially compared integer Python keys
  with JSON string keys in the floor table. This verifier-only schema mismatch
  was corrected before the successful full recomputation; experiment inputs and
  results were not changed.

No numerical Ramsey bound changes in this round.
