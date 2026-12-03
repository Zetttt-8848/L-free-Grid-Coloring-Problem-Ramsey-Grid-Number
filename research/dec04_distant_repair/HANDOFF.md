# Three distant candidates require at least 33 physical recolorings

**Finite-checked theorem.** Let $B$ be any of the three explicit full 21-squares recorded in the side-20 insertion searches, after any global permutation of the three colors and optionally the map $(x,y)\mapsto(20-y,20-x)$. Every proper three-color 21-square differs from $B$ at 33 or more cells. The resulting 36 centers have minimum pairwise Hamming distance 171. Consequently their radius-32 balls are disjoint. Together they contain exactly

$$
36\sum_{j=0}^{32}\binom{441}{j}2^j
=808848218265642250268073262487014232055337433502998086288620
$$

ternary colorings, all improper. This is a restriction on full-square colorings in the specified balls. The lower and upper bounds on the unrestricted Ramsey number remain 21 and 138.

The distant search produced two representative boards with three monochromes each and another with two. This tests whether a small defect count in these distinct search basins can be repaired by changing at most 32 cells. The older local71 and rescue experiments used other centers. Although palette permutations preserve equalities, reflections must respect the directed configuration. The anti-diagonal reflection used here takes the ordered three cells of each positive directed L to a positive directed L in reversed endpoint order. As a coordinate permutation it preserves Hamming distances.

## Exhaustive repair

Maintain a baseline completion, fixed decisions and a budget equal to the remaining allowed differences from the original seed. Every currently monochromatic triple requires at least one change on an unfixed site. A triple with all sites fixed rules out its node. Any packing of violated triples with disjoint sets of still-editable sites lower-bounds the remaining edits. Thus a packing of size greater than the budget can be pruned.

In repair.cjs, choose one violated triple and branch by its first changed eligible vertex, trying both other colors there. Fix earlier vertices of that triple at their original color. Every proper target consistent with the current decisions and budget must occur in one child. Editing a fresh site spends one budget unit and locks its final color. The unassigned cells retain their seed colors in the provisional board. If the budget is exhausted, accept exactly when all literal triples are proper. Each search stopped by exhaustion before its node limit.

Independent.java uses independently synthesized incidence lists indexed by physical bends, a BitSet for active violations, another branching order and a binary partition at one selected vertex. Its children either fix the current baseline or change the vertex to one of its other colors. It has no node or time cutoff. Its results coincide with the direct search at all three centers.

| Input under ../dec04_interior_insertions | Literal monochromes | First-changed-site nodes | Single-site branch nodes |
| --- | ---: | ---: | ---: |
| search.json | 3 | 14,584,111 | 21,925,498 |
| search2.json | 3 | 26,956,221 | 20,773,831 |
| search3.json | 2 | 34,739,757 | 37,522,645 |

The orbit checker enumerates all 630 pairwise center distances and recounts every physical L on every center. The desired edit distance could exceed 33. The theorem does not cover balls around other seed matrices.

## Replay

Use Node.js, a Java 11 or newer source-file launcher and Python 3.10+ with assertions enabled. Run from this directory. Exact stdout for each search and the final counting check is stored here.

    node repair.cjs 32 65000000 search
    node repair.cjs 32 65000000 search2
    node repair.cjs 32 65000000 search3
    java Independent.java ../dec04_interior_insertions/search.json 32
    java Independent.java ../dec04_interior_insertions/search2.json 32
    java Independent.java ../dec04_interior_insertions/search3.json 32
    python -B check_orbits.py

The numerical evidence depends on the three inputs in PR 39, merged at c5ac4fe008692da4688252591fa96ab9e1b2aa6f. Their manifest accompanies that package. A next construction test should free entire lines at once or change the construction family, permitting many coordinated edits. Simply reducing either of the current defect counts by one would still leave an improper board unless the starting count is one.
