# round5_q3: answer (MS', the joint prefix-averaged fiber deficit with additive slack)

## 0. Verdict (summary)

- **MS' is neither proved nor refuted here.** It remains OPEN. I give no proof of MS' with explicit (delta, S_0) and no counterexample family.
- **The chain MS' => (D-a) is correct except at step 6.** As written, step 6 derives a *lower* bound on K^Pi from an *upper* bound on Q, which goes the wrong way. Section 2 repairs it with an explicit lower bound K^Pi_rho(S) >= S^{3/4}/3, an explicit rank choice rho = ceil(S^{3/8}), and the explicit threshold S_1 = max(1.2*10^6, delta^{-8}), giving delta' >= delta/4. Two bookkeeping points are added: K^Pi_rho must be >= rho, and the comparison is with the Pi-form cap at the rank actually used.
- **Proved partial results (they do NOT answer the question):**
  - (T) MS' holds, for every delta, at every lambda <= S/(600 delta Q(S)), which is about sqrt(S)/(600 delta).
  - (W) Theorem A only consumes MS' for lambda <= Lambda_0. With a rank rho of order S^{1/4}/delta, Lambda_0 = O(sqrt(S)/delta) with explicit constants. So the content of MS' that the consumer uses lies in a window of lags lambda of order sqrt(S)/delta. The two ends of the window differ by a factor that does not depend on S (about 10 to 20 by estimate).
  - (C) TSD(m_0, delta) implies MS' with the same delta and S_0 = 600 delta m_0 Q(m_0) (conditional; TSD is open).
- The obstruction I met is in Section 5.

## 1. Plan (as executed)

1. Check the chain MS' -> (D-a) line by line, Theorem A included.
2. Prove the per-lag cap r <= v_l from scratch (Lemma V). Derive the trivial range (T) and the window reduction (W).
3. Try to prove MS' in the window, or to build a counterexample. Record where each attempt stops.

## 2. Check of the chain MS' => (D-a)

**Steps 1-4.** Correct.
- Each class S_e(d) is a subset of F_d(D), so its span is <= S. It is a binary source by (iv.0); heredity is Lemma B1.
- MS' at (delta, S/100) is literally the hypothesis MS'(alpha = 1-delta, E_0 = S/100, Lambda) of Theorem A for every Lambda <= S.

**Theorem A.** I re-checked every line.
- Branch algebra: s > second branch implies H_tot - E_0 > 3 sqrt(alpha) H*.
- The prefix formula (F2) needs H_tot <= sum_l w_l. This holds because H_tot = sum_e (rho s_e - rho(rho+1)/2) <= sum_e C(s_e,2) = sum_l w_l when rho < s_e.
- Lemma A1 (a), (b), (c) and the final contradiction all check.
- **Bookkeeping point 1.** Hypothesis 2 ("every binary source of span <= S has size <= K^Pi") follows from F4 together with Lemma A1(a) only for sources of size > rho. Sources of size <= rho are covered only if K^Pi_rho(S) >= rho. Under the bound below this holds whenever rho <= S^{3/4}/3.

**Step 5.** The formula for delta' is exactly what you get by requiring both branches to be <= (1-delta') 3K^Pi. Correct.

**Step 6: FLAWED AS WRITTEN; repaired here.**

*The flaw.* The certificate fails at s (so K^Pi >= s) when 2 Pi(H) + 4E_rho <= S rho(rho+1). Pi is small when C~ grows fast, that is, when the v_l are large. So a lower bound on K^Pi needs a **lower** bound on Q, and an **upper** bound on the e_j. The upper bound v_l <= 2Q(S) <= 2(sqrt S + S^{1/4} + 1) gives only an upper bound on K^Pi: K^Pi <= sqrt(2Q(S) S (1+1/rho)) + (rho+1)/2 (Lemma K+ below).

*Repair.* Two cited facts are used, both from memory:
- **Singer:** for a prime p there are p+1 residues mod p^2+p+1 with all differences distinct.
- **Bertrand:** for y >= 2 there is a prime in (y/2, y].

**Lemma Q- (explicit lower bound for Q).** Q(m) >= sqrt(m)/2 for m >= 9.

*Proof.*
- Representatives in [0, p^2+p] of a Singer set have pairwise distinct differences as integers. A 3-term progression would repeat a difference, so it is excluded too. Hence Q(p^2+p) >= p+1.
- Let y = floor(sqrt m) - 1 >= 2. Then y^2 + y <= m - sqrt(m) <= m.
- Take a prime p in (y/2, y]. Then Q(m) >= Q(p^2+p) >= p+1 > y/2 + 1 >= sqrt(m)/2. ∎

**Lemma K- (explicit lower bound on K^Pi).** Assume S >= 86 and 4 <= rho <= min{ sqrt(S/32), sqrt(V_- S)/4 }, where V_- := v_{floor(S/2)}. Then

K^Pi_rho(S) >= floor(sqrt(V_- S)/2) >= S^{3/4}/3.

The assumption holds for any valid choice of the certificate's span bounds e_j.

*Proof.*
1. **Size of V_-.** Q is nondecreasing, so v_l >= V_- for l <= Lambda := floor(S/2). Also V_- >= 2Q(ceil(S/2) - 1) >= sqrt(S/2 - 1), by Lemma Q-, since ceil(S/2) - 1 >= 9. Further, V_- <= 2Q(S) <= S: the C(Q,2) differences of a Sidon set are distinct and lie in [1,S], so Q(S) <= sqrt(2S) + 1 <= S/2 for S >= 12.
2. **Setting up H.** Put s_0 = floor(sqrt(V_- S)/2) and H = rho s_0 - rho(rho+1)/2. Then H <= rho s_0 <= V_- S/8 <= V_- Lambda <= C_v(S), using rho <= sqrt(V_- S)/4.
3. **Bound on P.** For lambda <= Lambda we have C_v(lambda) >= V_- lambda. For lambda > Lambda we have C_v(lambda) >= V_- Lambda >= H. Hence, by (F2) and the monotone sum-integral comparison,
   P(H;v) <= sum_{lambda>=0} (H - V_- lambda)_+ <= H + H^2/(2V_-).
   By Lemma A1(a), Pi(H) <= P(H;v).
4. **Bound on E_rho.** Every valid e_j is at most the least span of a j-element binary source. Every Sidon set is a binary source, because V(Sidon set) contains no L (two pairs of equal length would repeat a difference). By Lemma Q-, Q(4j^2) >= j for j >= 2, so e_j <= 4j^2 for every j >= 1. Hence
   E_rho = sum_{i<rho} (rho-i) e_{i+1} <= 4 sum_{j=1}^{rho} (rho+1-j) j^2 = rho(rho+1)^2(rho+2)/3.
5. **The certificate fails at s_0.** We get
   2Pi(H) + 4E_rho <= 2 rho s_0 + rho^2 s_0^2/V_- + (4/3) rho(rho+1)^2(rho+2)
   <= rho sqrt(V_- S) + rho^2 S/4 + 16 rho^3.
   - rho sqrt(V_- S) <= rho^2 S/4, since rho >= 4 >= 4 sqrt(V_-/S).
   - 16 rho^3 <= rho^2 S/2, since rho <= sqrt(S/32) gives 16 rho <= S/2.
   So the total is at most S rho^2 <= S rho(rho+1). The certificate therefore fails at s_0, and K^Pi >= s_0.
6. **Final numeric bound.** s_0 >= (S/2-1)^{1/4} S^{1/2}/2 - 1 >= S^{3/4}/(2 sqrt 2) - 1 >= S^{3/4}/3 for S >= 86. ∎

**Lemma K+ (explicit upper bound on K^Pi).** K^Pi_rho(S) <= sqrt(2Q(S) S (1 + 1/rho)) + (rho+1)/2.

*Proof.* Every slope of C~ is v_l <= 2Q(S), so C~(x) <= 2Q(S) x and Pi(H) >= H^2/(4Q(S)). Suppose s exceeds the bound. Then H > rho sqrt(2Q(S) S (1+1/rho)), and so 2Pi(H) > S rho(rho+1). Since E_rho >= 0, the certificate holds at s. ∎

**Explicit delta' (replaces step 6).** Take rho = ceil(S^{3/8}). For S >= 1.2*10^6 this satisfies the hypotheses of Lemma K-: sqrt(S/32) >= S^{3/8} + 1 because S^{1/8} >= 5.76, and sqrt(V_- S)/4 >= S^{3/4}/7 > rho. So K := K^Pi_rho(S) >= S^{3/4}/3 > rho, and the formula of step 5 gives

delta' >= (delta/2)(1 - 3 S^{-3/8}) - 3 S^{-3/4} - S^{-1/8}/100.

This uses three bounds:
- (rho+1)/(2K) <= 3 S^{-3/8};
- sqrt(1-delta)/K <= 3 S^{-3/4};
- S/(300 rho K) <= 3S/(300 S^{3/8} S^{3/4}) = S^{-1/8}/100.

The first branch of step 5 allows any delta' <= 1/3 - rho/(3K), which is >= 1/4 here.

If moreover S^{-1/8} <= delta, i.e. S >= delta^{-8}, then all the error terms together are at most 0.02 delta (since S^{-1/8} <= 0.176). Hence

**delta' >= delta/4 for all S >= S_1 := max(1.2*10^6, delta^{-8}).** (PROVED, given MS' and Theorem A.)

**Remarks on step 6.**
- The regime figure "delta' >= 0.4996 delta - 2.5e-4" reproduces arithmetically from the step-5 formula with K = 4.58e5 and rho = 677. But it silently identifies K^Pi at rank 677 with the consumer's K, which is certified at its own optimal rank.
- For the consumer, (D-a) must compare against the caps actually used in U_d. One should either run Theorem A at the consumer's rank (Theorem A allows any rho), or certify that K^Pi at the chosen rho is within a factor 1+o(delta') of the consumer's K.
- In the saturated model the leading term sqrt(vS) does not depend on rho, and the corrections are of relative size O(1/rho + rho/K). This is an estimate, not checked numerically.
- Monotonicity of K^Pi_rho in S holds (larger S gives larger v_l, hence smaller Pi, and a larger right side). It is needed to pass from S_c = span F_d(D_c) to n-d-1.

**Conclusion of Section 2.** With the repaired step 6, MS' would give (D-a) per shift, with delta' >= delta/4 explicitly for S >= S_1, measured against the Pi-form caps at rank ceil(S^{3/8}).

## 3. Proved partial results on MS' (partial: they do not answer the question)

Throughout this section: a proper ternary source, a shift d, S = span F_d(D) >= 2, X_e = S_e(d), w_l = sum_e r_{X_e}(l), C_w(lambda) = sum_{l<=lambda} w_l, and C_v(lambda) = sum_{l<=lambda} v_l.

**Lemma V (per-lag cap).** r_{X_e}(l) <= v_l for all e and all l >= 1. Hence C_w(lambda) <= 3 C_v(lambda).

*Proof.*
- Let I = [min F_d(D), max F_d(D) - l]. If u is in F_l(X_e), then u and u+l lie in X_e, which is contained in F_d(D). So F_l(X_e) ⊆ I, and I has S-l+1 integers (it is empty if l > S, where v_l = 0).
- By (iv.2), F_l(X_e) = G ⊔ G' with G and G' Sidon sets, so each has at most Q(S-l) elements.
- A Sidon set in I that misses an endpoint of I lies in S-l consecutive integers, so it has at most Q(S-l-1) elements. G and G' are disjoint, so at most one of them contains min I. Hence min(|G|, |G'|) <= Q(S-l-1).
- Therefore r_{X_e}(l) = |G| + |G'| <= Q(S-l) + Q(S-l-1) = v_l. (For l = S this reads r <= 1 = Q(0) + Q(-1).) ∎

**Proposition T (trivial range).** For every delta in [0,1] and every lambda <= S/(600 delta Q(S)), the MS' inequality holds at lambda.

*Proof.*
- By Lemma V, C_w(lambda) <= (1-delta) 3C_v(lambda) + 3 delta C_v(lambda).
- By monotonicity of Q, v_l <= 2Q(S), so C_v(lambda) <= 2Q(S) lambda.
- Hence 3 delta C_v(lambda) <= 6 delta Q(S) lambda <= S/100. ∎

Order of magnitude: the elementary bound Q(S) <= sqrt(2S) + 1 gives a range of about sqrt(S)/(850 delta). Lindstrom's bound Q(S) <= sqrt(S) + S^{1/4} + 1, cited from memory, gives about sqrt(S)/(600 delta).

**Proposition W (the window that the consumer needs).** Fix delta in (0, 1/2]. Assume S >= max(1.2*10^6, (10/delta)^4). Put

- rho = max(4, ceil(2 S^{1/4}/(25 delta)));
- K_+ = sqrt(2Q(S) S (1+1/rho)) + (rho+1)/2;
- V_- = v_{floor(S/2)};
- Lambda_W = ceil( (rho (K_+ + 1) + S/300) / ((1-delta) V_-) ).

Suppose Lambda_W <= floor(S/2). Suppose also that the MS' inequality with constant delta and slack S/100 holds for all lambda in (S/(600 delta Q(S)), Lambda_W]. Then sum_e |S_e(d)| <= (1 - delta/4) 3 K^Pi_rho(S).

*Proof.*
1. **Choice of rank.** rho satisfies the hypotheses of Lemma K-. Indeed rho <= 0.08 S^{1/4}/delta + 5 <= sqrt(S/32) for these S. So K := K^Pi_rho(S) >= S^{3/4}/3 > rho. Lemma K+ gives K <= K_+.
2. **MS' holds on all of [1, Lambda_W].** For lambda <= S/(600 delta Q(S)) this is Proposition T; above that it is the hypothesis.
3. **Lambda_0 <= Lambda_W.** With alpha = 1-delta, E_0 = S/100 and s* = K+1 <= K_+ + 1, we have C_v(Lambda_W) >= V_- Lambda_W, because v_l >= V_- for l <= floor(S/2). Hence 3 alpha C_v(Lambda_W) >= 3 rho s* + E_0. So Theorem A applies.
4. **The loss terms of step 5.**
   - S/(300 rho K) <= 3S/(300 rho S^{3/4}) <= delta/8, since rho >= 2S^{1/4}/(25 delta).
   - (rho+1)/(2K) <= 1.5 (rho+1) S^{-3/4} <= 0.12 S^{-1/2}/delta + 7.5 S^{-3/4} <= 0.002 delta, using S^{-1/4} <= delta/10.
   - 1/K <= 3 S^{-3/4} <= 0.003 delta^3.
5. **Conclusion.** delta' >= delta/2 - delta/8 - 0.01 delta >= delta/4. Branch 1 allows 1/3 - rho/(3K) >= 1/4. ∎

**Size of the window (estimates, not theorems).**
- Lower end: S/(600 delta Q(S)), about sqrt(S)/(600 delta).
- Upper end: with the elementary bounds Q(S) <= sqrt(2S) + 1 and V_- >= sqrt(S)/1.5, Lambda_W <= (0.21/delta + 0.006) sqrt(S)/(1-delta) (1 + o(1)).
- So both ends are of order sqrt(S)/delta. Their ratio is bounded independently of S: about 180 with these crude bounds. With the asymptotically sharp values (Q(m) ≈ sqrt m, v ≈ 2 sqrt S at lags << S, K ≈ 1.4 S^{3/4}) the ratio is about 10 to 20.
- The consumer-relevant content of MS' is therefore exactly this.

  **MS'_win(delta).** For all lambda of order sqrt(S)/delta (in the window above), the three classes at one shift cannot have prefix-averaged fiber totals above (1-delta) of 3 C_v(lambda) + S/100.

  MS' at lags lambda >> sqrt(S)/delta is never used. For instance, at rank ceil(S^{3/8}) as in Section 2, Lambda_0 is of order S^{5/8}. The smaller rank of Proposition W shrinks this to order sqrt(S)/delta at the cost delta' >= delta/4.

**Proposition C (conditional).** Assume TSD(m_0, delta) (entry 45; OPEN). Then MS' holds with the same delta and S_0 = max(1, 600 delta m_0 Q(m_0)).

*Proof.* The entry-45 proposition gives C_w(lambda) <= (1-delta) 3C_v(lambda) + delta E(S, lambda), where

E(S, lambda) = sum over l <= lambda with S-l < m_0 of 3v_l <= 3 sum_{m=0}^{m_0-1} (Q(m) + Q(m-1)) <= 6 m_0 Q(m_0).

The lags with S-l < m_0 use the bound |U_f(l)| <= v_l, which is Lemma V's endpoint argument applied to the two disjoint Sidon pieces A_f and B_f. Then delta E <= S/100 once S >= 600 delta m_0 Q(m_0). ∎

Entry 54 shows that TSD is false in exact form at m = 23 and 24, so TSD can at best hold asymptotically. Proposition C is therefore only a conditional route.

**Remark (large lags; SKETCH only, irrelevant to the consumer).** For lambda >= theta S, with theta a fixed constant near 1, one can bound C_w(lambda) <= sum_e C(s_e, 2) <= 3 C(K^Pi, 2). Lemma K+ gives C(K^Pi, 2) ≈ Q(S) S, against 3C_v(S) ≈ 4 S^{3/2}. This would give MS' at lambda near S with a constant deficit. But it needs a lower bound on Q of the form Q(m) >= q sqrt(m) with q > 3/4. The Bertrand-based Lemma Q- (q = 1/2) does not suffice, and sharper explicit prime-gap results would have to be cited. I did not complete this, and it is not needed.

## 4. Attempts on MS'_win, and where they stop

**4.1 Proof attempts.** Write lambda = kappa sqrt(S).
- **Size of the quantity at stake.** In the window, C_w(lambda) is up to about 6 kappa S. This is of the order of |F_d(D)| <= S+1, yet each class has only about 1.4 S^{3/4} points.
- **Local counting does not bind.** In a window of length lambda each class has about 1.4 kappa S^{1/4} points, far below the binary-source cap K(lambda) ≈ 1.4 lambda^{3/4} = 1.4 kappa^{3/4} S^{3/8}.
- **Cauchy-Schwarz does not bind.** Cauchy-Schwarz over windows reproduces only s <= O(S^{3/4}), which is consistent with saturation.
- **Cross-lag forcing is too sparse (estimate).** It involves the cells kappa_l(p, p+j) = z_{d+l+j}(p), shared by all lags l' <= l+j. Collisions number about lambda^3/S, roughly kappa^3 sqrt(S), against C_w of about kappa S. So cross-lag forcing is negligible in the window. This agrees with the director's estimate, and it is the decisive reason why a window-scale proof would have to come from a single lag.
- **Single-lag routes are blocked by the evidence of this run.**
  - Six disjoint near-maximal Sidon sets exist (entry 49).
  - No mixed quadruple pattern is forbidden (entry 43-45, Section 2).
  - Translate pairs B = A+2 have no Lemma C collisions (entry 48, Prop. O).
  - One same-corner layer is exactly saturated at m = 23 (entry 54).
- **What is left.** The only untested mechanism is the joint system at one lag: the three binary sources U_0, U_1, U_2 coupled by Lemma W(a) with mixed diagonal colors and by Lemma W(b). I could not find a jointly unsatisfiable finite gadget there. Even with one, the counting lemma that near-maximal Sidon pieces contain it at a rate proportional to sqrt(S) per lag would fail for translate-correlated pieces, by Proposition O. So no such counting can rest on near-maximality alone.

**4.2 Counterexample attempt (HEURISTIC; nothing here is proved).** The natural shape of a window-saturating class is a translate sum X = A + T.
- **The shape.** A ⊂ [0, S-lambda] is a near-maximal Sidon set, and T ⊂ [0, lambda] has r_T(l) ≈ 2 for most l <= lambda/2. Then F_l(X) ⊇ ⋃ over t in T with t+l in T of (A+t), which is two disjoint translates of A, of total size about 2 sqrt(S) ≈ v_l.
- **The sizes match the regime.** |X| ≈ |A||T| ≈ sqrt(S) · sqrt(2 lambda), which is of order S^{3/4} at lambda of order sqrt(S).
- **Unsettled point 1.** A set T with r_T(l) <= 2 and r_T(l) ≈ 2 on most l <= lambda/2 would have to be a near-extremal B_2[2]-type difference cover.
- **Unsettled point 2.** The binary-source coloring psi of X must be proper. The parallel pairs (a+t, a+t') can be given a constant color y_{t,t'}, but every L whose arms are two such pairs forces the color of a cross pair (a+t, a'+t'), and there are about k^2 coincidences per cross-pair length. Whether this 2-coloring system is satisfiable is the same kind of question as the open satisfiability in Proposition O.
- **Unsettled point 3.** Three such classes must sit at the same shift d of one D, with every cell of V(D) colored properly.

I did not get beyond this sketch. It is recorded only as the shape a refutation of MS'_win would most plausibly take.

## 5. The obstruction, stated precisely

- **Where the content lies.** Proposition T disposes of lambda <= sqrt(S)/(600 delta). Proposition W shows that nothing beyond lambda of order sqrt(S)/delta is needed. So all of the consumer's content sits at lags lambda of order sqrt(S)/delta. At those lags:
  - (a) cross-lag forcing is too sparse (estimate in 4.1);
  - (b) single-lag information on the pieces is consistent with saturation, both for disjointness plus Sidon (entry 49) and for one same-corner layer (entry 54);
  - (c) uniformity of the pieces cannot detect translate correlation (Prop. O).
- **What a proof needs.** It must extract a proportional loss from the coupled three-layer single-lag system, or from the coloring constraints on translate-correlated pieces.
- **What a refutation needs.** It must realize three translate-structured near-saturated binary sources at one shift inside a proper ternary source, as in 4.2.

I could do neither.

## 6. Status table

| Item | Status |
|---|---|
| MS' (explicit delta, S_0) | **OPEN** (no proof, no counterexample) |
| Chain steps 1-5 and Theorem A | checked, correct (bookkeeping: K^Pi_rho >= rho) |
| Chain step 6 as written | **flawed** (wrong direction of the Golomb bound) |
| Step 6 repaired (Lemmas Q-, K-, K+; delta' >= delta/4 for S >= max(1.2e6, delta^{-8})) | PROVED (Singer and Bertrand cited from memory) |
| Lemma V, Proposition T (trivial range) | PROVED |
| Proposition W (consumer needs only lambda of order sqrt(S)/delta) | PROVED; window ratio constants are estimates |
| Proposition C (TSD => MS' with S_0 = 600 delta m_0 Q(m_0)) | PROVED conditional; TSD OPEN, and false in exact form at m = 23, 24 |
| Large-lambda MS' via pair counts | SKETCH only |
| A + T counterexample shape | HEURISTIC only |

**Open questions named.**
1. MS'_win(delta) for some explicit delta > 0. This is exactly what the consumer needs.
2. Is the single-lag coupled system (U_0, U_1, U_2 with Lemma W(a), W(b)) satisfiable with all six pieces near-maximal?
3. Does a B_2[2]-type cover T together with a near-maximal Sidon set A give a binary source A + T? This is unsettled point 2 of 4.2.
4. Does K^Pi at the rank used in Proposition W agree with the consumer's K to within a factor 1 + o(delta)?

No statement about R_4 is made, except as the conditional implication MS' => (D-a) with delta' >= delta/4 per shift.

=== END OF ANSWER round5_q3 ===
