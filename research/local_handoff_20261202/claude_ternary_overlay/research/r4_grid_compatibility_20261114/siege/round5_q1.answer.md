# round5_q1 answer: MS' (joint prefix-averaged fiber deficit with additive slack)

## Plan (written first)
1. Audit the chain MS' => (D-a) step by step.
2. Try to prove MS' or find a counterexample. If neither works, give the strongest rigorous partial results, clearly labelled, and state the obstruction.

## 0. Verdict (summary)
- **MS' is NOT settled.** I give no proof and no counterexample. Every result below is PARTIAL in the sense of the brief: it covers a sub-range of lambda, or it is a reduction.
- **Chain audit.** Steps 1-5 check out. Step 6 has two concrete defects, both repairable. I give the repairs with proofs (Section 1).
  - (a) It is circular: rho is defined from K^Pi(S), but K^Pi(S) depends on rho.
  - (b) The lower bound K^Pi(S) >= c_1 S^{3/4} is justified by an *upper* bound on Q. That inequality points the wrong way. A *lower* bound on Q is needed.
- **Partial results (proved).**
  - Lemma T: MS' holds trivially for lambda <= S/(600 delta Q(S)).
  - Lemma Y: MS' depends only on a three-colored "set-square" (Y, psi) at level d. So MS' follows from the same statement for set-squares.
  - Corollary C: together with Theorem A, the only open content the consumer needs is MS' on an explicit critical window, roughly sqrt(S)/(1200 delta) < lambda <= S^{5/8}.

## 1. Audit of the chain MS' => (D-a)

### 1.1 Steps 1-5: checked, correct
- **Step 4.** MS' reads `C_w(lambda) <= 3(1-delta) C_v(lambda) + S/100` for 1 <= lambda <= S. This is MS'(alpha, E_0, S) with alpha = 1-delta and E_0 = S/100. Theorem A only needs lambda <= Lambda_0 <= S, so the hypothesis is supplied.
- **Step 5.** I re-derived the conversion of the two branches of Theorem A into delta'. The second branch is `<= (1-delta') 3K` iff
  `delta' <= (1-sqrt a)(1-(rho+1)/(2K)) - sqrt(a)/K - S/(300 rho K)`, writing a = alpha and K = K^Pi.
  The first branch is `<= (1-delta')3K` iff `delta' <= 1/3 - rho/(3K)`.
  Both agree with the brief.
- **Inside Theorem A.**
  - Lemma A1(c) is applied with H' = H_tot - E_0. Then the inequality H' > 3 sqrt(a) H* gives H'/(3a) >= H*/sqrt(a). This, with monotonicity of Pi and A1(b) at t = a^{-1/2}, yields 3a · a^{-1} Pi(H*) = 3 Pi(H*).
  - Finiteness: H_tot <= C_w(S) <= 3a C_v(S) + E_0, so H'/(3a) <= C_v(S), where Pi is finite.
  - s* = K^Pi + 1 satisfies the certificate. The reason is that Pi(H) is nondecreasing in H, and H in s, so the set of s at which the certificate fails is an initial segment.
  - s_e <= K^Pi(S) holds for each class. The class is a binary source of span <= S, the P-form inequality F4 holds for it, and Pi <= P.
  - K^Pi(S) is nondecreasing in S, because v_l and the right side S rho(rho+1) are nondecreasing in S. This is what lets a class with S < n-d-1 be compared with K^Pi(n-d-1).

### 1.2 Step 6: two defects
- **(a) Circularity.** The step takes `rho = floor(K^Pi(S)^{1/2})`, but K^Pi(S) is defined only after rho is fixed. **Repair:** take `rho := floor(S^{3/8})`, which is independent of K.
- **(b) Wrong direction.** The step says the lower bound K^Pi(S) >= c_1 S^{3/4} comes "from v_l <= 2Q(S) <= 2(sqrt S + S^{1/4} + 1)".
  - An upper bound on v makes P(H; v) larger. That makes the certificate *easier* to satisfy, and so gives an *upper* bound on K^Pi.
  - A lower bound on K^Pi needs the certificate to *fail* at some s_0 of order S^{3/4}. That needs P to be small, hence v_l bounded *below*, hence a lower bound on Q. It also needs an upper bound on E_rho.
  - The lower bound is genuinely needed. Without K >> S^{2/3}, the term S/(300 rho K) in delta' does not vanish.

Below is a complete repair, with every constant explicit.

### 1.3 Lemma Q (explicit two-sided Sidon bounds; elementary)
- **(Q+)** `Q(m) <= sqrt(2m) + 1`.
  - Proof: a Sidon set of k points in [0,m] has C(k,2) distinct positive differences, all <= m. So k(k-1)/2 <= m.
- **(Q-)** For m >= 72, `Q(m) > sqrt(m/8)`.
  - Proof. Erdős–Turán set (cited from memory; proved here). For an odd prime p, `B_p = {2pk + (k^2 mod p) : 0 <= k < p}` is Sidon (3-APs included) and lies in [0, 2p^2-p-1].
  - Suppose 2p(k1+k2) + r1 + r2 = 2p(k3+k4) + r3 + r4, where r_i = k_i^2 mod p. Each r1 + r2 and r3 + r4 lies in [0, 2p-2], so k1+k2 = k3+k4 and r1+r2 = r3+r4.
  - Hence k1^2+k2^2 ≡ k3^2+k4^2 (mod p). Since p is odd, k1k2 ≡ k3k4. So {k1,k2} and {k3,k4} are the root multisets of the same quadratic mod p.
  - Since 0 <= k_i < p, they are equal. This covers k1 = k2, the 3-AP case.
  - Now put x = sqrt(m/2) >= 6 and n = floor(x/2) >= 3. Bertrand's postulate gives a prime p in (n, 2n]. Then p >= 5, so p is odd.
  - We have 2p^2 <= 2x^2 = m and p > x/2 = sqrt(m/8). So Q(m) >= |B_p| = p > sqrt(m/8). ∎
- **(Q-span)** For every j >= 2 there is a j-point Sidon set of span < 8j^2.
  - Proof: take j points of B_p, with p an odd prime in (j, 2j] (Bertrand).
  - A Sidon set has no L in its strict source. An L needs a, a+t, c, c+t in X with a < c, and that is a repeated difference (or a 3-AP when c = a+t).
  - So it is a binary source. Hence **every valid choice of the span lower bounds satisfies e_j <= 8j^2** (and e_1 = 0).

### 1.4 Lemma K- (explicit lower bound for K^Pi)
Let S >= 78,000 and 1 <= rho <= sqrt(S)/6. Then, for any valid choice of the e_j,
`K^Pi(S; rho) >= floor(sqrt(V S)/2) >= 0.288 S^{3/4} - 1`, where `V = min_{l <= floor(S/2)} v_l`.

*Proof.*
- **Size of V.** For l <= floor(S/2), S-l-1 >= S/2 - 1 >= 72. So (Q-) gives v_l >= 2Q(S-l-1) >= sqrt(S-2)/2 >= sqrt(S)/3. By (Q+), V <= v_1 <= 2Q(S-1) <= 2 sqrt(2S) + 2 <= 3 sqrt(S).
- **Setup.** Put s_0 = floor(sqrt(VS)/2) and H_0 = rho s_0 - rho(rho+1)/2 <= rho sqrt(VS)/2. Then s_0 > rho, since sqrt(VS)/2 >= S^{3/4}/(2 sqrt 3) > sqrt(S)/6 + 1.
- **P is small.** H_0 <= V floor(S/2), because rho sqrt(S/V) <= (sqrt S/6) sqrt(3) S^{1/4} < S - 2.
  - So the H_0 cheapest terms can be taken among V copies of each lag l <= floor(S/2). With k = ceil(H_0/V) this gives P(H_0; v) <= V k(k+1)/2.
  - Hence 2P(H_0; v) <= V(H_0/V + 2)^2 = (H_0/sqrt V + 2 sqrt V)^2 <= (rho sqrt(S)/2 + 2 sqrt 3 S^{1/4})^2.
  - For S >= 78,000 we have 2 sqrt 3 S^{1/4} <= (1/sqrt 2 - 1/2) sqrt S <= (1/sqrt 2 - 1/2) rho sqrt S. So 2P(H_0; v) <= S rho^2/2.
- **E is small.** E_rho = sum_{i<rho} (rho-i) e_{i+1} <= 8 rho sum_{j<=rho} j^2 <= (4/3) rho^2 (rho+1)(2rho+1).
  - So 4E_rho <= S rho(rho+1)/2 iff (32/3) rho(2rho+1) <= S.
  - This holds for rho <= sqrt(S)/6 and S >= 20: the left side is <= 0.593 S + 1.78 sqrt S.
- **Conclusion.** 2Pi(H_0) + 4E_rho <= 2P(H_0; v) + 4E_rho <= S rho(rho+1), so the Pi-certificate fails at s_0. Hence K^Pi >= s_0. ∎

### 1.5 Repaired step 6 (proved, conditional on MS')
Let `rho = floor(S^{3/8})` and `S >= 6^8 = 1,679,616`. Then rho <= sqrt(S)/6, and Lemma K- gives K := K^Pi(S; rho) >= 0.28 S^{3/4}. The terms of delta' are bounded as follows.
- **First branch.** 1/3 - rho/(3K) >= 1/3 - 1.2 S^{-3/8} >= 0.327.
- **Rank correction.** (rho+1)/(2K) <= 0.01.
- **sqrt(alpha)/K term.** sqrt(alpha)/K <= 1/(0.28 S^{3/4}).
- **Slack term.** S/(300 rho K) <= S^{-1/8}/83, using rho >= 0.99 S^{3/8}.

With 1 - sqrt(1-delta) >= delta/2:

`delta' >= min{0.327, 0.495 delta - S^{-1/8}/83 - 1/(0.28 S^{3/4})}`.

Hence **delta' >= delta/4 for all S >= S_1(delta) := max{6^8, (16.6 delta)^{-8}, (79.4/delta)^{4/3}}**.

- At the regime scale S ≈ 2.2·10^7 we have rho ≈ 566, and delta' >= 0.495 delta - 3.3·10^{-4} (estimate from the displayed bound).
- Spans S < S_1 are not covered by this inequality. In the outer inequality they can be handled by monotonicity, K^Pi(S) <= K^Pi(n-d-1), whenever S is much smaller than n. This bookkeeping has not been written out.

### 1.6 Caveat: the baseline (not a flaw, but unaccounted)
The (D-a) inequality obtained is relative to 3K^Pi(S; rho) at rank rho = floor(S^{3/8}). The consumer's U_d uses K certified at the consumer's own rank and its own e_j.

To feed the sensitivity table one needs K^Pi(S; S^{3/8}) <= (1+eps) K_consumer(S) with eps < delta'. The effective saving is then delta' - eps.

Rough estimate (not proved): the rank enters the certificate only through lower-order terms, such as +(rho+1)/2 and the E_rho term. So eps = O(rho/K + rho^{4/3}/S), which is about 10^{-3} here. This must be computed from the actual certificate before any number is claimed.
