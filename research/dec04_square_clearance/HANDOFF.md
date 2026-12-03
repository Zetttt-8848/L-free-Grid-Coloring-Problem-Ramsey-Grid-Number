# Clearance changes the two-rainbow minimum on a 9-square

**Theorem (finite-checked).** In every proper ternary coloring of the full 16-square, the 9-square with lower-coordinate origin (4,3) has at least three rainbow directed Ls. An explicit proper 15-square has exactly two rainbows in its 9-square at (3,3). The other coordinates of the 9-square are obtained by adding 0 through 8 in each direction. In particular the minimum of two from [PR 42](../dec04_nine_square/HANDOFF.md) can be attained with three layers of clearance all around in a 15-square. One further layer on the lower-x and upper-y sides suffices to forbid equality. The unrestricted Ramsey endpoints remain open.

The translated and dilated version requires a copy of the entire indicated ordered 16-square in the host. Thus at a positive integer scale d the 9-square origin needs room for 4d below and 3d above its x-range, and for 3d below and 4d above its y-range. No symmetry exchanging these two asymmetric hypotheses has been assumed. The map (x,y) -> (15-y,15-x) preserves the directed triples as sets and preserves this placement.

## Restricting the equality case

Suppose the smaller square has only two rainbows. The exact 9-square census covers every one of its possible labelings, up to the initial color choice. Embed each in the given 16-square. Each exterior coordinate begins with three allowed labels. Whenever two sites of a physical L have the same fixed color, exclude that color at the third site. Stop at a contradiction or when propagation makes no further change. A legal extension would retain its actual color at every step. Of the 877,248 normalized equality colorings, exactly 2,400 pass this necessary condition. The outer cells need not yet form a proper coloring.

For each survivor retain its 8-square on local coordinates [1,8] x [0,7]. In the host this is [5,12] x [3,10]. Canonicalize by permutation of color names and reflection about the antidiagonal of the 8-square. The latter reflection is also the restriction of the antidiagonal symmetry of the 16-square (5+3+7=15). Reduction gives the fifteen words and multiplicities in reduction.txt. Dropping the outer row and column only weakens the fixed-color constraint. It suffices to refute each of these fifteen words on the whole 16-square.

For each word put exactly one of three colors at every site of the 16-square, forbid the three monochromatic patterns on every literal directed L, and fix the 64 indicated colors. The certificate core_proofs.json has a reverse-unit-propagation refutation for every word. The checker regenerates the clauses, validates every added clause by unit propagation with its negation, and requires the final empty clause. There are 642 checked clause additions across the fifteen cases. An independent ordinary domain search maximizing propagation among nearly determined sites also closed all fifteen cases. The 15-square control is checked site by site against all its literal Ls and against all 204 Ls of its central 9-square.

## Reproduction

From this directory, with Python 3 and a Java compiler/runtime on the path:

    python -B enumerate_cores.py
    python -B verify.py

The first program instruments the hash-pinned independent 9-square census at each complete coloring. It compares its original equality counts and the new survivor multiplicities to both archives. In discovery, a separate Node census and domain filter produced the same fifteen canonical words. The second program checks the RUP evidence and the control grid without a SAT solver. The 15 core refutations were discovered with SAT4J 2.3.6. With the same current directory, `python -B direct.py` independently refutes the projected words by exhaustive coloring in place of RUP. The two numerical contradiction margins for the global side-137 question belong to the separate certificate packages; the present statement is a local lower inequality.

## Research card

Counting only rainbow positions loses the actual colors at neighboring cells. Equality in a small square retains enough coloring information to exhaust its exterior extensions without enumerating a general 16-square. A permissive test using only single exterior sites left possibilities. Propagation followed by the 15 physical core refutations eliminated them at this placement. The explicit 15-square control delimits the clearance hypothesis. A next discriminator is to price the surviving *three*-rainbow profiles or seek a larger family of oriented clearance placements. Global use must charge each physical corner consistently across all placements.
