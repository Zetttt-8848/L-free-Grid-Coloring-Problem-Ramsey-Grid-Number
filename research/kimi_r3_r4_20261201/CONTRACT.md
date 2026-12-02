# Activated candidate contract: order-15 rainbow budget

**Initial status: UNDECIDED. No new Ramsey bound.**

## Object and coordinates

For `n = 15`, use the strict triangle

```text
T_15 = {(x,y) : 1 <= x < 15, 0 <= y < x}.
```

It has 105 cells. For every `(x,y)` and positive `d` with `x+d < 15`, the
directed L is

```text
((x,y), (x+d,y), (x+d,y+d)).
```

There are 455 such Ls. A coloring is proper when no L is monochromatic. An L is
rainbow when its three cells use three distinct colors. The target is the
existence of a proper three-coloring with at most 16 rainbow Ls.

## Candidate card

- **Limitation:** the side-138 certificate retains scalar local rainbow floors
  but not the labelled near-extremal order-15 configurations. The current
  inherited floor is `r_15 >= 16`.
- **Mechanism:** a complete CNF representation of all 105 cells and 455 Ls,
  with two-way rainbow indicators and a two-way sequential cardinality counter.
- **Statement:** decide whether there exists a proper three-coloring of `T_15`
  with at most 16 rainbow Ls. The color count is three; the span/order range is
  exactly this finite triangle. `r_15 >= 17` is equivalent to nonexistence.
- **Cheapest test:** run two budgeted CaDiCaL branches with proof generation,
  without first enlarging any catalog or using a monolithic custom search.
- **Consequence:** a proper 16-rainbow witness refutes `r_15 >= 17`. A complete
  independently checked refutation proves it locally. The side-137 consumer
  still requires repacking and reoptimization; no `R_3 <= 137` claim follows
  automatically. Structural value only unless that separate bridge is closed.
- **Color scope:** R3, strict-triangle local level. No R4 transfer is asserted.

## Complete branch split

Use the extreme L

```text
E = ((1,0), (14,0), (14,13)).
```

Properness excludes a monochromatic E. Hence E is either bichromatic or
rainbow. Palette permutation gives two complete normalized cases:

1. bichromatic: E uses exactly colors `{0,1}`, with no fixed equal-corner
   pattern. The six words on two colors cover all three possible repeated
   pairs, including `(0,0,1)`, `(0,1,0)`, and `(0,1,1)`;
2. rainbow: colors `(0,1,2)` on E.

No geometric symmetry is used in this split. Every putative coloring has a
palette-permuted representative in exactly one case, with the same properness
and rainbow count. In particular, palette permutations preserve which corners
are equal, so fixing only `(0,0,1)` in the bichromatic case would be incomplete.
Both branch formulas and both outcomes are required for a global UNSAT
conclusion.

## Encoding requirements

- Exactly one color per cell: one at-least-one clause and three pairwise
  at-most-one clauses.
- All 455 properness constraints, one for each color.
- A rainbow indicator `q_L` for every L, with both implications:
  `q_L -> pairwise different colors` and `rainbow -> q_L`.
- A sequential counter whose auxiliary variables have explicit two-way
  recurrence semantics, plus clauses excluding the 17th true indicator.
- No exterior-budget cuts in the initial core formula. Thus the encoding does
  not depend on the older tight-shell classification or any unproved shortcut.
- Regression on small triangles whose minima are computed separately from the
  SAT solver by exhaustive physical-coloring enumeration, with known SAT and
  UNSAT cases. This enumeration shares `triangle()` with the encoder; any SAT
  witness accepted as evidence additionally requires the separate
  coordinate-reconstructing checker.

## Budgeted experiment and stop condition

Run CaDiCaL 1.9.5 with proof generation and at most **20,000 conflicts per
branch**. Record the CNF, result, and proof when produced.

- SAT: emit the literal 105-cell assignment and independently enumerate all Ls
  and the rainbow count.
- UNSAT in one branch: that branch alone is not enough. If both branches are
  UNSAT, the result remains UNDECIDED until the encoding, branch coverage, and
  both proofs pass independent checks.
- UNKNOWN, budget exhaustion, missing proof, or tool failure: UNDECIDED. Do not
  automatically increase the same budget or enlarge the instance.

## R4 decision for this round

No R4 computation is activated. The reviewed candidates collapse into Codex's
binary-source capacity/collision lane, Claude's ternary compatibility/MS*
lane, or the already refuted direct four-color local-rainbow route. A future
candidate must supply a nonzero universal local score, exact global incidence
accounting, and an uncharged quantitative full-square consumer before it is
run.
