# December 4 frontier for directed equal-leg corners

| Full-square question | Verified evidence |
|---|---|
| Three colors | **21 <= R3 <= 138.** The complete side-20 coloring establishes the lower bound. The exact side-138 certificate has positive margin 1,659,966,634. A proper unrestricted side 21 and a positive universal contradiction at side 137 remain open. [Side-138 proof](https://github.com/Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/blob/3679a030cb3858168945efd9d5b4569ebe37cb35/research/r3_side138_20261126/README.md). |
| Four colors | **39 <= R4 <= 21,927,256.** A classical progression-free construction gives a complete side-38 witness. The new universal upper bound improves the earlier 21,947,741 by 20,485. [Checked construction](../dec04_construction/HANDOFF.md) and [proof with two exact verifiers](../dec04_layer_caps/HANDOFF.md). |

The latest upper proof keeps track of the unique parent of a matched pair on the main diagonal as two lags vary. A cap on every translated interval bounds the probability of a second match. Shared blocks of 5,000 anchors control the two boundary comparisons. All inputs required for the four-color proof are on main. The normalized contradiction margin is strictly between 0.280551 and 0.280552 at side 21,927,256 and negative at the preceding side. The proof and its independent implementation give identical rational numbers. From the repository root run:

    python -B research/dec04_layer_caps/verify.py
    python -B research/dec04_layer_caps/independent.py

## Three-color continuation from 784b8e5

The live main ref was `784b8e536bc068073195416f17bca941e1bbe442` before this continuation. There were 51 branches and 19 open PRs. At this checkpoint the full-square side-137 lower and upper scores from PR 44 are 139,784,629,549,793/128 and 145,999,787,736,814/128. Their ratio V/J is 1.044462386. Distinct certificates change the score normalization, so the ratio measures progress across these rounds. A contradiction requires V/J below one. At fixed PR 43 prices, every translated or dilated triangle cardinality inequality through order 40 combined has exact maximum gain 333,323,783,945/64 over the separate-corner price. The [primal and dual witnesses](../dec04_all_triangle_floors/HANDOFF.md) attain that maximum.

The [exact 9-square catalog](../dec04_nine_square/HANDOFF.md) identifies ten possible equality supports with two rainbows. The [enclosing-square certificate](../dec04_square_clearance/HANDOFF.md) forces a third at a specified placement in a 16-square, and gives a proper 15-square with exactly two in its center. For a separate route, [the diagonal with mixed-cell constraints](../dec04_r3_mixed_cells/README.md) shows what complete single-class sources miss. The new [row orbit bound](../dec04_translation_words/HANDOFF.md) requires three distinct row patterns and three distinct column patterns in any proper 21-square, even allowing palette permutations.

For pricing, use the PR 44 replay commands and keep the original December 2 inputs. For the square-local route run `python -B enumerate_cores.py` and `python -B verify.py` in dec04_square_clearance. The signed scores below document the earlier round.

## Earlier three-color restart

The signed side-137 margin progressed from -4,631,663,495,299/16 in the December 2 consumer to -1,672,270,067,623/16. The latter uses independent prices on 60,367 physical placement pairs, reprices 8,099 line constraints, and enforces actual proper color outcomes on 583 ten-cell triangles whose Ls are disjoint. An explicit dual cover of the physical Ls proves that *even the optimal fractional packing of these same savings at these prices* leaves a deficit of at least 1,668,663,790,711/16. To improve this part, a candidate has to change the prices, add constraints, or use shared outcomes across overlapping triangles. The result does not decide colorability of side 137. For the exact input pin, all commands, and the 1,625-entry cover see the [packing and cover certificate](../dec04_repriced_t5/HANDOFF.md).

In a separate test after that certificate, we tried a relaxation assigning colors separately in different groups of step sizes. Put s equal to the highest power of 5 dividing d. Group corners by s and the two anchor residues modulo s. Any translated triangle with steps d, 2d and 3d lies inside one group. In quotient coordinates (X,Y), use f((aX+bY+c) mod 5), with a,b,a+b nonzero modulo 5 and f using each ternary label at most twice. Every corner at an admissible step uses three distinct arguments of f and is therefore proper. The same group coloring simultaneously respects the colors of cells shared by its triangles. Groups can disagree with each other.

At the PR 35 prices we minimized the four-channel loss across this family independently per group. Phase shift and unit rescaling reduce the slopes to three and the words to fifteen up to palette names. The summed minimum loss numerator is 130,895,395,739,579, far above the threshold 1,699,821,800,418 at denominator 16. Direct evaluation of the minimizing choice on every physical L gives the same sum. This family is insufficient to obstruct more general overlap-consistency methods. To reproduce, follow the first two commands in the [repricing handoff](../dec04_repriced_t5/HANDOFF.md), then:

    python -B research/dec04_frontier/five_adic.py WORK/repriced.npz

For the construction endpoint, any proper side-21 square must split at least eleven residue classes of x+3y modulo 26. A separate field-coordinate calculation excludes radius two about the archived local71 seed. Neither restriction covers all possible three-colorings. A concrete next test releases eleven residues, fixes the other fifteen and propagates the remaining physical triples with proof-producing search. See the [split-residue result](../dec04_split_fibers/HANDOFF.md) and [two-scale result](../dec04_signature_ball/HANDOFF.md).

## Remote baseline and coverage

At the start of this round the main branch was `1231d436d1990f22a9f421246c5b8fc51b66750f`. The actual remote inventory contained 33 branch heads and 18 open PRs. Running the repository's state refresher with `--fetch` identified the November 26 inventory as stale. The December 2 exact checkpoint was `1780509ed6e066a80acdfea3d10382ae0dfcadcc`, the December 2 handoff was `5226efedc4ef78a7c383b042611d7987a669dd90`, and Kimi round 4 was `9e8892e9493611f629c30b3388fc360336f7a2ad`. The inherited numerical proofs were checked against PR 20 at `3679a030cb3858168945efd9d5b4569ebe37cb35`. The original four-color verification, including its RUP proof data and 102,566 KD-tree boxes, passed before the new proofs replaced it. The [toolkit](TOOLKIT.md) records the precise source domains and reading coverage.

The [publication ledger](PUBLICATION_LEDGER.md) records the remote branches, commit hashes, PRs, verification and merge outcomes for the mathematical rounds. PR 23 is a stacked checkpoint on PR 20's branch, whose own base is also a research branch. Its independently derived successors are already integrated through PRs against main. The dated packages preserve their original scores and assumptions.
