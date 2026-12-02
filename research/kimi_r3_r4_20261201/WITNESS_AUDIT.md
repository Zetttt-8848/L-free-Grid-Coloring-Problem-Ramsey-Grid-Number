# Independent audit of the public binary-source witnesses

**Status: FINITE-CHECKED for witness existence and properness only. No new
Ramsey bound. This audit does not prove minimum spans.**

## Exact statement checked

For each `k = 2, ..., 16`, the upstream file
`research/binary_source_spans_20261126/witnesses_k2_k16.json` supplies a set
`A` of `k` integer marks and a binary coloring of its strict source

```text
V(A) = {(v, u) : u < v, u,v in A}.
```

The independent checker reconstructs every source cell and every directed L

```text
((v, u), (v+t, u), (v+t, u+t)),  t > 0,
```

for which `u, v, u+t, v+t` all belong to `A`. It checks that the coloring map is
complete, has no duplicate cell, uses only colors 0 and 1, and has no
monochromatic L. It also checks that `A` is sorted and unique, begins at zero,
and has the tabulated span. A synthetic all-zero coloring on `A={0,1,2}` is
included as a positive control and must produce a violation.

## Reproduction

```sh
PYTHONDONTWRITEBYTECODE=1 python3 \
  research/kimi_r3_r4_20261201/verify_binary_witnesses.py \
  > research/kimi_r3_r4_20261201/witness_check_results.json

PYTHONDONTWRITEBYTECODE=1 python3 -O \
  research/kimi_r3_r4_20261201/verify_binary_witnesses.py \
  > research/kimi_r3_r4_20261201/witness_check_results_optimized.json
```

Both final runs completed with exit code zero and produced byte-identical JSON.
The optimized-mode run confirms that acceptance does not depend on Python
`assert` statements. The checker uses only the Python standard library and
imports no upstream
research code. The input SHA-256 is
`03e229624c8919ec046769cc14ec4d575de25967c480d3e79776d44efb3069ea`.

## Observed result

The local run passed. It checked **15 witnesses, 680 source cells, and 1,257
directed L triples**, with zero monochromatic Ls. The explicit 16-mark witness
has span **27**. Consequently, the following are verified span upper bounds for
properly binary-colorable strict sources:

| Marks `k` | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Witness span | 1 | 2 | 3 | 4 | 6 | 7 | 9 | 10 | 12 | 14 | 17 | 19 | 21 | 24 | 27 |

In particular, the explicit witness proves `e_16 <= 27` under the upstream
definition of `e_k`. Equality `e_16 = 27` additionally requires the refutation
of all 16-mark sources of smaller span. That refutation-tree computation was
not completed in this session and is not claimed by this audit.

## Documentation handoff

The R4 README at the base commit displays a sequence ending in `26` for
`e_2..e_16`. The dedicated binary-source README, its `e_k` table, and the
machine-readable 16-mark witness all give `27`. The independent witness check
confirms only that the displayed span-27 object exists and is proper; by itself
it does not exclude a span-26 witness. To align the R4 README with the exact
value asserted and separately certified by the dedicated package, its `26`
should be changed to `27` by the package owner. This documentary correction
uses the upstream exact-span claim and is not an independent minimality proof
by this audit. No proof weakening or numerical Ramsey improvement is inferred.

## Explicit non-claims

- No UNSAT or minimal-span theorem is established by this checker.
- No exact interval-capacity theorem is established by this checker.
- No statement about an arbitrary coloring of a full square is established.
- The inherited `R_3` and `R_4` bounds are unchanged by this audit.
