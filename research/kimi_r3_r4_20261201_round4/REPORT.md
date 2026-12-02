# Round-4 report: equality-type support and one fixed-support test

**No new Ramsey bound. No proper T14 parent was found. The equality type, the
unrestricted T14 parent question, R3, and R4 remain unresolved by this round.**

## Exact question

The target is a proper three-coloring of T14 whose rainbow set has the unique
minimum-central equality type

```text
(t,n0,n1,n2,n3) = (16,0,0,9,7),
t0=t1=t2=13, v0=v1=v2=3.
```

Inside the parent class `t <= 16`, the elementary incidence identity makes this
entire type equivalent to requiring exactly seven rainbows in the central T11.
The inherited catalogs do not decide that case. The forbidden configuration
throughout is `((x,y),(x+d,y),(x+d,y+d))`, `d > 0`; no full-square quantifier
is replaced by a triangle or a support calculation.

## New finite mechanism

The experiment retains literal rainbow positions and adds all necessary
translated-subtriangle floors from `ORDER14_EXTENSIONS.md`: ten T11 copies at
least seven and six T12 copies at least ten. `MECHANISM.md` derives the exact
support decomposition and the redundant aggregate consequences

```text
A >= 30, A+B+A3 >= 63, A3 >= 12, A2 >= 9.
```

These are summed forms of inherited floors, not independent savings and not a
new weighted certificate.

## Preregistered bounded experiment

The single run used Cadical 1.9.5 through python-sat `1.9.dev25`. The support
model contained only 364 semantic rainbow-position variables plus cardinality
auxiliaries. Once it returned one support, the color model prescribed every
selected L as rainbow and every other L as exactly bichromatic. Global palette
normalization on one selected rainbow L is lossless for that support.

| Stage | Variables | Clauses | Solver return | Wall seconds |
| --- | ---: | ---: | --- | ---: |
| Equality support with all 16 translated floors | 27,172 | 50,940 | SAT | 0.031 |
| One fixed-support proper coloring | 273 | 3,691 | UNSAT, 7 conflicts | 0.000 as reported by timer resolution |
| Combined target pipeline | — | — | — | 0.578 |

The 120-second limit was not approached. No second support, larger budget,
global parent search, T15 search, radius-two repair, or central seed catalog
was run. No proof trace was recorded.

## Independently checked support

The selected zero-based host-L indices are

```text
272, 276, 280, 284, 288, 292, 296, 300,
301, 324, 327, 330, 350, 360, 361, 362.
```

A standalone verifier, importing no experiment code, reconstructed all 364 Ls
and all ten+six literal translated copies. It confirmed

```text
t = 16,
(n0,n1,n2,n3) = (0,0,9,7),
(t0,t1,t2) = (13,13,13),
(v0,v1,v2) = (3,3,3),
(A,B,A2,A3) = (33,27,14,19).
```

The ten T11 counts, in lexicographic margin order, are

```text
7, 9, 10, 12, 8, 7, 10, 8, 7, 8;
```

the six T12 counts are

```text
10, 10, 13, 10, 10, 10.
```

The exact support SHA-256 is
`6ff6013d81e916d7c973cb3fedca2da9427aa2596c5997ff63f51f9dbbdce9c1`.
This proves that the support-level necessary system is feasible. It does not
show that the support extends to a proper coloring.

## Fixed-support contradiction, now proved without SAT

The raw color-stage UNSAT was subsequently explained by a four-L core. Write

```text
p=(10,0), q=(11,0), r=(11,1),
s=(12,0), t=(12,1), u=(12,2).
```

The support prescribes L300 `(p,q,r)`, L301 `(p,s,u)`, and L330 `(q,s,t)` as
rainbow, but L332 `(r,t,u)` as exactly bichromatic. If `(p,q,r)=(A,B,C)`, the
first three constraints force `(p,q,r,s,t,u)=(A,B,C,C,A,B)` up to palette
permutation. Thus `(r,t,u)=(C,A,B)` is necessarily rainbow, a contradiction.

`FIXED_SUPPORT_PROOF.md` gives the elementary derivation. The standalone
`verify_fixed_support.py` checks all four literal indices and enumerates all
`3^6=729` color assignments: six satisfy the first three rainbows, exactly the
six palette permutations of the forced pattern, and zero also make L332
bichromatic. This is a complete finite proof that **the one saved fixed support
has no proper prescribed coloring**. The SAT proof trace is unnecessary for
this restricted statement.

Other supports were not tested. Consequently:

- the full equality type is UNDECIDED;
- the unrestricted T14 parent proposition is UNDECIDED;
- no `r_14 >= 17` conclusion follows;
- the inherited local interval remains `15 <= r_14 <= 17`;
- no proper T15 child exists in this package, and the T15 task was not
  activated;
- no side-137 arbitrary-full-square certificate or positive margin is supplied.

A future checked infeasibility proof for the entire support model would exclude
the central-seven equality type, not parents with central count at least eight.
The present four-L certificate has no such generality.

## Controls and independent verification

Before the target run, the implementation passed:

- 16 literal margin-versus-coordinate subtriangle comparisons;
- 448 exhaustive small cardinality checks;
- 54 exhaustive local prescribed-rainbow/bichromatic color checks;
- archived W0 exact-support positive color acceptance and target-support
  rejection;
- monochrome, empty-support, malformed-word, and malformed-index rejection.

The archived W0 remains a proper 17-rainbow positive control, not a target
witness. `verify_support.py` independently validated the target support and all
counts. `verify_round4.py` reconciled production, support, and four-L core
outputs without invoking a solver. Normal and optimized (`-O`) verification
produced identical JSON with SHA-256
`751ef316a9ab228c993d107f4af3cf79cfb0c76e6d6f82852d7ded2e60c70a76`.

## Dependencies and non-claims

The translated-subtriangle floors and the local interval are inherited from
`research/weak_triangle_20261123/ORDER14_EXTENSIONS.md` and the cited boundary
records. Their large extension searches and proof bundles were not rerun. The
new verified computations are limited to the saved support, the complete
729-assignment core, and the explicit control domains. The raw solver UNSAT is
not itself treated as proof; the separate elementary core is the certificate.

There is no R4 consumer: no universal four-color local score, exact shared-cell
accounting, or uncharged full-square margin was obtained. R3 and R4 numerical
upper bounds are unchanged.
