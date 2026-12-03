# Repair after inserting a row and column into the published side-20 square

**Finite-checked theorem.** Let $P$ be the 400-cell coloring in paper20.json. For any proper three-coloring $C$ of the full 21-square and any indices $r,c\in\{0,\ldots,20\}$, compare all 400 cells of $P$ with $C$ through the order-preserving map

$$
(i,j)\longmapsto (i+\mathbf1_{i\ge r},j+\mathbf1_{j\ge c}).
$$

The agreement fails on at least 16 old cells if $1\le r,c\le19$, on at least nine if either coordinate is interior, and on at least two for arbitrary insertions. These bounds allow arbitrary recoloring of all 41 new cells. A global palette permutation of $P$ gives exactly the same bounds by applying the inverse permutation to $C$.

| Insertion positions | Number of placements | Least certified repair lower bound | Largest certified repair lower bound |
| --- | ---: | ---: | ---: |
| Both indices interior | 361 | 16 | 61 |
| At least one interior | 437 | 9 | 61 |
| All positions | 441 | 2 | 61 |

These are minima and maxima of proved lower bounds. No matching proper repair is known. For the four boundary pairs $(r,c)=(0,0),(0,20),(20,0),(20,20)$ the individual bounds are 14, 23, 2 and 16, respectively. The earlier frozen-extension package treated four unsplit placements and explicitly left interior insertions open. Its source identifies $P$ as the matrix in Mammel, Smith and Yerger, arXiv:2502.05162v1, Figure 3. The input has zero monochromes among its 2,470 literal positive directed Ls. [Earlier extension proof and attribution](https://github.com/Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/blob/1780509ed6e066a80acdfea3d10382ae0dfcadcc/research/boundary_extension_20261108/lower/README.md).

## Why the certificates imply the theorem

Fix one insertion. For a proposed set of old cells $D$, pin just those cells in the physical 21-square to their colors in $P$. All other cells initially allow all three colors. If two cells of a literal L have a forced common color, delete that color from the remaining cell. Every such deduction holds in every proper extension. An empty color domain proves that at least one initially pinned cell must change. For each placement the stored lists of pinned supports are disjoint, so at least one distinct old cell must change per list element. Packing bounds from different placements concern different embeddings and are never added.

The shared input support lists contain 20,237 obstructions that replay by propagation. The difficult boundary insertion $(20,0)$ adds two supports. Here the checker can branch on an unresolved inserted-row or inserted-column cell, considering all its available colors. It drops constraints involving undetermined old cells when choosing shell subproblems; a contradiction in these weaker requirements suffices. Branching and removal rules enumerate all shell assignments still consistent with the retained requirements. The independent verifier rebuilds triples at the physical bend, tests literal pinned triples directly and otherwise propagates from a queue of forced cells. Across all 441 placements it verifies 20,239 obstructions and checks disjointness separately at each placement.

## Construction search

The three recorded searches start with independently chosen row/column insertions into $P$ and independently colored new cells. No old cell stays pinned during the search. At each move the algorithm selects a violated physical triple and tries a change to one of its cells, using dynamic clause weights and occasional random moves. Its 116 deterministic trajectories performed 130,640,000 moves. The three batches achieved 3, 3 and 2 defects. The best board, saved in search3.json, has exactly the physical defects $(x,y,d)=(6,0,1)$ and $(11,4,6)$. Among the six global palette permutations with or without anti-diagonal reflection of local71, the closest has Hamming distance 257. The 21-square contains exactly 2,870 tested Ls. The best board is improper and the unrestricted side-21 question remains open.

## Reproduction

Run from this directory. The independent verifier needs only Python 3.10+ with assertions enabled. It reads the compressed proof, both boundary supports, the archived local71 board in the sibling package and the three complete candidate grids.

    python -B verify.py

Optional regeneration uses Node.js and Python. File digests in SHA256SUMS use LF. The intermediate plain packings24.json is regenerated from code.

    node discover.cjs 0 441 24 packings24.json
    python pack.py
    node boundary.cjs 21 boundary.json
    node search.cjs 41027 12 120000 search.json
    node search.cjs 529357 40 350000 search2.json
    node search.cjs 19749111 64 1800000 search3.json
    python -B verify.py

The constructive limitation was the frozen exterior of known side-20 witnesses, and the test allowed physical rows and columns to be inserted at every position while releasing all old colors. The disjoint-support test converts local failures in an embedding into a simultaneous necessary edit count. These experiments give no upper or lower Ramsey endpoint improvement. The next construction test is to repair the distant two-defect board using changes on full signed diagonals or to start from a different proper 20-square. Counting two defects alone supplies no estimate of the required repair distance. The base is main commit 784b8e536bc068073195416f17bca941e1bbe442.
