# A certified packing and price cover at the repriced side-137 weights

Starting from PR 35's recomputed 8,099 coupon prices and PR 30's
placement-and-cap prices, the signed side-137 margin is
-1,699,821,800,418/16. At these same weights, 583 physical-L-disjoint
ten-cell triangles save 27,551,732,795/16. The resulting guaranteed
margin is -1,672,270,067,623/16, so 21 <= R3 <= 138 remains the
verified interval. The achieved deficit is 104,516,879,226.4375.

## Upper ceiling and proof

Use the literal T5 channel scores and definitions from PR 35. For
each admissible copy i let s_i be the sum of its ten individual maxima
minus its best joint proper score, in numerator units. The full scan
enumerates all 276,390 copies and all 2,850 possible proper channel
patterns. Exactly 2,926 copies have s_i>0, with total 111,388,414,554.
The initial greedy choice saves 25,554,711,587 on 562 copies.

The provided stronger integral packing is a set of 583 copies whose
physical Ls are disjoint. Cells may overlap. On every proper coloring,
the weighted upper score improves by at least the sum of their s_i.
Independent literal enumeration of all 3^9 colorings up to the first
cell's color on every chosen copy reproduces this sum.

For a universal upper limit on the method, packing.json supplies
nonnegative integer charges y_e on 1,625 physical Ls. Every positive
row i satisfies sum_{e in i} y_e >= s_i. For any nonnegative fractional
packing t_i with sum_{i containing e} t_i <= 1, it follows that

    sum_i t_i s_i <= sum_e y_e = 31,158,009,707.

All quantities in that display are numerator units over 16. The verifier
checks every row and every supplied integer directly, independently of the
LP and integer optimization used to find the witnesses. Thus no integral
or fractional packing of these local savings at these prices can reduce
the deficit below 1,668,663,790,711/16 = 104,291,486,919.4375.
The optimum packing lies between the two certified scores. A proof
coupling overlapping triangles through a common channel assignment or
changing the global prices is outside this obstruction.

## Reproduction

Use the pinned December 2 source checkout at commit
1780509ed6e066a80acdfea3d10382ae0dfcadcc with original LF bytes, Python 3,
NumPy and Node.js, and create an empty temporary directory WORK. From this
package, replace INPUT and WORK with their paths.

    python ../dec04_joint_stars/prices.py INPUT WORK/original.npz
    python export.py WORK/original.npz INPUT WORK/repriced.npz
    python ../dec04_ten_cells/prepare.py WORK/repriced.npz WORK
    node packing.cjs WORK
    python replay.py WORK/repriced.npz WORK/selected.json

The exporter replays the pinned repricer and checks its exact initial
margin. The Node verifier uses PR 35's hash-pinned scanner, archives the
selected copies in WORK, and rechecks all cover inequalities. The separate
literal replay changes only the expected integer in PR 35's pinned checker.
Expected outputs are output.txt and replay.txt. To run optional price and
packing discovery, pass --discovery-input to the Node verifier, then use
python discover.py WORK (requires SciPy). Discovery is time-limited for the
integer program; the supplied integral witnesses determine the results.

Status: finite-checked stronger negative score and proved impossibility
for the specified fractional packing architecture. To resume, test a
constraint on intersecting triangles that cannot be written as a fractional
packing of the same individual savings, or change the base prices.
