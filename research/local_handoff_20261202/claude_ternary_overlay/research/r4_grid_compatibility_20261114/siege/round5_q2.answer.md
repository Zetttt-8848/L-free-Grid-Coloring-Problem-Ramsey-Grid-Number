# round5_q2 answer: the missing statement MS'

## 0. Verdict

- **MS' is neither proved nor refuted here.** I give no proof of MS' over its full range and no counterexample family.
- **Chain audit (Section 1).** Theorem A and chain steps 1-5 check out line by line. **Step 6 is flawed in two places**:
  - (F1) it derives a *lower* bound on K^Pi from an *upper* bound on Q, which is the wrong direction;
  - (F2) the rank choice rho = floor(K^Pi(S)^{1/2}) is circular, because K^Pi depends on rho.

  Both are repaired below with explicit constants: Lemma Q, Lemma K and Corollary 1.4. With the repair, **MS' (constant delta) implies sum_e |S_e(d)| <= (1-delta/4)·3K^Pi(S) for every S >= max(S_0, 2^24, (0.028/delta)^8)**, where rho = ceil(S^{3/8}) and e_{i+1} = i.
- **Partial results on MS' (Section 2, proved, explicit, but only partial).**
  - Prop 2.1: MS' holds for every delta when lambda <= S/(600 Q(S)).
  - Prop 2.2: MS' holds for every delta and every lambda when sum_e C(s_e,2) <= S/100.
  - Prop 2.3, a necessary condition for any counterexample: a violation at (d, lambda, delta) with delta < 1/3 forces lambda > S/(600 delta Q(S)). It also forces **every** class to have size s_e >= 0.0195 (1-3delta) delta^{-1/4} S^{5/8} (for S >= 16).
  - These do not settle MS'. Its open core is stated in Section 3.

---

## 1. Audit of the chain MS' => (D-a)

### 1.1 Theorem A: rechecked, correct
I re-derived every line.
- **Algebra.** If s exceeds the second branch, then rho·s - 3rho(rho+1)/2 - E_0 > 3 sqrt(alpha)(rho s* - rho(rho+1)/2) = 3 sqrt(alpha) H*. This is correct.
- **Pointwise step.** MS' gives (H_tot - C_w(lambda))_+ >= (H_tot - E_0 - 3 alpha C_v(lambda))_+.
- **Lemma A1(c).** The map x -> (H' - beta C~(x))_+ is nonincreasing and agrees with the summand at integer points, so the sum is at least the integral, which equals beta·Pi(H'/beta).
- **Lemma A1(b).** v_l = Q(S-l)+Q(S-l-1) is nonincreasing because Q is nondecreasing. So C~ is concave with C~(0) = 0, hence C~(t mu) <= t C~(mu) for t >= 1, and Pi(tH) >= t^2 Pi(H).
- **The infinite case.** If (H_tot - E_0)/(3 alpha) >= C_v(S), then MS' at lambda = S gives C_w(S) <= 3 alpha C_v(S) + E_0 < H_tot. This is impossible, since H_tot counts actual differences, so H_tot <= C_w(S). The proof's case split is therefore consistent.
- **Hypothesis 2.** K^Pi is well defined, because Pi is increasing in H and H is increasing in s. For s > K^Pi the Pi-certificate holds, so the P-certificate holds (P >= Pi), and F4 excludes a binary source of size s. Hence s_e <= K^Pi.

### 1.2 Steps 1-5: correct
- **Step 4.** MS' is literally MS'(1-delta, S/100, S), which contains MS'(1-delta, S/100, Lambda_0).
- **Step 5.** Dividing the two branches by 3K^Pi gives exactly the displayed delta'. I recomputed this.

**Minor point.** MS' quantifies over all lambda <= S, but Theorem A uses only lambda <= Lambda_0. So the statement the consumer really needs is MS' restricted to lambda <= Lambda_0 (Section 3).

### 1.3 Flaw (F1) in step 6: wrong direction
- Step 6 wants K^Pi(S) >= c_1 S^{3/4}, "from v_l <= 2Q(S) <= 2(sqrt S + S^{1/4} + 1)".
- But K^Pi is the largest s at which the certificate 2Pi(H)+4E_rho > S rho(rho+1) *fails*.
  - Larger v makes C~ larger, Pi smaller, and so K^Pi larger.
  - An upper bound on v therefore yields a lower bound on Pi, hence an **upper** bound on K^Pi.
- A lower bound on K^Pi needs a **lower** bound on v, i.e. on Q. It also needs an upper bound on E_rho.
- Repair: Lemmas Q and K below.

### 1.4 Flaw (F2) in step 6: circular rank
- "rho = floor(K^Pi(S)^{1/2})" is a fixed-point definition, since K^Pi is defined at the chosen rho.
- Repair: use the explicit rho = ceil(S^{3/8}). At a fixed regime, use the consumer's own certified rank instead (Remark 1.6).

**Lemma Q (lower bound for Q; elementary plus Bertrand's postulate, cited from memory).** For m >= 7, Q(m) >= sqrt((m+1)/8).

*Proof.*
- **The construction.** For a prime p, put A_p = {2pk + (k^2 mod p) : 0 <= k < p}. It lies in [0, 2p^2 - p - 1].
- **A_p is Sidon for odd p.** Suppose a_{k1}+a_{k2} = a_{k3}+a_{k4}, and write r_i = k_i^2 mod p.
  - Then 2p(k1+k2-k3-k4) = r3+r4-r1-r2, whose absolute value is < 2p. So both sides vanish: k1+k2 = k3+k4 and k1^2+k2^2 ≡ k3^2+k4^2 (mod p).
  - Hence 2k1k2 ≡ 2k3k4. Since p is odd, {k1,k2} and {k3,k4} are the root multisets of the same quadratic mod p.
  - As the k_i lie in [0,p), the two multisets are equal.
  - This excludes nontrivial equal sums, so it excludes repeated differences and 3-term progressions.
- **p = 2.** A_2 = {0,5} is trivially Sidon.
- **Choice of p.** Let x = sqrt((m+1)/2). Then x >= 2 when m >= 7. Bertrand's postulate (cited) gives a prime p in (x/2, x].
  - Then 2p^2 - p - 1 <= m+1-p-1 <= m, so A_p fits in m+1 consecutive integers.
  - Hence Q(m) >= p > x/2 = sqrt((m+1)/8). ∎

**Elementary upper bound, used below.** A Sidon set in N consecutive integers has its C(k,2) positive differences distinct and in [1,N-1]. So k <= 1 + sqrt(2N), i.e. Q(j) <= 1 + sqrt(2(j+1)). In particular Q(S) <= 2 sqrt(S) for S >= 16. (At S = 16 this reads 1+sqrt(34) = 6.83 <= 8, and 2sqrt(S) - sqrt(2S+2) is increasing.)

**Lemma K (lower bound on K^Pi).** Fix S, a rank rho >= 1, and the archive spans e_{i+1} = i, so that E_rho = (rho^3 - rho)/6 <= rho^3/6. Put L_0 = floor(S/2), V_0 = 2Q(S-L_0-1) and s_0 = floor(sqrt(V_0 S/2)). Assume:
- (a) rho < s_0;
- (b) 2s_0/rho + 2rho/3 <= S/2;
- (c) rho s_0 <= V_0 L_0.

Then the Pi-certificate fails at s_0, so K^Pi(S) >= s_0.

*Proof.*
- Let H = rho s_0 - rho(rho+1)/2. Then 0 < H <= rho s_0 <= V_0 L_0.
- For l <= L_0 we have v_l >= v_{L_0} >= 2Q(S-L_0-1) = V_0. So C_v(lambda) >= V_0 lambda for lambda <= L_0, and C_v(lambda) >= V_0 L_0 >= H for lambda > L_0.
- Hence the summand (H - C_v(lambda))_+ is at most (H - V_0 lambda)_+, and it vanishes for lambda >= H/V_0.
- So P(H;v) <= sum_{0 <= lambda <= H/V_0} (H - V_0 lambda) <= H + H^2/(2V_0).
- By Lemma A1(a), Pi <= P. Therefore
  2Pi(H) + 4E_rho <= 2rho s_0 + rho^2 s_0^2/V_0 + (2/3)rho^3 <= rho^2 (2s_0/rho + S/2 + 2rho/3) <= S rho^2 <= S rho(rho+1).
- So the strict certificate inequality fails. ∎

**Corollary 1.4 (repaired step 6).** Let S >= 32, rho = ceil(S^{3/8}) and e_{i+1} = i.

- **Bound on K^Pi.** K^Pi(S) >= k_0 := floor(S^{3/4}/2).
  *Proof.* Lemma Q gives V_0 = 2Q(ceil(S/2)-1) >= 2 sqrt(ceil(S/2)/8) >= sqrt(S)/2, so s_0 >= floor(S^{3/4}/2). Also V_0 <= 2Q(S) <= 4 sqrt(S), so s_0 <= sqrt2·S^{3/4}. Check the hypotheses of Lemma K:
  - (b): 2s_0/rho + 2rho/3 <= 2sqrt2·S^{3/8} + (2/3)(S^{3/8}+1) <= 3.5 S^{3/8} + 1 <= S/2 for S >= 32.
  - (c): rho s_0 <= rho sqrt(V_0 S/2), and V_0 L_0 / sqrt(V_0 S/2) = sqrt(V_0)·L_0/sqrt(S/2) >= S^{1/4}(S/2-1)/sqrt(S) >= ceil(S^{3/8}) for S >= 32. (At S = 32 this is 6.3 >= 4, and the gap grows.)
  - (a): s_0 >= 6 > 4 = rho at S = 32. Both sides grow like S^{3/4} and S^{3/8} respectively, so (a) persists.
- **Monotonicity.** The expression delta'(K) of step 5 is increasing in K, since every correction term is a negative multiple of 1/K. So delta'(K^Pi) >= delta'(k_0).
- **Estimates for S >= 2^24, using 1 - sqrt(1-delta) >= delta/2:**
  - k_0 >= 0.49 S^{3/4};
  - S/(300 rho k_0) <= S^{-1/8}/147;
  - 1/k_0 <= 2.05 S^{-3/4};
  - (rho+1)/(2k_0) <= 1.03 S^{-3/8} <= 0.002;
  - rho/(3k_0) <= 0.002.
- **Conclusion.** The first branch of delta' is >= 0.33 > delta/4. The second branch is >= delta/4 as soon as
  0.249 delta >= S^{-1/8}(1/147 + 2.05 S^{-5/8}), which holds if S^{1/8} >= 0.0277/delta.

  Hence, **if MS' holds with constants (delta, S_0), then for every proper ternary source and every shift d with S >= S_1(delta) := max(S_0, 2^24, ceil((0.028/delta)^8)),**

      sum_e |S_e(d)| <= (1 - delta/4) · 3 K^Pi(S)        (rho = ceil(S^{3/8}), e_{i+1} = i).

  At the regime, S ≈ 2.2·10^7 > 2^24 and rho ≈ 571. The binding term S^{-1/8}/147 is about 8·10^-4 there. So delta' ≈ 0.499 delta - 8.4·10^-4, slightly worse than the brief's 0.4996 delta - 2.5·10^-4, because rho is smaller.

**Remark (other span sequences).** A consumer using larger valid e_j only lowers K^Pi. Lemma K then needs E_rho bounded. Every valid e_j is at most the least span of a j-element binary source, and Sidon sets are binary sources: colour every cell with one colour; an L would need two equal-difference pairs, which Sidon sets do not have. So e_j <= 2p^2 - p - 1 for the least prime p >= j <= 2j, i.e. e_j <= 8j^2. This gives E_rho <= (2/3)(rho+1)^4. With rho = ceil(S^{3/8}) the analogue of (b) holds for large S, but the constants change. I did not write this variant out.

### 1.5 Remark: the consumer's comparison base
- The consumer's U_d uses K(n-d-j-1), not K^Pi(S) with S = span F_d(D_c).
- **K^Pi(S) is nondecreasing in S.** Increasing S raises every v_l, hence C~, hence lowers Pi, while S rho(rho+1) grows. So the set of s where the certificate fails grows.
- Hence S <= n-d-1 gives:
  - sum_e |S_{c,e}(d)| <= (1-delta/4)·3K^Pi(n-d-1) when S >= S_1;
  - sum_e |S_{c,e}(d)| <= 3K^Pi(S_1) otherwise, which is negligible against K^Pi(n-d-1) at the regime.
- The step to the 12-class U_d is the staggering comparison of the brief (estimate, not rechecked here).

### 1.6 Remark: the rank to use at the regime (estimate only)
- To leading order K^Pi ≈ sqrt(v·S) does not depend on rho.
- The second-order effect comes from the decrease of v_l over the saturation range lambda <~ rho K/v. Its relative size is of order rho K/(vS), about 2·10^-3 at rho ≈ 600 and 1.5·10^-2 at rho ≈ 7·10^3.
- So at the regime one should certify with the consumer's own rank. Then the comparison base equals the consumer's (Pi-form) cap, and the step-5 formula is used directly with that rho. The error term S/(300 rho K) only gets smaller.

---

## 2. Partial results on MS' (proved; partial, they do not answer the question)

Notation: w_l = sum_e r_{S_e(d)}(l), C_w(lambda) = sum_{l<=lambda} w_l, and C_v likewise. Facts used:
- (G) **Golomb split for any binary source.** If (Y, psi) is a binary source of span <= m, then r_Y(l) <= Q(m-l) + Q(m-l-1).
  *Proof.* Split F_l(Y) by f = psi(u, u+l) (pair notation) into Z_0 and Z_1.
  - For p < q in Z_f, the L (p,p+l),(q,q+l),(p,q+l) forces psi(p,q+l) = fbar.
  - If p1 < p3 and p1+g, p3+g lie in Z_f (g > 0; p3 = p1+g allowed), the L with a = p1, c = p3 and gap g+l has the pairs (p1, p1+g+l), (p3, p3+g+l), (p1, p3+g+l). All three are fbar by the previous line. All endpoints lie in Y, since p+l is in Y for p in F_l(Y). This is a contradiction, so Z_f is Sidon.
  - Both Z_f lie in m-l+1 consecutive integers and are disjoint. So one of them misses the left endpoint and fits into m-l integers. ∎
- Heredity (Lemma B1): subsets of S_e(d) are binary sources.
- Monotonicity: v_l is nonincreasing, so C_v(lambda) <= lambda v_1 <= 2 lambda Q(S) and C_v(lambda) >= lambda v_lambda >= 2 lambda Q(S-lambda-1).

**Prop 2.1 (slack range).** If lambda <= S/(600 Q(S)), then C_w(lambda) <= S/100. So MS' holds at (d, lambda) for every delta in (0,1).
*Proof.* By (G) for each class, C_w(lambda) <= 3C_v(lambda) <= 6 lambda Q(S) <= S/100. ∎

**Prop 2.2 (small sources).** If sum_e C(s_e, 2) <= S/100, then MS' holds at d for every lambda and every delta.
*Proof.* C_w(lambda) <= C_w(S) = sum_e C(s_e,2). ∎
For example, max_e s_e <= sqrt(S/150) suffices. This covers sparse digit-type families.

**Lemma 2.3a (local cap).** Let k(lambda) be the largest size of a binary source of span <= lambda. For lambda >= 1, k(lambda) - 1 <= 2.58 (lambda+1)^{3/4}.
*Proof.*
- For such a source Y of span m <= lambda and size k, (G) gives
  C(k,2) = sum_{l=1}^m r_Y(l) <= 2 sum_{j=0}^{m-1} Q(j) <= 2 sum_{j=0}^{m-1} (1 + sqrt(2(j+1))) <= 2m + (4sqrt2/3)(m+1)^{3/2}.
- So (k-1)^2 <= k(k-1) <= 4lambda + 3.78(lambda+1)^{3/2}.
- For lambda >= 1, 4lambda <= 4(lambda+1) <= 2.83(lambda+1)^{3/2}.
- Hence (k-1)^2 <= 6.61(lambda+1)^{3/2}. ∎

**Prop 2.3 (anatomy of any counterexample).** Suppose MS' fails at (d, lambda) with constant delta in (0, 1/3), i.e. C_w(lambda) > 3(1-delta)C_v(lambda) + S/100. Then:
- (a) lambda > S/(600 delta Q(S));
- (b) for every e, C_{r_e}(lambda) > (1-3delta)C_v(lambda) + S/100;
- (c) for every e, s_e = |S_e(d)| >= 0.461 (1-3delta) lambda^{1/4} Q(S-lambda-1);
- (d) if S >= 16, then for every e, s_e >= 0.0195 (1-3delta) delta^{-1/4} S^{5/8}.

*Proof.*
- **(a)** C_w <= 3C_v gives 3 delta C_v(lambda) > S/100. Also C_v(lambda) <= 2 lambda Q(S).
- **(b)** The other two classes contribute at most C_v(lambda) each, by (G).
- **(c)** Let X = S_e(d). For each a in X, the set X ∩ [a, a+lambda] is a binary source of span <= lambda, by heredity. So
  C_{r_X}(lambda) = #{(a,b) in X^2 : 0 < b-a <= lambda} <= s_e (k(lambda) - 1).
  Combine this with (b), C_v(lambda) >= 2 lambda Q(S-lambda-1), Lemma 2.3a, and lambda+1 <= 2lambda. The constant is (2/2.58)·2^{-3/4} = 0.461.
- **(d)**
  - *Case lambda <= S/2.* Lemma Q gives Q(S-lambda-1) >= Q(ceil(S/2)-1) >= sqrt(S)/4. From (a) and Q(S) <= 2sqrt(S), lambda > sqrt(S)/(1200 delta). Insert both in (c): 0.461/(4·1200^{1/4}) >= 0.0195.
  - *Case lambda > S/2.* By (b), C(s_e,2) > (1-3delta) C_v(floor(S/2)) >= (1-3delta) floor(S/2)·2Q(ceil(S/2)-1) >= (1-3delta)(S-1)sqrt(S)/4. Since C(s,2) < s^2/2, this gives s_e > sqrt((1-3delta)/2)·sqrt((S-1)/S)·S^{3/4} >= 0.68 sqrt(1-3delta) S^{3/4}. ∎

  **Correction to the statement of (d).** The proof gives exactly the two-case form, and this is what should be cited: for S >= 16 and 0 < delta < 1/3, every class satisfies
  s_e >= min{ 0.0195 (1-3delta) delta^{-1/4} S^{5/8} ,  0.68 sqrt(1-3delta) S^{3/4} }.
  (The first term is the smaller one unless delta < about 10^-6 S^{-1/2}.)

**Consequences.**
- A counterexample family to MS' (violating it for every delta > 0) must contain, at one shift, **three binary sources simultaneously** of size >= c·delta^{-1/4}S^{5/8} with c = 0.0195(1-3delta).
- Each of them must have prefix fiber mass > (1-3delta)C_v(lambda) at some lambda > sqrt(S)/(1200 delta).
- By entry 47, all six Golomb pieces must then be near-maximal Sidon sets on average over l <= lambda.
- The brief records no construction of even one binary source of size S^{5/8} with near-saturated fibers, and I know of none. A counterexample therefore requires a new construction of an essentially extremal binary source, tripled at one shift.

---

## 3. The open core (OPEN)

After Props 2.1-2.3 and Section 1, what remains of MS' is the following.

**MS'_core(delta).** For proper ternary sources with S >= S_0, and lambda in (S/(600 delta Q(S)), Lambda_0], the joint prefix deficit C_w(lambda) <= 3(1-delta)C_v(lambda) + S/100 holds.

Here Lambda_0 <= S is the threshold of Theorem A. At the optimal rank it is about rho K/v, i.e. of order S^{5/8} for rho ≈ S^{3/8} (estimate). Larger lambda are not used by the chain. Prop 2.3(d) shows that a violation needs all three classes at size >~ S^{5/8}.

**Obstruction met.**
- Every inequality I can prove about prefix sums of fiber profiles comes from local caps: windows of length T can hold at most k(T) ~ T^{3/4} points.
- These give C_r(lambda) <~ s·lambda^{3/4}, which is consistent with saturation as soon as s >~ lambda^{1/4} S^{1/2}.
- So local caps cannot produce a proportional deficit at any lambda << S. The rank-neighbour inequality constrains the profile from the other side: it forces front-loading, not an upper bound on prefixes.
- A proof of MS'_core therefore needs a genuinely global input. Candidates are a single-class statement SC' (C_{r_X}(lambda) <= (1-delta)C_v(lambda) + S/300 for every binary source X, which implies MS' by summation), the cross-coupled single-lag system of Lemma W, or a new extremal structure theorem for binary sources. I could not supply any of these.

**Open questions (explicit).**
1. MS'_core (equivalently, for the chain, MS' restricted to lambda <= Lambda_0).
2. SC' for a single binary source, which would imply MS'.
3. Does any binary source of span S reach size S^{5/8}, or have r_X(l) >= (1-eta)v_l for all l <= S^{1/2}·M? Prop 2.3 shows a negative answer would prove MS'.

=== END OF ANSWER round5_q2 ===
