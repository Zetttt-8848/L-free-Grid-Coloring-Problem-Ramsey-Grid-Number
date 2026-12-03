# Complete binary sources and a minimal contiguous obstruction on mixed cells

**FINITE-CHECKED.** A specific ternary word of length 61 has proper binary strict sources on all three complete color classes. Its first 49 letters cannot occur on the diagonal of a proper three-color square. This obstruction already follows from the directed corners having at least two cells with equal-colored diagonal endpoints. Every proper contiguous substring of that 49-letter block passes the same test, with its source colors free to change. The new evidence concerns a fixed word. The full-square value of `R3(L)` remains open.

## The test

Let `w` be a ternary word on positions `0,...,n-1`. Index the lower triangle by `(x,y)` with `0 <= y <= x < n`. Call a cell prescribed if `w[x] = w[y]`, including the diagonal. Assign one of three colors to every cell. At `(x,x)` require `w[x]`. At a strict prescribed cell `(x,y)` require a color different from `w[x]`, since `(y,y),(x,y),(x,x)` would otherwise be monochromatic. A mixed cell has unequal diagonal endpoint colors and all three labels available. Check every physical corner `(x,y),(x+h,y),(x+h,y+h)` for `h>0` for which at least two cells are prescribed. Any properly colored full square restricts to a legal assignment of this test. It is hereditary under restriction to contiguous substrings of the diagonal: translating both coordinates preserves the directed corners and the prescribed-cell predicate.

The earlier 36-position example admitted three-color assignments satisfying all such corners. Adding the corners with one prescribed cell excluded that particular word. Here the complete binary strict sources and the two-prescribed-cell test already have different outcomes, and the shortest failing contiguous block is determined inside the reported prefix. [Earlier fixed-word tests](https://github.com/Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/blob/3679a030cb3858168945efd9d5b4569ebe37cb35/research/boundary_certificates_20261115/README.md) and [arithmetic-window gluing at side 137](../dec04_r3_diagonal_gluing/README.md).

## Positive evidence and obstruction

- The [61-letter word and its three source tables](sources61.txt) give a binary label to every strict cell with equal diagonal endpoint colors, separately within each class. The classes have 20, 20 and 21 marks, with 190, 190 and 210 cells. Their full strict sources contain 378, 326 and 371 directed Ls. Each L uses both labels. Bits in each table run through the smaller endpoint first, then the larger endpoint, in increasing order. For a class with diagonal color `c`, any bijection from the two bits to the other two colors supplies the permitted palette.
- The first 48 positions and positions 1 through 48 of this word have [distinct direct](prefix48.txt) [triangle assignments](suffix48.txt). Each lists 1,176 ternary cells in increasing `y`, then increasing `x`, with the corresponding word on the first line. The respective tests contain 5,184 and 5,177 physical directed corners. Both assignments pass, and restriction covers every proper contiguous substring of positions 0 through 48.
- On all 49 positions, the test gives 1,225 cells and 5,508 directed corners. Encode each cell by three one-hot variables, add the diagonal and strict prescribed constraints, and forbid each monochromatic color on each included corner. This gives 3,675 variables and 21,849 clauses. The [25,322-addition RUP refutation](proof49.rup.gz) ends with the empty clause. For each addition, assuming the negation of all its literals and propagating the preceding clauses produces a contradiction. Thus the 49-letter word cannot appear in a properly colored square. The same reasoning excludes occurrences at any positive integer stride by simultaneous dilation of both coordinates.

The word was found by searching for a partition with three feasible binary sources. SAT4J 2.3.6 supplied positive tables and an initial RUP trace, which was trimmed by retaining implication dependencies and replayed in full. Both included verifiers generate all constraints directly and check both the assignments and the compressed proof. The Java verifier enumerates corners by their common step and right-hand column. The Python verifier starts at each left-hand cell. They use different orders and implementations for unit propagation. All verification runs without a SAT solver.

## Reproduce

From the repository root, with Python 3.8+ and JDK 17+, run:

```
python -B research/dec04_r3_mixed_cells/verify.py
java research/dec04_r3_mixed_cells/Independent.java research/dec04_r3_mixed_cells
```

[Python output](output.txt) and [Java output](independent.txt) give the exact counts. This checkpoint starts from `58e5b6d` on main. The obstruction complements the exact thresholds in the preceding arithmetic-window package. It leaves open whether sufficiently many obstructions of this form exclude all side-137 diagonal words.
