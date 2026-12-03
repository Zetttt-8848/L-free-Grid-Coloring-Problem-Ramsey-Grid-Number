# Two exact arithmetic-window thresholds on one 137-position diagonal

**FINITE-CHECKED counterexample to local-to-global gluing.** There is a ternary word on 137 positions for which each diagonal color class separately admits a proper binary strict source in every arithmetic window of up to **42** positions. One window of **43** positions fails. When all windows must agree on shared physical cells, the corresponding exact last feasible width for the same word is **20**. Width **21** already fails. These two gaps are measured at the same three-color upper-bound frontier and with the same ternary word.

## What an arithmetic-window test requires

Index positions by `0,...,136`. For a ternary word `w`, let `A_c` be the positions with letter `c`. For finite `A`, use the strict source `V(A) = {(x,y): x,y in A and x>y}`. A proper binary assignment labels its cells 0 or 1 and excludes monochromatic triples `(x,y),(x+t,y),(x+t,y+t)` for every positive integer `t`.

An arithmetic window `P` of width at most `m` is any progression of up to `m` positions in this domain with positive integer step. The **individual** test asks for a binary assignment of `V(A_c intersect P)` for every `c,P`. Each assignment may be chosen independently. The **common** test asks for one binary assignment of `V(A_c)` for each `c`, whose restriction is proper in every such `P`. The two tests become at least as strong when `m` increases. Every proper full square induces both tests at every width. Indeed for `u<v` of one diagonal color `c`, the cells `(u,u),(v,u),(v,v)` form a directed L, which forces `(v,u)` to use one of the other two colors. Their actual square colors give a common binary assignment. Consequently the individual width-42 test alone cannot rule out all length-137 diagonal words. The word in this certificate is excluded by the common width-21 test. Whether this test excludes every ternary diagonal word of side 137 is open.

## Evidence and completeness

1. [The word](word.txt) has color counts `(46,46,45)`. For each stride from 1 to 136, split the positions into complete residue-class progressions and take every consecutive block of 42 terms, or the whole progression if it is shorter. Each shorter arithmetic window in that progression is included in a listed block. Singletons have empty strict sources. This gives 4,851 maximal windows of two or more positions, counted with their stride and start. For each of the three colors, normalize its marks within the window by translating the least mark to zero and dividing by the greatest common divisor of their differences. Both operations preserve every directed equal-leg L. Every source on at most two marks has fewer than three cells. The remaining windows use [528 normalized binary tables](models.txt). Direct inspection of all physical corners verifies properness.
2. In the interval `[35,77]` of 43 positions, the [sixteen listed marks](local43.txt) have color 1. Their complete strict source has 120 cells and 206 directed Ls. The [417-step proof](local43.rup) establishes that both color choices cannot avoid all monochromatic triples on this one source.
3. The [three common bit strings](joint20.txt) assign all 3,060 physical cells once. In windows of width at most 20 they cover 994, 1,126 and 914 distinct directed corners, respectively. Each has both bit values. Individual masks and common masks number cells by the lower coordinate, then the larger coordinate, both increasing.
4. At width 21, use the [34 indicated marks](core21.txt) of color 1. Across all windows of up to 21 terms they induce 643 physical corner constraints on 561 shared cells. Their [1,159-step proof](core21.rup) derives the empty clause. The Python checker recognizes an admissible corner on mark positions `u,v,u+t,v+t`, `u<v`, by its shortest containing arithmetic progression. That progression has `1 + (v+t-u)/gcd(v-u,t)` terms. The Java checker independently enumerates all windows, all elbow cells and valid equal legs, deduplicating the physical corners.

Each RUP refutation starts from the positive and negative three-literal clauses for every corner. A unit clause sets the first cell to bit 1, using global binary label interchange. Each derived clause is checked by unit propagation after assuming its negation. Receiving a contradiction for the final empty clause refutes the original formula. Replaying a proof with previously derived clauses retained is valid even when its generator requested deletion. The Python checker repeatedly scans all clauses. The Java checker propagates using literal occurrence lists. Neither verifier needs a SAT solver.

## Reproduce

From the repository root, with standard Python 3.9+ and JDK 17+, run both commands. Python assertions must be enabled.

```
python -B research/dec04_r3_diagonal_gluing/verify.py
java research/dec04_r3_diagonal_gluing/Independent.java research/dec04_r3_diagonal_gluing
```

[Python output](output.txt) and [Java output](independent.txt) record the counts. The word was obtained by swapping two letters and testing the strict sources on the resulting windows. SAT4J 2.3.6 provided the binary tables and the proof traces. All mathematical evidence is contained in this directory. The baseline for comparison is main commit `784b8e536bc068073195416f17bca941e1bbe442`. The verified full-square interval at that checkpoint was `21 <= R3(L) <= 138`.
