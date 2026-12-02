# round5_q6 answer

Plan: (T1) derive MS' => (D-a) from the cited statements, with explicit delta' and S_1;
(T2) attack MS', first move = "argument through the rows d' > d" (request sets / double cover).

## Task 1. MS' implies (D-a), with delta' = delta/4

Conventions. Fix a proper ternary source (D, chi), a shift d, S = span F_d(D), v_l = Q(S-l)+Q(S-l-1).
The e_j are those of cited statements 3, 4 and 6. Validity hypothesis (this is what statement 3 says):
every binary source with j elements has span >= e_j. For a rank rho >= 1, let s*_rho be the least
integer s > rho satisfying the Pi-certificate
  2 Pi(H) + 4 sum_{i<rho} (rho-i) e_{i+1} > S rho(rho+1),   H = rho s - rho(rho+1)/2,
and K_rho := s*_rho - 1 (the rank-rho Pi-cap). s*_rho exists, because C~ is bounded by C_v(S), so
Pi(H) -> infinity.

**Lemma 1.1 (P >= Pi).** For every H >= 0, P(H; v) >= Pi(H). Also P(H; v) <= Pi(H) + H.
Proof. f(x) = (H - C~(x))_+ is nonincreasing, because C~ is nondecreasing. So
f(lambda) >= int_lambda^{lambda+1} f and f(lambda+1) <= int_lambda^{lambda+1} f. Sum over lambda >= 0, use
statement 5, P = sum_{lambda>=0} f(lambda), and note f(0) = H. QED

**Lemma 1.2 (classes are below s*).** Every class S_e(d) has size <= K_rho.
Proof. Suppose |S_e(d)| >= s*. By statement 2, an s*-element subset Y is a binary source. Its span is
<= S. By statement 1 applied to Y itself, r_Y(l) <= v_l. By statement 3 with c = rho < s*, and since
L <= S,
  2P(H*; v) + 4 sum (rho-i) e_{i+1} <= S rho(rho+1).
Here H* <= #pairs <= sum_l v_l, so P is defined. Lemma 1.1 then contradicts the Pi-certificate. QED

**Lemma 1.3 (lower bound on the cap).** Assume S >= 404 and 1 <= rho <= sqrt(S)/3. Then
K_rho >= floor(S^{3/4}/2) >= S^{3/4}/3.
Proof. (a) Q(m) >= sqrt((m+1)/8) for m >= 7. Cited from memory: Bertrand's postulate and the
Erdos–Turan set {2pk + (k^2 mod p) : 0 <= k < p}, which lies in [0, 2p^2). The Sidon property: from
a_i + a_j we can read off i+j and q_i+q_j < 2p, hence i+j and i^2+j^2 mod p, hence {i,j}. Choose a prime
p in (x, 2x] with x = sqrt((m+1)/2)/2 >= 1. Then 2p^2 <= m+1 and p > sqrt((m+1)/8).
(b) For l <= S/2 we get v_l >= 2Q(S-l-1) >= 2 sqrt(S/16) = sqrt(S)/2. So C~(x) >= x sqrt(S)/2 on
[0, floor(S/2)].
(c) Let rho < s <= S^{3/4}/2 and H <= rho s <= S^{5/4}/6. Then the root x_H of C~ = H satisfies
x_H <= 2H/sqrt(S) <= S^{3/4}/3 <= floor(S/2). Hence
Pi(H) <= int_0^{2H/sqrt S} (H - x sqrt(S)/2) dx = H^2/sqrt(S) <= rho^2 S/4.
(d) Bound the e-term. A j-element Sidon set has no L in its strict source: an L needs a < b1 < b2 and
a+t in X with a + b2 = b1 + (a+t), and this quadruple is nontrivial. So that set is a binary source. By
(a) with p in [j, 2j], it has span < 8 j^2. Hence e_j <= 8 j^2, and
4 sum_{i<rho}(rho-i) e_{i+1} <= 32 sum_{j=1}^{rho} (rho+1-j) j^2 = (8/3) rho (rho+1)^2 (rho+2).
This is <= S rho(rho+1)/2 iff (16/3)(rho+1)(rho+2) <= S. That holds for rho <= sqrt(S)/3 and S >= 404.
(e) So for these s, 2Pi(H) + e-term <= S rho^2/2 + S rho(rho+1)/2 <= S rho(rho+1), and the certificate
fails. Hence s* > S^{3/4}/2. QED

**Theorem 1.4 (MS' => D-a).** Assume MS' with constants (delta, S_0). Let alpha = 1-delta and
E_0 = S/100. Let rho be any integer such that
 (A) rho <= sqrt(S)/3,  (B) rho + 1 <= K_rho/6,  (C) rho K_rho >= S/(25 delta),  (D) K_rho >= 12/delta,
and assume S >= max(S_0, 404). Then
  sum_e |S_e(d)| <= (1 - delta/4) * 3 K_rho.
Such a rho exists whenever
  S >= S_1 := max(S_0, 404, 19/delta^2, 0.3/delta^4, (36/delta)^{4/3}).
One example is rho = ceil(0.12 S^{1/4}/delta), by Lemma 1.3: (C) holds because 0.12 S^{1/4}/delta *
S^{3/4}/3 = S/(25 delta), and (A), (B), (D) are the listed size conditions.

Proof. MS' gives C_w(lambda) <= 3 alpha C_v(lambda) + E_0 for all 1 <= lambda <= S, in particular up to
Lambda_0. Lemma 1.2 gives every class <= s*-1. Theorem A (statement 6) with s* = K_rho + 1 gives
sum <= max{2K + rho, 3 sqrt(alpha)(K+1) + S/(100 rho) + 3(1 - sqrt(alpha))(rho+1)/2}.
- First branch: by (B), it is <= 13K/6 <= 9K/4 <= 3K(1 - delta/4).
- Second branch: sqrt(alpha) <= 1 - delta/2 and 1 - sqrt(alpha) <= delta. So
  - 3 sqrt(alpha)(K+1) <= 3K - 3 delta K/2 + 3;
  - S/(100 rho) <= delta K/4 by (C);
  - 3 delta (rho+1)/2 <= delta K/4 by (B);
  - 3 <= delta K/4 by (D).
  The total is <= 3K - 3 delta K/4. QED

Remarks.
1. Only lambda <= Lambda_0 of MS' is used. At scale, Lambda_0 is about 3 rho s*/(3 * 9.4e3), roughly
   3.3e4, which is about 7 sqrt(S). The slack S/100 only covers lambda <= about sqrt(S)/600, roughly 8.
2. The comparator is the rank-rho Pi-cap. The derivation works for every admissible rho, so in
   particular for the project's optimal rank whenever that rank satisfies (A)–(D). At scale (rho = 675,
   K = 4.58e5, sqrt(S)/3 = 1563), (A), (B), (D) hold and (C) holds iff delta >= about 0.0029. The
   Pi-cap can exceed the P-cap. By Lemma 1.1 the certificates differ by at most 2H, against
   S rho(rho+1); this is a negligible but nonzero change that should be recomputed. Recomputation is
   needed before use.
3. Theorem A was used as cited and not re-proved. Its scaling is consistent: C_w ~ 3 alpha C_v gives
   P(H; w) ~ H^2/(3 alpha * 2v), and the summed inequality then gives H_tot <~ 3 sqrt(alpha) H*.
   No step of the derivation looked false.

Status: PROVED, conditional on MS' and on cited statements 1–6 (Theorem A is cited, not re-proved here).

## Task 2. Attack on MS'

**First move (not in the used list): the argument through the rows d' > d.** I organize every
constraint that the rows above d impose on the shift-d classes into a single object, a closed
triangle. Outcome: MS' is neither proved nor refuted. I obtain an exact reduction (Lemma 2.2), a
quantified dead end for the naive row/double-cover bound (Lemma 2.1 and its remark), and a precise
sufficient statement CT that is open.

**Lemma 2.0 (every L has two cells at its arm shift).** Write an L as (x,y),(x+t,y),(x+t,y+t) and put
u = y, d = x - y, h = d + t. Its cells are (u+d,u), (u+h,u), (u+h,u+t). The shifts are d, h, d.
So a cell at shift d occurs in an L either (a) as the corner or the top, with arm shift d and long cell
at row h > d, or (b) as the long cell, with arm shift d' < d. Type (b) constraints are exactly
S_e(d) ∩ R_e(d) = ∅, the requests from lower rows. This is P1(i).

**Lemma 2.1 (row containment).** Let Y = F_d(D), X_e = S_e(d) and h = d+l. The sets F_l(X_e) are
pairwise disjoint and lie in Y ∩ (Y - l) ∩ F_h(D). Each splits as T_{e,f} ∪ T_{e,f'} by the color
f = chi(u+h,u) ≠ e. The set T_{e,f} lies in S_f(h). Hence
  sum_e r_{X_e}(l) <= |Y ∩ (Y-l) ∩ F_h(D)| <= |F_h(D)|.
Proof. Disjointness: F_l(X_e) ⊆ X_e. If u, u+l ∈ X_e, then u, u+d, u+l, u+l+d ∈ D, so u ∈ F_h(D).
The L (u+d,u),(u+h,u),(u+h,u+l) would be monochromatic in color e if chi(u+h,u) = e. QED

Dead end, quantified. In the heuristic regime, |F_h(D)| is about 1.37e6, while 3v_l is about 2.8e4.
So containment, and the double cover P1(iii) (which only bounds sum_e |R_e(h)| by 2|F_h(D)|), are
about 49 times too weak to give any delta. Row information can only help through the colors of the
row-h cells and the L's among them. Lemma 2.2 packages all of that.

**Lemma 2.2 (closed-triangle reduction, PROVED).** Let Y = F_d(D) and
W = {(b+d, a) : a <= b, a, b ∈ Y} ⊆ V(D). Transport chi to psi(b,a) := chi(b+d,a) on the closed
triangle T(Y) = {(b,a) : a <= b, a, b ∈ Y}. Then:
(1) The directed L's inside W correspond exactly to the directed L's inside T(Y). These are the
    triples (b1,a),(b2,a),(b2,a+t) with t = b2-b1 > 0, a <= b1, a+t ∈ Y. So psi is a proper
    3-coloring of T(Y).
(2) The diagonal color classes {a : psi(a,a) = e} are exactly S_e(d).
(3) psi restricted to the strict part a < b is a proper coloring of a copy of V(Y).
Proof. An L in V(D) is (x,y),(x+t,y),(x+t,y+t). Write x = b1+d, y = a, x+t = b2+d, y+t = a+t. All
three cells lie in W iff a, b1, b2, a+t ∈ Y, a <= b1 and a+t <= b2. The last condition is equivalent
to a <= b1. Translating by -d in the first coordinate preserves the L shape, which gives (1).
(2) is the definition. (3): restricting to a < b1 gives exactly the L's of V(Y). QED

The a = b1 instances of (1) are the L's (a,a),(b2,a),(b2,b2). They are precisely the binary-source
constraint for each diagonal class, and also the request avoidance of Lemma 2.1 at h = d + (b2-a).

**Corollary (sufficient statement CT).** MS' follows from the following closed-triangle statement:

  CT(delta): for every finite Y ⊂ Z of span S >= S_0 and every proper 3-coloring psi of T(Y)
  with diagonal classes Y_e, one has
  sum_{l<=lambda} sum_e r_{Y_e}(l) <= (1-delta) sum_{l<=lambda} 3 v_l + S/100 for all lambda.

Status: CT is OPEN. The converse, that every proper 3-colored T(Y) occurs as W inside some proper
ternary source, is also OPEN. The construction I attempted was D = Y ∪ (Y+d) with d > 2 span(Y). It
fails as stated. The L with points a1, a2, a1+d, a2+d has cells (a2,a1) ∈ V(Y), (a2+d,a1) ∈ W and
(a2+d,a1+d) ∈ V(Y+d). Copying psi onto both strict parts makes it monochromatic. A permuted copy
removes these L's but creates mixed constraints that I did not resolve. So I do not claim that CT is
equivalent to MS'.

Why CT is the right core. Every type-(a) constraint on the shift-d classes lives in T(Y) by Lemma 2.2.
Type (b) is the only remaining information: the classes avoid the lower-row requests. The diagonal
classes of a proper closed 3-colored triangle are exactly the three-color diagonal-class problem. The
difference is that here the diagonal itself is 3-colored, and the triangle is supported on an
arbitrary set Y rather than an interval. So the governing difficulty of MS' at lags lambda <= Lambda_0
is a three-color closed-triangle problem on a sparse support. Any proof of MS' that does not use the
lower rows must prove CT.

**Rigorous partial ranges of MS' (any delta).**
- (R1) lambda with 3 C_v(lambda) <= S/100 (about lambda <= sqrt(S)/600): trivial, since r <= v_l.
- (R2) lambda with (1-delta) 3 C_v(lambda) >= 3 K(K-1)/2, where K bounds each class (for example by
  Lemma 1.2): the left side is at most sum_e C(s_e, 2). At scale this is lambda >= about 0.6 S. That is
  far above Lambda_0, so it is useless for Task 1.
- The range needed by Task 1, about sqrt(S)/600 < lambda <= Lambda_0 (about S^{5/8} heuristically), is
  untouched.

**Second move tried, and why it reduces to a used method.** Robust-Sidon blow-up: X = A + B with
B ⊆ [0,m] and A having all gaps > 2m.

Lemma (PROVED): for 1 <= l <= m, F_l(A+B) = A + F_l(B) as a disjoint union of translates, so
r_X(l) = |A| r_B(l).
Proof: if a+b+l = a'+b', then |a'-a| <= 2m, so a' = a.

This yields fiber-level near-saturation (two Sidon translates per lag) whenever r_B(l) = 2 on most
l <= lambda and r_B <= 2 everywhere. Making V(A+B) properly colorable, however, needs control of the
nontrivial near-additive quadruples of A. That forces A to be m-robust: |a1+a4-a2-a3| > 2m unless
{a1,a4} = {a2,a3}. An m-robust A has its sums 2m-separated, so |A| <= sqrt(2S/m). This is the
Sidon-block lifting, which is on the used list, with its sqrt(2)-type loss. No refutation results.

## Summary of status
- PROVED (conditional on MS' and on cited statements 1–6): Theorem 1.4, MS' => (D-a) with
  delta' = delta/4 for S >= S_1 = max(S_0, 404, 19/delta^2, 0.3/delta^4, (36/delta)^{4/3}). The
  comparator is the rank-rho Pi-cap 3K_rho, for any rank satisfying (A)–(D).
- PROVED: Lemmas 1.1–1.3, 2.0–2.2, the blow-up fiber lemma, and the ranges R1, R2.
- DEAD END (quantified): containment and the double cover lose a factor of about 49 in the regime.
- OPEN:
  - MS' itself;
  - CT(delta);
  - whether CT is equivalent to MS' (the realization of closed triangles inside ternary sources);
  - MS' on the range sqrt(S)/600 < lambda <= Lambda_0.

=== END OF ANSWER round5_q6 ===

