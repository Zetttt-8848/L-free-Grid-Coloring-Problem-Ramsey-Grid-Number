# Joint boundary occupancy proves a four-color upper bound of 21,944,828

**Theorem.** Every coloring of the entire square of side 21,944,828 with at most four colors contains three identically colored cells at (x,y), (x+d,y), (x+d,y+d), for some positive integer d.

The proof uses an upper bound on the total size of twelve disjoint sets admitting binary strict sources. Keeping their disjointness in the boundary variance estimate improves the side by 2,913 relative to PR #20 (21,947,741), and by 2,903 relative to the repriced-window checkpoint (21,947,731). It avoids the binary-source MCF, RUP and outer matching computation. The only archived numerical inputs used concern ordinary Golomb sets and the common window. All inputs and their exact verifier are included here.

## Joint occupancy inequality

Let A_1,...,A_J be pairwise disjoint subsets of [0,p-1] with proper binary strict sources. Write k for their **mean** cardinality, including empty classes. Let w be one of the six nonnegative mass-one windows, T its comparison table, S_l the convolution of w with the indicator of A_l. Take expectations with the archived row probabilities. Each mark has expected coverage at least one, and the expected table squared norm is P=p+B alpha. Thus for every positive lambda,

    average_l E ||S_l-lambda T||^2 <= E_total - 2 lambda k + lambda^2 P,

where E_total is the averaged squared convolution norm. At each table position y, disjointness and nonnegativity give

    sum_l S_l(y) <= (1_[0,p-1] * w)(y) = W(y).

Convexity gives the pointwise lower bound

    average_l (T(y)-S_l(y)/lambda)^2 >= max(0,T(y)-W(y)/(J lambda))^2.

Take lambda=k/(P-D). If the weighted sum of these positive-part squares over disjoint positions is at least D, then k^2 <= (P-D) E_total. This proof applies even if the class cardinalities differ.

Use J=12, B=1850, p<=21,945,000, k>=456,500, p-1>=400B. The test value is D=1811. A coarse window row G has 200 entries summing to 20, each replicated B times and scaled by 1/(20B). The left and right end bands of the table have 200 replicated bins each with the corresponding entries of H, and middle entries are 1. At position t=1,...,B in end bin j in its orientation, W equals

    (sum_{a<j} G_a + (t-e)G_j/B)/20,

where e=0 on the left and e=1 on the right. On the right the entries G,H are read in reverse order. The one-position difference follows from the last table position p+200B-1 lying just after the latest possible occupied window position p+200B-2. Use the uniform bound 1/(J lambda) <= (21,945,000+B alpha-D)/(12*456,500). The two end bands are disjoint. The independent checker sums every physical position literally at D=1811. The main checker evaluates the squared positive part of an arithmetic progression and uses successive weaker scalars. Both certify the claimed lower bound. The intermediate discrepancy at scalar zero is used only as a lower estimate at the final test value.

## Geometry and two transfers

Use positions 0,...,n-1 on the main diagonal. At a fixed positive lag d, partition equal-colored diagonal pairs with start u according to their common diagonal color c and the color e of (u+d,u). These colors differ. The twelve sets of starts are disjoint. For any two starts u<v of one class, (v+d,u) avoids c by the diagonal endpoints (u,u),(v+d,v+d), and avoids e by the two completions (u+d,u),(v+d,v). Translating the first coordinate back by d gives a proper at-most-two-colored strict source on the class, meaning all ordered cells (v,u) for u<v in the class.

In any such binary source on a set A, fix h>0 and partition its starts x with x,x+h in A by the color f of (x+h,x). For any two starts u<v in one part, (v+h,u) has the other color, by the L from (u+h,u) to (v+h,v). Hence this part is Golomb: otherwise two starts x,x+g and two starts y,y+g in that part, x<y, g>0, would force the three cells (x+g+h,x), (y+g+h,x), (y+g+h,y) all to the other color. Consequently at most Q(p-h)+Q(p-h-1) starts are possible, since the two disjoint Golomb sets cannot both contain the first index. Here Q(s) caps cardinality in s positions and y=x+g is permitted.

Write a_h for the expected window correlation at lag h. It follows that

    E_total <= k a_0 + 2 sum_{h=1}^{200B-1} [Q(p-h)+Q(p-h-1)] a_h.

The packed input proves 201 lower length thresholds L_s for Golomb sets with s=4600,...,4800. On the checked range, Q(t)=4599+count(L_s<=t). With a_0=r_0/(B*den) and a_{jB+t}=((B-t)r_j+t r_{j+1})/(B^2 den), the last display and the common-scalar inequality give a quadratic in M=12k, total cardinality of the twelve classes. Round down its positive root to obtain U(p). Both checkers test the strict inequality at M=U(p)+1 and its density condition k>=456,500. Any larger total would also have a subfamily of disjoint subsets with exactly that first forbidden total. At p=n-d this bounds the number of equal-colored starts for that d.

Let T0=35,990 and b_i=i(T0+1-i)(5(T0+1)^2+6i(T0+1-i)) for i=1,...,T0, with C_d=sum_i b_i b_(i+d) (zero outside the support). Convolve this last window with the four diagonal color indicators, then sum the pointwise inequality four times the sum of four squares >= square of their sum. Any proper square must satisfy

    -3 n C_0 + 2 sum_{d=1}^{T0-1} (n-d-4 U(n-d)) C_d <= 0.

At n=21,944,828 the exact left side is **413277637114925567235284066336008394141581584**. At n=21,944,827 it is **-556579199210066282781417788010459649190081232**. Only a strictly positive side proves a full-square upper bound.

## Golomb and window premises

The packed input contains the G,H,p tables from dcartermath/sidon-error at ff5b032fc3745140549777a96a9ec3ba7f8dd954 (as originally vendored by PR #20), the coarse autocorrelations, alpha and the Golomb-only proof data from Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number at 3679a030cb3858168945efd9d5b4569ebe37cb35. The compact checker golomb.py is excerpted from that commit's research/r4_mcf_minimax_20261126/verify.py. The following details explain the inputs to the joint argument.

* All six rational matrix rows, the 200 correlation numerators, the expected squared table norm and all 401 coarse coverages are checked exactly. Intermediate replicated alignments interpolate adjacent coarse alignments. The constant middle entries are one. This gives the stated coverage in any long enough interval.
* Lower spans g_2,...,g_10 are checked by direct enumeration. For a k-mark Golomb set summing differences of rank <=c gives H=c k-c(c+1)/2 distinct positive integers, costing at least H(H+1)/2. The exact telescoping sum uses differences between the i-th mark from each end with weight c-i+1. The i marks at each end span at least g_i; therefore L c(c+1) >= H(H+1) + 4 sum_{i=1}^c (c-i+1)g_i. This and the one-position increase with k prove the archived rank-neighbor lower spans inductively.
* Another valid cap comes from the unweighted length-w sliding window of a Golomb set of k marks in u positions. Its total convolution mass is wk and its squared mass is at most wk+w(w-1), by uniqueness of differences. Cauchy gives (wk)^2 <= (u+w-1)w(k+w-1). Also k(k-1)/2 <= u-1. The checker takes the minimum of these caps and the rank span table.
* In the 18 certified Golomb bands, for a sampled physical position the archived nonnegative arcs cover each coarse window coefficient. An arc costs its multiplier times the Golomb interval capacity for the length covered. A terminal partial bin costs at most its sampled right endpoint (one shorter on the reversed end). This bounds S/lambda from above. Sum the squared positive shortfalls from H over disjoint end positions and apply the single-set version of the test-scalar inequality. Specifically lambda=k/(p+B alpha-D) and 1/(B lambda) is bounded using the band's maximum length, maximum and minimum widths, and minimum k. For a Golomb set, every positive difference multiplicity is at most one, so the energy is at most 1+(k-1)a_0 by window normalization. The checker tests k^2 > (p+B alpha-D)(1+(k-1)a_0) at p=L_k-1. Heredity proves the needed threshold.

## Verification and restart

Run from this directory with Python 3.10 or later:

    python -B verify.py
    python -B independent.py

The first command audits the inherited window and Golomb numerical inputs and proves the new inequality. The second independently checks the decisive use of those inputs. It sums each end position, updates the discrete energies one interval length at a time, and multiplies packed integers to obtain all outer correlations with an explicit no-carry bound. Neither checker requires network access, packages, a SAT solver or the PR #20 checkout. Verification records and a SHA-256 manifest accompany the programs.

**Research card.** The discarded information was occupancy shared by all twelve binary-source classes in one physical interval. Pooling their window masses keeps this constraint. The least expensive test is the two-ended positive shortfall evaluated at J=12; it already certifies 1811. The transfer depends on a projected mean and on nonnegative windows. Applying the bound separately to each class, or adding older matching gains to this new bound without a simultaneous proof, would be invalid. Status is proved for the stated square. R3 exactness remains open. To extend the method, condition the two Golomb fibers at each positive lag on disjointness across all twelve parents, and check the joint energy before replacing any threshold.
