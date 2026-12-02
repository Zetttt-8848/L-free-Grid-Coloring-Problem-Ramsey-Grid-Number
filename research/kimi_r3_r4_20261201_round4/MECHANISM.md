# Equality mechanism and support-only necessary conditions

## Status

The inherited catalogs and extension theorems do not decide the proposed
proper-coloring predicate. The statements below are elementary necessary
conditions derived from the round-3 incidence identity and the archived
translated-subtriangle extension floors. They are not a new independent saving
and must not be added again to a weighted certificate that already charges
those floors.

## Central-count equivalence

Let a proper T14 coloring have `t <= 16` rainbow Ls. The inherited facet floors
and the exact round-3 identity give

```text
n3 = t0+t1+t2 - 2t + 2n0+n1 >= 39-2t+2n0+n1 >= 39-2t.
```

If the central T11 count is `n3 = 7`, then `t <= 15` would imply `n3 >= 9`.
Thus `t=16`; the refined inequality forces `n0=n1=0`; and equality in all three
facet floors gives `t0=t1=t2=13`. Consequently `n2=9` and each pair-facet
exclusion class has `v_i=3`. Conversely that equality tuple has `n3=7`.
Therefore, inside the stated parent class, central count seven is equivalent
to the entire proposed equality type.

The order-13 extension catalog excludes 11- and 12-rainbow facets only by
forcing host totals at least 19 and 17, respectively. It does not exclude a
13-rainbow facet. The order-14 translated-T11 table excludes host totals at
most 16 only for source counts at most six, not seven. The scalar boundary and
source-floor inequalities also do not contradict the proposed tuple. These
are scope checks of inherited statements, not reruns of their large proof
bundles.

## Exact support decomposition

Write `C` for central (type-`n3`) rainbows and `S_i` for type-`n2` rainbows
excluded exactly from facet `i`. The equality type is equivalent to

```text
R = C union S_0 union S_1 union S_2,
|C|=7, |S_0|=|S_1|=|S_2|=3.
```

These four sets are pairwise disjoint. Hence every facet contains 13 selected
Ls and every pairwise facet intersection contains ten. Every host L of
multiplicity zero or one is bichromatic.

## Translated-subtriangle floors

For every margin vector `u=(a,b,c)` of nonnegative integers, define a translated
unit-step source by adding `u` to its three barycentric coordinates. Its order
is `14-a-b-c`. A host L belongs to that copy exactly when `g_i >= u_i` for all
three coordinates. There are ten margin vectors of sum three (T11 copies) and
six of sum two (T12 copies).

The archived `ORDER14_EXTENSIONS.md` theorem states that when `r14 <= 16`,
every T11 copy has at least seven rainbows and every T12 copy at least ten.
These are necessary conditions on the support of any realization. They are
included verbatim as finite support sums; no extension catalog is regenerated.

## Aggregate gap cross-checks

For each host L define

```text
m = number of i with g_i >= 1,
alpha = number of i with g_i >= 2,
beta = number of i with g_i >= 3.
```

Its numbers of containing T12 and T11 copies are respectively

```text
w12 = binomial(m,2) + alpha,
w11 = (m-1)*alpha + beta + [m=3].
```

Let `A=sum(alpha)`, `B=sum(beta)`, and `A3=sum(alpha)` over only the seven
central rainbows. Summing the sixteen translated floors over the equality
support yields

```text
sum(six T12 counts) = 30 + A >= 60, hence A >= 30;
sum(ten T11 counts) = 7 + A + B + A3 >= 70,
                       hence A+B+A3 >= 63.
```

Since `A=A2+A3`, with `A2 <= 18` over the nine type-`n2` rainbows and
`A3 <= 21` over the seven central rainbows, it also follows that
`A3 >= 12` and `A2 >= 9`. These are redundant cross-checks of the same floors,
not independent lower-bound charges.

## Consumer boundary

A checked support is only a set of candidate rainbow positions. It is not a
proper coloring. A checked proper realization would give the local endpoint
`r14 <= 16`; a single infeasible support would exclude only that support. Even
a checked infeasibility of the entire support model would exclude only the
central-seven equality type, raising the necessary parent-class central floor
to eight without proving parent nonexistence or `r14 >= 17`.

No T15 child, full-square side-137 certificate, R3 improvement, or R4 consumer
follows without separate proofs.
