# Candidate contract: near-extremal order-14 parent with facet floors

**Final experiment status: UNDECIDED after both branches returned UNKNOWN. No new Ramsey bound.**

## Object and coordinates

For integer `n`, write

```text
T_n = {(x,y) : 1 <= x < n, 0 <= y < x}.
```

A directed L is `((x,y),(x+d,y),(x+d,y+d))` with integer `d > 0` inside the
triangle. A proper three-coloring has no monochromatic L; a rainbow L uses all
three colors.

The parent domain is T14, with 91 cells and 364 directed Ls. Its three unit-step
T13 facets are obtained by deleting one outer side. Equivalently, their
barycentric translations `(a,b,c)` are the three nonnegative triples with
`a+b+c=1`, and a source cell `(x,y)` maps to `(x+a+b,y+b)`.

## Exact proposition and quantifiers

Decide whether there exists a proper three-coloring of T14 satisfying both:

1. the total number of rainbow Ls is at most 16;
2. for every one of the three T13 facets, the number of rainbow Ls internal to
   that facet is at least 13.

These are all three translated unit-step T13 copies in T14, not a selected
subset.

The inherited theorem in `LOCAL_RAINBOW_MINIMA.md` states that every proper
unit-step triangle of order at least 14 with at most 16 rainbows has at least
13 rainbows in every translated unit-step T13. Thus condition 2 loses no parent
that could occur in a T15 coloring with at most 16 rainbows.

## Information retained that the previous run discarded

The previous T15 experiment retained only the total rainbow counter. This
candidate retains the labelled rainbow counts on all three T13 facets and uses
the proved order-13/14 extension obstruction before solving. It also reduces
the first decision from 105 cells and 455 Ls to 91 cells and 364 Ls.

## Cheapest discriminating test and stop condition

Use the already reviewed two-way rainbow clauses and sequential-counter
recurrence. Add one independent at-least-13 counter per T13 facet and one
at-most-16 counter for the host. Keep two complete palette-normalized classes
for the extreme L:

- bichromatic: exactly colors `{0,1}`, with every repeated-corner position;
- rainbow: ordered word `(0,1,2)`.

Before solving, exhaustively test indicator semantics, upper and lower counter
assignments including every auxiliary value, facet geometry, and known small
positive/negative controls.

Run CaDiCaL with proof generation and at most 20,000 conflicts per branch. Do
not automatically increase the budget or add the larger T11/T12 floors after an
UNKNOWN. Stop on SAT, UNKNOWN, tool failure, or a completed independently
checked refutation.

## Consumer chain if successful

- A SAT parent is only a T14 existence witness until independently checked. It
  does not prove that it extends to T15 and does not change `r_15`.
- If a verified parent extends in a required geometric orientation to a proper
  T15 with at most 16 rainbows, the child refutes `r_15 >= 17`.
- Complete independently checked nonexistence of both parent branches proves
  `r_14 >= 17`. Every T15 restricts to a proper T14 face with no more rainbows,
  so it also proves `r_15 >= 17`.
- A full side-137 certificate is a separate consumer. No `R_3 <= 137` claim
  follows without that reconstruction and a positive exact margin.

## Nearest known obstruction

The inherited local interval is `15 <= r_14 <= 17`; a 17-rainbow T14 witness
already exists. Therefore nonexistence at budget 16 is not assumed, and a SAT
parent is a meaningful possibility. The previous T15 run returned UNKNOWN and
provides no evidence in either direction.

## Status and evidence required

SAT requires a literal 91-cell coloring independently reconstructed from
coordinates, all 364 Ls checked, total at most 16, and every T13 facet at least
13. UNSAT requires complete branch coverage and independent DRAT/LRAT checks
bound to exact CNF hashes. UNKNOWN, timeout, bare UNSAT, unchecked proofs, and
fixed-parent extension failures remain UNDECIDED for the unrestricted target.
