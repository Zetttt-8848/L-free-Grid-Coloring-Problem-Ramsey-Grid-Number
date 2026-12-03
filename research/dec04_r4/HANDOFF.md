# A four-color upper bound of 21,947,731

Every coloring of the entire square of side 21,947,731 with at most four colors has a monochromatic directed equal-leg L. The previous bound in PR #20 was 21,947,741. This is a technical improvement to the four-color window argument. It makes no claim about the three-color number.

## Input and candidate card

The proof uses the window, Golomb thresholds, binary-source span lemmas and outer matching inequalities of the package `research/r4_mcf_minimax_20261126` at commit `3679a030cb3858168945efd9d5b4569ebe37cb35`, with compressed certificate SHA-256 `dedb95898bbe726843a68eb733fe8f0bc82c5399f3ea20085afdbd8f487c7c70`. Its proof and verification files are prerequisites. No new assumption about ternary sources is made.

**Limitation.** A band ties its integer block width and right endpoints to earlier binary capacity witnesses. The covering inequalities on its dual arcs do not depend on that width.

**Mechanism and test.** Transfer all contiguous-bin arc covers from archived binary band 37 at width 1790 to seven new widths. Reprice all intervals and check the row inequalities and the sign of the full-square contradiction at the preceding bound. Parameter optimization is the changed step.

**Statement.** The 570 rows in `certificate.json` bound the cardinality of every set with a proper binary strict source contained in an interval of the stated length. Each row gives (offset, cap, width, band index). Interval length is 21,975,000 minus the offset. Scores use zero-based indices into the seven bands. The final outer inequality below yields the unconditional square bound.

## Derivation

Let A be a set of k positions in an interval of p consecutive integers, with a proper binary coloring of its strict source. Use the six inherited nonnegative normalized windows G, the comparison tables H, their probabilities, and table excess alpha. Write E for the mean squared convolution norm and P = p + B alpha. The verified table coverage gives
`mean ||S-lambda H||^2 <= E - 2 lambda k + lambda^2 P`
for every positive lambda. A discrepancy D at the test value lambda = k/(P-D) therefore implies `k^2 <= (P-D) E`.

For each of the seven B in the certificate, assume p <= 21,950,000, k >= 456,588, p > D and p-1 >= 400 B. In each oriented end bin j, transport an archived inclusive block [l,r] to the local integer positions
`floor((l-1)B/1790)+1, ..., floor(rB/1790)`. Omit empty blocks. The floor map preserves disjointness. The same nonnegative arcs with integer multiplicities m cover each coarse window coefficient, exactly as at width 1790. For an arc [a,b] with b < j the length cost is the inherited binary capacity at (b-a+1)B. For b = j the length is at most (j-a)B plus the last transported position, minus one at the reversed end. These are the actual interval length bounds at the new width. Summing multiplicity times capacity bounds the occupied window mass, in units of 1/(20,971,520 B).

Consequently each price U (integer sum of arc costs) gives a normalized positive deficit at least `max(0,H - U*(21,950,000 + B alpha)/(20,971,520*456,588*B))`. This uses the weaker scalar at D=0 to lower-bound the deficit at the actual test scalar, since D is nonnegative. Squaring and summing over the disjoint positions, with the exact six probabilities, proves the seven values of D in the certificate. Arcs within one cover may overlap because they upper-bound mass using nonnegative coefficients. Different credited positions count different summands of the squared norm.

At lag h the starts of A-pairs split into two disjoint Golomb classes. With Q the archived upper bound on Golomb occupancy in an interval of a given length, the combined occupancy is at most Q(p-h)+Q(p-h-1), since at most one class contains the first interval position. Multiply these bounds by the exact dilated autocorrelations and include the zero-lag contribution k. For each row set k = cap+1 and p = 21,975,000-offset. The resulting energy upper bound E satisfies `k^2 > (p+B alpha-D) E`. Heredity excludes all larger cardinalities in that interval and all shorter intervals. Each of the 570 new cut positions extends the inherited interval length by between one and seven positions.

For the final square, at each main diagonal lag the four endpoint colors and three possible other completion colors give twelve classes, each admitting a proper binary strict source. Order them by their distinct first occupied position to apply the twelve staggered capacities, allowing empty classes. The original outer theorem bounds the number of equal-colored pairs M(d) by this sum, with its additional aggregate missing matches on isolated unit drops. Its quartic window w has decreasing positive correlations C(d). The sum of squares of four diagonal-color window masses is at least one quarter of the square of their total. Thus a proper coloring requires
`-3 n C(0) + 2 sum_{d>=1} (n-d-4 M(d)) C(d) <= 0`.
Substitution of the verified capacities and disjoint matching losses gives a lower bound on the left side. At n=21,947,731 the raw term is -23044564325832940446214096229311399686766675920. The 561 length-39 blocks and one length-28 block contribute 23981090017515074884699014875927929513497144864, leaving a strictly positive margin of **936525691682134438484918646616529826730468944**. At n=21,947,730 the new certificate gives -46893032033700989088655322591050555285020240.

## Verification and continuation

From this directory, with the prerequisite in the adjacent research directory, run

```sh
python ../r4_mcf_minimax_20261126/verify.py
python verify.py
python independent.py
```

The first command reproduces the inherited inputs. Each new checker accepts `--upstream PATH` to locate a separately pinned checkout. The first new checker instantiates new bands in the original exact verifier, including its per-bin downward rounding. The independent checker imports no upstream code, prices endpoints at a weaker scalar, sums energy by individual Golomb threshold, reconstructs the degree-nine correlations from ten literal products, and evaluates every physical lag directly. The inherited span, window and matching theorems have their mathematical proofs and original checkers in the pinned package. The two new checkers concern the extension.

Status: proved from the pinned, established inputs. The result is an upper bound; the exact four-color and three-color numbers remain open. To go further, refine the widths at the active rows, reprice Golomb thresholds at exact widths, or seek a stronger joint upper estimate for the two Golomb fibers per lag. Independently of the width change, a rowwise signed-mass correction is possible by summing the first power of the certified positive deficits and applying Cauchy to the uncredited positions. It has not been used in this certificate.
