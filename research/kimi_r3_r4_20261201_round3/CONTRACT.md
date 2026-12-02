# Candidate contract: central-T11 intersection floor and bounded repair

**Final status: P1/P2 proved and independently checked; P3 finite-checked with no parent found. The unrestricted parent question is UNDECIDED. No new Ramsey bound.**

## Object and coordinates

For integer `n`, write

```text
T_n = {(x,y) : 1 <= x < n, 0 <= y < x}.
```

A directed L is `((x,y),(x+d,y),(x+d,y+d))` with integer `d > 0` inside the
triangle. A proper three-coloring has no monochromatic L; a rainbow L uses all
three colors.

For a T14 L with base `(x,y)` and step `d`, define

```text
g = (x-y-1, y, 13-x-d).
```

For `i = 0,1,2`, facet `F_i` contains the L exactly when `g_i > 0`. These are the
same three unit-step T13 facets used in round 2. Let `C = F_0 ∩ F_1 ∩ F_2` as a
set of directed Ls.

## Exact propositions and quantifiers

### P1. Coordinate identity

`C` is exactly the set of 165 directed Ls internal to the central T11 embedded
by `(X,Y) -> (X+2,Y+1)`. The host has 364 Ls, partitioned by facet multiplicity
into `1,33,165,165` Ls of types `n0,n1,n2,n3`, respectively. Each facet has 286
Ls and each facet exterior has 78 Ls. These claims require literal coordinate
reconstruction, not inference from a drawing.

### P2. Exact intersection identity and necessary floors

Consider every proper three-coloring of T14 with `t <= 16` rainbow Ls and at
least 13 rainbows in each `F_i`. Write `t_i = |R ∩ F_i|`, let `n_j` count
rainbows belonging to exactly `j` facets, and put `c = n3`. Then

```text
sum_i(t_i) = n1 + 2*n2 + 3*n3,
n3 = sum_i(t_i) - 2t + 2*n0 + n1,
c >= 39 - 2t + 2*n0 + n1 >= 39 - 2t.
```

The inherited extension theorem in `LOCAL_RAINBOW_MINIMA.md` makes every facet
floor `t_i >= 13` necessary for every proper T14 with at most 16 rainbows. It is
not rerun in this round. The unique type-`n0` L is the extreme L, so `n0` is zero
in the bichromatic extreme branch and one in the rainbow extreme branch. Thus,
for `t = 15,16`, the respective refined floors are

```text
bichromatic: c >= 9+n1,  c >= 7+n1;
rainbow:     c >= 11+n1, c >= 9+n1.
```

The aggregate integer relaxation has 76 projected count vectors. Every one can
be refined to labelled facet counts satisfying all three individual floors. The
smallest central count in this relaxation is seven, and the only equality type
is `(t,n0,n1,n2,n3) = (16,0,0,9,7)` with all `t_i = 13`. This is tightness of
the counting constraints only, not a proper-coloring construction.

The weaker uniform floor `c >= 7` also follows directly from the archived
translated-T11 extension theorem in `ORDER14_EXTENSIONS.md`. Consequently, P2 is
an exact repacking of inherited information, not a new independent saving.

### P3. Three explicit radius-two neighborhoods

Use these three distinct archived proper 17-rainbow T14 words:

- `W0`: `research/boundary_certificates_20261115/triangle_literal_examples.json`;
- `W1`: `source_order = 11`, `cutoff = 5` in
  `research/weak_triangle_20261123/data/order14_extension_minima.json`;
- `W2`: `source_order = 12`, `cutoff = 8` in the same extension file.

For each word `w`, enumerate every ternary coloring of the same 91 cells at
Hamming distance at most two from `w`. Determine the number and complete
rainbow-count distribution of the proper colorings found, together with their
minimum rainbow count. Each neighborhood has exactly

```text
1 + 91*2 + C(91,2)*4 = 16,563
```

evaluations, for 49,689 evaluations across the three neighborhoods. Repetitions
across different source neighborhoods are counted separately; no global
distinct-coloring count is claimed. This proposition concerns three explicit
finite neighborhoods, not all T14 colorings and not the true local minimum.

## Information retained and inheritance boundary

Round 2 retained each separate facet count but did not identify or count the
labelled triple intersection. The present object is the central-T11 rainbow set
and its exact multiplicity bookkeeping. It is related to earlier records as
follows:

- `SOURCE_FLOORS.md` already assigns weight `6+5j` to a host L belonging to `j`
  facets. The present identity must not be added again to that weighted score.
- In `ORDER14_BOUNDARY.md`, `d2,d3` count rainbows meeting exactly two or three
  outer sides; they correspond respectively to `n1,n0` here.
- `ORDER14_EXTENSIONS.md` already implies the uniform central-T11 floor seven
  under the same total budget. The refined formula retains `n0,n1` explicitly.

The repair census asks whether the nearest known 17-rainbow objects contain a
cheap 16-rainbow repair, rather than asking another unrestricted solver run to
rediscover one.

## Cheapest discriminating test and stop condition

First reconstruct all 364 host Ls from coordinates. Check the 165-L central
identity, the three 286-L facet sets, every L's facet multiplicity, the exact
count identity on all three witnesses, and the complete aggregate integer
relaxation. Independent mathematical review has approved P1/P2 and their tight
counting boundary. Any implementation mismatch stops use of the floor.

Next perform exactly the 49,689 source-neighborhood evaluations in P3. Record
each source's proper count, histogram, minimum, and any parent with at most 16
rainbows. Stop after
radius two, including after failure. Do not enlarge the neighborhood or rerun
the previous UNKNOWN SAT formula.

## Consumer chain if successful

- P1/P2 provide only necessary restrictions on the existing parent class; alone
  they imply no existence, nonexistence, or Ramsey bound.
- A proper radius-two coloring with at most 16 rainbows is a candidate T14
  parent. It must independently pass all 364-L, facet-floor, central-floor, and
  palette-normalization checks before improving the local upper endpoint to
  `r_14 <= 16`.
- A verified parent has no T15 consequence until extended in every required
  geometric orientation and independently checked as a child with at most 16
  rainbows.
- Failure in these radius-two neighborhoods does not prove `r_14 >= 17`, parent
  nonexistence, or any bound on `r_15`.
- No side-137 full-square certificate is supplied by any of these finite local
  statements.

## Nearest known obstruction

The inherited local interval is `15 <= r_14 <= 17`, and the archived colorings
attain 17. A local repair failure would not exclude a distant 16-rainbow
coloring. The project obstruction ledger also warns that fixed-boundary repair
distance does not prove global nonexistence. The central inequality is an
aggregate consequence of facet floors and must not be presented as an
independent second saving or added twice to the same count.

A separate data review found that the optional CLI in round-2
`verify_parent_witness.py` constructs facet Ls by indexing a coordinate tuple
with a cell tuple, causing a `TypeError`. That CLI was not used for the round-2
UNKNOWN results and is not reused here. The present verifier independently
reconstructs coordinates and does not import either production script.

## Status and evidence required

P1/P2 require a complete elementary proof plus independent coordinate and
arithmetic checks. P3 requires complete radius coverage, literal properness and
rainbow counts, and saved raw results. Any new parent requires a standalone
checker that imports no experiment code. No UNSAT claim is made in this round.
No full-square Ramsey statement follows without a separate arbitrary-coloring
consumer and exact joint accounting.
