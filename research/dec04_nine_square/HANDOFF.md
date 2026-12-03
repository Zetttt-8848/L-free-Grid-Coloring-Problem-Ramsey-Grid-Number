# Minimum rainbows in a proper three-color square of side nine

**Finite-checked theorem.** In every proper three-coloring of the full 9 by 9 square there are at least two rainbow directed equal-leg Ls. Two are attainable. There are exactly ten unordered pairs of physical Ls that can be the entire rainbow support, and exactly 2,631,744 labeled colorings attaining the minimum. On side eight there is a proper coloring with no rainbows. Consequently nine is the first side at which every proper coloring contains a rainbow. Every proper 10 by 10 square contains at least three rainbows.

A corner has cells (x,y), (x+h,y), (x+h,y+h), h>0. Proper excludes triples of one color, while rainbow means three distinct colors. These statements give square-local lower inequalities in every translated, positively dilated copy. The unrestricted three-color Ramsey interval remains 21 through 138.

## Proof and equality case

The 9-square has 204 literal corners. Index them starting at zero by increasing h, then x, then y. The two exhaustive calculations give the following pairs and multiplicities after fixing the label of one cell. Every fixed label receives exactly one third of the labeled colorings of each support, by palette symmetry.

| Pair of corners | Multiplicity with one label fixed |
|---|---:|
| 26, 32 | 10,944 |
| 33, 96 | 232,704 |
| 44, 59 | 10,944 |
| 51, 80 | 232,704 |
| 86, 87 | 138,240 |
| 86, 185 | 12,384 |
| 87, 199 | 44,352 |
| 95, 102 | 138,240 |
| 95, 202 | 44,352 |
| 102, 175 | 12,384 |

The first program allows at most two rainbows. It visits every legal extension of each partial assignment or rejects it by the following implications. A corner with no admissible proper outcome makes the branch impossible. A corner whose only proper outcomes are rainbow must consume one unit of budget. When the forced corners exhaust the budget, every other corner must be bichromatic. The program intersects each domain with its projections onto the remaining admissible tuples. Further restriction of a domain cannot undo an already forced rainbow. With budget left, two fixed equal labels exclude that label at the third point. The search branches on all labels still allowed for a selected cell. The first cell receives one label by palette symmetry. It visits 10,279,069 nodes and the 877,248 complete assignments above. No time or node cutoff enters the published enumerator.

The Java program fixes the first corner-site (0,0), generates all pairs of admissible neighboring masks, and computes the exactly-two-color and proper support tables separately. It uses a different variable order. Every count in the two independent outputs agrees. A third check reconstructs the 8-square and 9-square witnesses, with 140 bichromatic corners at side eight and 202 bichromatic plus two rainbow corners at side nine.

If a proper 10-square had just two rainbows, its 9-squares with origins (0,0) and (1,0) would each contain the same two physical rainbows. Translating every equality pair in the table by (1,0) yields a family disjoint from the unshifted one. The physical-coordinate check examines all ten pairs. This even proves the same lower bound of three on the 10 by 9 rectangle. Antidiagonal reflection gives the 9 by 10 rectangle. The overlap uses identical rainbow positions across restrictions of the same coloring.

For any nonnegative weights on the physical corners of a 9-square, a universal weighted floor is the smaller of the cheapest listed pair and the sum of the three least weights at distinct positions. A coloring with two rainbows is covered by the table. A coloring with three or more pays at least the three-weight sum. This supplies an oriented inequality on every square copy, including placements with different weights across the main diagonal.

## Replay

From this directory run:

    node enumerate.cjs
    javac Census.java
    java Census
    python -B check.py

The JavaScript run writes recomputed.json, which agrees with catalog.json. The Java run prints independent.txt. Both enumerators use integer operations and require only their standard runtimes. The final checker compares the support multiplicities, tests both explicit grids against every literal corner, and checks the no-common-support implication for the 10 by 9 rectangle.

## Candidate and continuation

Earlier lower inequalities primarily price strict triangular patches. The square catalog retains constraints where a proper square crosses both sides of a diagonal. Independent literal control grids probe the onset of forced rainbows. The full proof needs properness on every included corner; two-coloring the colors of isolated triples does not enforce this. Multiple square scores can be summed if the resulting physical load is charged on each corner. A Ramsey improvement requires an exact positive global contradiction after this accounting. The next local test is the extension of exactly-two-rainbow 9-square colorings into a 10-square under a bounded number of additional rainbows. A separate test prices the full ten-support disjunction in the side-137 optimizer.
