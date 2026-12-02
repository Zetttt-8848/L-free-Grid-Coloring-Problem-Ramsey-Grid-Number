# Candidate contract: literal compatibility at the unique equality type

**Completed bounded-run status: one independently checked support was found.
Its fixed-support color formula returned UNSAT, and a separate four-L,
six-cell exhaustive certificate proves that this one support is infeasible.
All other supports and the full equality predicate remain UNDECIDED. No proper
coloring, general nonexistence statement, or new Ramsey bound is claimed.**

## Object and coordinates

For

```text
T14 = {(x,y) : 1 <= x < 14, 0 <= y < x},
```

order the 91 cells by `x` and then `y`. A directed L is
`((x,y),(x+d,y),(x+d,y+d))`, `d > 0`, inside T14. For each such L, define

```text
g = (x-y-1, y, 13-x-d),
```

and let facet `F_i` contain the L exactly when `g_i > 0`. Let `m(L)` be the
number of facets containing it and let `r_L` mean that its three cells have
three distinct colors. A proper coloring has no monochromatic directed L.
There are 364 host Ls, with 1, 33, 165, and 165 Ls of respective multiplicities
0, 1, 2, and 3.

## Exact proposition and quantifiers

The candidate predicate asks for one ternary proper coloring of all 91 cells
such that

```text
n0 = n1 = 0,
n3 = 7,
|V_0| = |V_1| = |V_2| = 3,
```

where `n_j = |{L : r_L and m(L)=j}|` and

```text
V_i = {L : r_L, m(L)=2, and L is not in F_i}.
```

The three `V_i` are pairwise disjoint, each with 55 underlying Ls. For a proper
coloring, these conditions are exactly equivalent to the round-3 equality type

```text
(t,n0,n1,n2,n3) = (16,0,0,9,7),
t0 = t1 = t2 = 13,
v0 = v1 = v2 = 3,
```

where `t` is the total number of rainbow Ls, `t_i = |R ∩ F_i|`, and
`v_i = |V_i|`. Indeed,

```text
n2 = v0 + v1 + v2 = 9,
t = n2 + n3 = 16,
t_i = n3 + n2 - v_i = 13.
```

Conversely the displayed equality type immediately gives the four selected
counting constraints. The unique type-`n0` L is the extreme L, so properness
and `n0=0` imply that it is bichromatic. The existence of rainbow Ls implies
that all three colors occur; no additional three-color premise is lost.

This predicate is strictly narrower than the unrestricted T14 parent question.
It does not ask whether an arbitrary proper T14 coloring has at most 16
rainbows, and it does not quantify over full-square colorings.

## Information retained that the incumbent loses

The aggregate relaxation retained total rainbow counts and facet
multiplicities but discarded cell colors. This test retains every shared cell
and the exact labels of the pair-facet intersections. It uses the same
incidences as the inherited identity and adds no new purported saving to the
facet floors or central-T11 theorem.

The first gate is an inheritance review: if an existing theorem already decides
the predicate, or supplies a strictly smaller complete finite question, the
SAT experiment will not be activated. If the proposed test would merely repeat
the previous unrestricted parent formula with a larger budget, it will be
replaced or stopped.

## Cheapest discriminating test and stop condition

The completed inheritance review does not decide the predicate. It supplies a
smaller support-first test using additional necessary conditions from
`ORDER14_EXTENSIONS.md`: in every proper T14 with at most 16 rainbows, each of
the ten translated unit-step T11 copies has at least seven rainbows and each of
the six translated unit-step T12 copies has at least ten. A copy with margin
vector `u` contains a host L exactly when `u_i <= g_i` for every coordinate.

First solve only for 364 binary rainbow-position variables, with the four
exact equality counts, zero type-`n0/n1` selections, and these sixteen
translated-subtriangle floors. This support model does not include cell colors.
If it returns a support, select that one support and require every selected L
to be rainbow and every other L to be exactly bichromatic while solving for
the 91 cell colors. Palette normalization may assign colors 0, 1, and 2 to the
three ordered vertices of one prescribed rainbow L; this is a global color
permutation and loses no realization of that support.

The combined wall limit for these target support/color stages is 120 seconds,
excluding small encoder controls. Run only one support solve and, conditional
on its model, one fixed-support color solve. Stop at a model, solver UNSAT,
UNKNOWN/interrupt, exhausted budget, or implementation mismatch. Do not try a
second support and do not rerun with a larger time or conflict budget.

Before activation, reconstruct all 364 Ls and all 10+6 translated copies.
Check all 27 local color assignments against prescribed-rainbow and
prescribed-bichromatic definitions, check cardinalities by direct enumeration,
and verify that archived W0 is accepted by its own exact-support color formula
but rejected by the equality-support formula. Monochrome and malformed inputs
must be rejected.

A support model becomes evidence only after an independent checker reproduces
all 16 positions and every translated floor. A full model additionally requires
the standalone 91-cell coordinate checker. Solver UNSAT is only a raw outcome
until a complete independently checked proof and branch coverage are supplied.
One fixed-support UNSAT excludes at most that support, not the equality type.
UNKNOWN, interruption, and unverified UNSAT are never global exclusions.

## Consumer chain if successful

- A checked model establishes a proper T14 coloring with 16 rainbow Ls and
  therefore supports the local endpoint `r_14 <= 16`, subject to the exact
  definition of `r_14` in the inherited records.
- A checked exclusion only of this equality type would raise the central count
  restriction within the already constrained parent class. It would not rule
  out other `(t,n0,n1,n2,n3)` vectors and would not prove `r_14 >= 17`.
- A T15 extension is a separate conditional task requiring every necessary
  geometric orientation and an independently checked child with at most 16
  rainbows. No T15 search is activated without a parent.
- A full-square arbitrary-coloring reduction and a positive uncharged margin
  are still required for any `R_3` improvement. There is no R4 consumer.

## Nearest known obstruction

The archived W0, W1, and W2 attain 17 rainbows, and their radius-two
neighborhoods contain no proper coloring with at most 16. That finite fact does
not exclude a distant witness. Conversely, a set of rainbow positions obeying
the four counts need not extend to a proper coloring. Earlier global budgeted
SAT outcomes were UNKNOWN and are not evidence for either answer.

## Status and evidence required

The package must include the candidate plan, exact encoder, standalone
coordinate checker, local controls, solver version and literal status, elapsed
time, variable/clause counts, raw result JSON, input/output hashes, and an
independent review. Any UNSAT-based finite exclusion additionally needs a
checked proof artifact with complete coverage; a bare solver return is not
sufficient. Reports must lead with the unchanged Ramsey-bound status unless a
separate complete full-square proof is actually produced.
