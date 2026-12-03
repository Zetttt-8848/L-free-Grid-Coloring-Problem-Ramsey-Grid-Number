# Nine palette-related rows is the exact partial-grid maximum at widths 20 and 21

Let $n$ be 20 or 21. Choose a word $w$ of length $n$ over three colors, a subset $I$ of row positions in the $n$-square, and an arbitrary color permutation $\pi_i$ independently for each $i\in I$. Assign $C(i,y)=\pi_i(w_y)$ on those rows. Call this partial coloring proper when every literal directed equal-leg L whose three cells are assigned is nonmonochromatic.

**Finite-checked theorem.** The maximum possible $|I|$ is nine at either width. In particular every proper full three-color square of side 20 or 21 has at most nine rows in any single palette orbit. Anti-diagonal reflection gives the corresponding column result, as all column words are reversed together. At least three different row orbits and three different column orbits are required. This theorem quantifies over all words and all row-position sets. The row shifts or reversals of individual words are not permitted by this orbit relation.

The nine-row witnesses in nine20.json and nine.json have 380 and 424 fully assigned physical Ls, respectively, with zero monochromes. Neither particular witness extends to the full square. At its unassigned cell (10,0) for side 20, or (3,0) for side 21, the pairs in the assigned rows already forbid all three colors. A different nine-row witness could have different extension behavior. The known proper side-20 matrix passes the restriction with 20 distinct row orbits and 20 distinct column orbits.

## Difference restriction and enumeration

Write $Y_c=\{y:w_y=c\}$. For each output color $a$, let $X_{c,a}=\{i\in I:\pi_i(c)=a\}$. Their positive difference sets satisfy

$$
\Delta X_{c,a}\cap\Delta Y_c=\varnothing.
$$

Indeed, an $i,i+d$ pair in the first set and a $y,y+d$ pair in the second give the monochrome at $(i,y),(i+d,y),(i+d,y+d)$. If ten rows are assigned, every word class $Y_c$ must consequently admit at least one compatible four-element row set, since some $X_{c,a}$ has at least four elements. The largest word color class has at least seven positions. Independent enumeration shows that no seven column positions admit five row positions with disjoint positive-difference sets on the 21-square, and the same holds on its 20-square subset. For the seven-position test, normalize the minimum of any proposed five row positions to zero and form its positive-difference graph on 21 column positions. For each of the 2,333 distinct graphs, exhaustive independent-set branching excludes seven column positions.

The first algorithm lists all subsets eligible for the four-row test, then lists every partition into three such subsets up to relabeling, sorted by class size with numerical mask ties. A missing color cannot occur in a ten-row candidate: a two-color word on 20 or 21 positions would have a color class of size at least ten, and the four-row test gives maximum size nine at either width. Choose the largest class $Y_0$. Its three output-color groups have sizes 4,4,2 or 4,3,3. Enumerate every disjoint triple of these row sets for which the difference condition holds. The ordering within equal-sized groups only chooses names for output colors. Each row now has only two possible palettes. For any rows $i<j$ at distance $d$, two palettes $\pi,\sigma$ are compatible exactly when no $0\le y<n-d$ has

$$
\pi(w_y)=\sigma(w_y)=\sigma(w_{y+d}).
$$

All literal triples on the chosen rows occur in one of these tests. Complete two-choice assignment search leaves zero possible systems.

| Side | Unordered word partitions after four-row test | Word and row-group assignments | Admitting ten proper rows |
| --- | ---: | ---: | ---: |
| 20 | 38,822 | 4,123,306 | 0 |
| 21 | 73,426 | 8,741,681 | 0 |

The separate verifier independent.cjs classifies column sets by an independent subset transform on difference masks. It computes six-by-six palette compatibility at each leg directly from the literal cell values. For each word, form a graph whose vertices are (row position, palette), with distinct positions adjacent exactly when both words are compatible. A ten-clique would be a valid partial grid. Translation lets its smallest row start at zero, and a common permutation lets its palette be the identity. The verifier tries all remaining vertices in increasing row order and intersects the six candidate masks after each selection. Its 52,648,449 and 79,591,430 recursion nodes exclude ten-cliques on sides 20 and 21. Its reached nine-row nodes supplied the two explicit witnesses. The universal upper and explicit attaining witnesses together prove the partial-domain maximum.

## Reproduction

From this directory run the following commands with Node.js and standard Python 3.10+ with assertions enabled. The two generated word lists are optional intermediates and are deliberately omitted.

    node recognize.cjs feasible20.json 20
    node palette.cjs feasible20.json 10 20
    node recognize.cjs feasible.json 21
    node palette.cjs feasible.json 10 21
    node independent.cjs 1000000 10 20
    node independent.cjs 1000000 10 21
    node independent.cjs 1000000 9 20
    node independent.cjs 1000000 9 21
    python -B check_witness.py

The word recognition, group assignment, independent clique counts, witnesses and literal replay have recorded outputs and file digests. The only external file used in the supplementary comparison is the existing 20-square in ../dec04_interior_insertions/paper20.json. All proof inputs for the sharp partial-row result are generated from the side alone.

## Candidate and next test

Separable periodic constructions can reuse a small family of words under independent recolorings. Counts of one word's individual color frequencies discard the row gaps and where the repeated colors occur. The new condition retains the two actual difference sets and then checks compatibility of every ordered palette pair. The nine-row examples saturate the partial-domain restriction, but the unassigned cells already obstruct their explicit extensions. A stronger full-square test is to enumerate partial maxima and require each unassigned cell to retain at least one color under all incoming pair requests. Only a universal extension obstruction over all maxima would prove a new full-square orbit cap of eight. This structural bound supplies no proper side-21 square or Ramsey endpoint improvement. The program remains open for unrestricted three-color squares.
