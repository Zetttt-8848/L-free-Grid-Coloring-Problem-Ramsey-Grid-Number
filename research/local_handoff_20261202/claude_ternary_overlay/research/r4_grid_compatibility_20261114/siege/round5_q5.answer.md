# round5_q5 answer: single-lag joint deficit SL / TSD

## Plan (written first; status labels are final unless revised below)

1. Check the derivations SL => MS' and TSD => SL, and make S_0 explicit. (Section 1.)
2. Classify completely what one difference g can force inside a TSD instance (U = A ⊔ B). Result: exactly Lemma C, nothing more. So every obstruction ("gadget") has to link at least two differences through forced mixed cells. (Section 2.)
3. Write out the complete constraint system for the translate family U = A ∪ (A+t), which is the known obstruction to the uniformity route, and extract explicit two-difference gadgets that are unsatisfiable. (Section 3.)
4. Record what remains open and the precise obstruction. (Section 4.)

I do not prove SL or TSD and I do not refute them. What I prove is listed in Section 4.

Conventions. In a TSD instance, U = A ⊔ B ⊂ [s, s+m], where A and B are Sidon sets (3-APs excluded). A pair is (x,y) with x < y in U, and its colour is c(x,y) in {α, β}. A-pairs have colour α, B-pairs have colour β, and mixed pairs are free. The L's are the triples (x, x+g), (z, z+g), (x, z+g) with x < z and g > 0 (Corollary U item 2, in the pair language of entry 48). For a difference g, a *rep* of g is a pair (x, x+g) in U. Its *start* is x. A rep is AB if x ∈ A and x+g ∈ B, and BA if x ∈ B and x+g ∈ A.

## 1. The derivations SL => MS' and TSD => SL (PROVED; the brief's derivation is correct)

**Lemma 1.1 (per-lag trivial bound).** Fix a proper ternary source, a shift d and a lag l. Put m = S - l >= 0. Then sum_e r_{S_e(d)}(l) <= 3(Q(m)+Q(m-1)) = 3v_l.

*Proof.* F_l(X_e) ⊆ I := [s_0, s_0+m], where s_0 = min F_d(D). By (iv.2) it is the disjoint union of two Sidon sets G and G'. At most one of them contains s_0; call the other one G'. Then G' ⊆ [s_0+1, s_0+m] has span <= m-1, and G has span <= m. So r_{X_e}(l) = |G|+|G'| <= Q(m)+Q(m-1). For m = 0 this reads <= 1 = Q(0)+Q(-1), which is correct. Summing over e gives the claim. ∎

**Proposition 1.2 (SL => MS').** Assume SL(m0, δ). Then MS' holds with the same δ and with S_0 = 300 m0^2.

*Proof.* Fix d with S >= S_0 and fix λ <= S.
- Lags l <= λ with S - l >= m0 contribute at most (1-δ)·3v_l each, by SL.
- Lags with m = S - l < m0 contribute at most 3v_l = 3(Q(m)+Q(m-1)) each, by Lemma 1.1. Since Q(j) <= j+1, this is at most 3(2m+1). There is at most one lag for each m in [0, m0-1], so their total is at most 3 sum_{m<m0}(2m+1) = 3m0^2.
- Hence sum_{l<=λ} sum_e r_{S_e(d)}(l) <= (1-δ) sum_{l<=λ} 3v_l + 3m0^2. (Here 3v_l >= 0 was used to put the omitted lags back into the main sum.)
- Finally 3m0^2 <= S/100, because S >= 300 m0^2. ∎

So the brief's derivation is correct, with an explicit S_0. No property of Q is used beyond monotonicity and Q(j) <= j+1.

**Proposition 1.3 (TSD => SL).** TSD(m0, δ) implies SL(m0, δ).

*Proof.* Fix d and l, and put m = S - l >= m0. By Corollary U, each U_f(l) = A_f ⊔ B_f, with A_f and B_f Sidon (3-APs included). The coloring c = kappa restricted to pairs of U_f is a proper 2-coloring of V(U_f) with values in P \ {f}. It is constant on A_f-pairs and constant on B_f-pairs, and the two constants differ. Moreover U_f ⊆ W ⊆ [s_0, s_0 + m], an interval of m+1 consecutive integers. So TSD gives |U_f| <= (1-δ)(Q(m)+Q(m-1)). Sum over f, and use sum_e r_{S_e(d)}(l) = |U_0|+|U_1|+|U_2| (Section 1 of entry 45). ∎

Together: TSD(m0, δ) => SL(m0, δ) => MS'(δ, S_0 = 300 m0^2).

## 2. One difference forces exactly Lemma C, and nothing more (PROVED)

Fix a TSD instance and a difference g >= 1. List the reps of g by start, x_1 < ... < x_r, with colours c_i. For i < j, the L
(x_i, x_i+g), (x_j, x_j+g), (x_i, x_j+g)
says: not c_i = c_j = c(x_i, x_j+g). Its third cell (the *outer cell*) has difference g + (x_j - x_i) > g.

- The outer cell is an A-pair iff x_i ∈ A and x_j + g ∈ A, i.e. rep i is an A-pair or AB and rep j is an A-pair or BA.
- It is a B-pair iff rep i is a B-pair or BA and rep j is a B-pair or AB.
- Otherwise it is mixed.

Let Σ_g be the system whose variables are the colours of the mixed reps of g and whose constraints are the L's above with a *non-mixed* outer cell. There is at most one A-pair rep (start α_g) and at most one B-pair rep (start β_g), because A and B are Sidon. Listing the cases gives exactly these constraints:
- (U1) an AB rep with start < α_g is β; (U2) an AB rep with start > β_g is α;
- (U3) a BA rep with start > α_g is β; (U4) a BA rep with start < β_g is α;
- (P1) an AB rep and a later BA rep are not both α; (P2) a BA rep and a later AB rep are not both β.
(A-pair with A-pair and B-pair with B-pair cannot occur. A-pair with B-pair gives an L with colours α, β, *, which is never monochromatic.)

**Lemma 2.1.** Σ_g is satisfiable iff g carries no Lemma C collision. Here a Lemma C collision means an AB rep with start strictly between β_g and α_g when β_g < α_g, or a BA rep with start strictly between α_g and β_g when α_g < β_g.

*Proof.* (=>) If there is a collision, (U1) and (U2), or (U3) and (U4), force opposite colours on the same rep. This is Lemma C.

(<=) Choose a real θ that is not a start: strictly between α_g and β_g if both exist, just right of α_g (resp. β_g) if only one exists, and arbitrary if neither exists. Colour an AB rep α iff its start is > θ, and a BA rep β iff its start is > θ.
- (P1): an AB rep coloured α starts after θ, and a later BA rep starts after θ, so it is β.
- (P2): a BA rep coloured β starts after θ, and a later AB rep starts after θ, so it is α.
- If α_g < β_g, the AB units hold, because θ lies between α_g and β_g. A BA rep violates (U3) or (U4) only if its start lies in (α_g, β_g), which is a collision.
- The case β_g < α_g is symmetric: only AB reps can fail, and only inside (β_g, α_g).
- If only one of α_g, β_g exists, only one unit of each type is present, and θ satisfies it. ∎

**Consequence (the precise obstruction).** Every unsatisfiable configuration of a TSD instance that is not a Lemma C collision must use at least one L whose outer cell is a *mixed* pair, coloured by the forcing at its own, strictly larger, difference g' = g + (x_j - x_i). So a gadget necessarily spans two or more differences, linked through a forced mixed outer cell. Moreover, at each single difference, the forced mixed reps follow the threshold pattern: AB reps are β left of the window between α_g and β_g, and α right of it; BA reps are the reverse.

## 3. Two-difference propagation: the chain lemma and an explicit 8-point gadget (PROVED)

### 3.1 Chain lemma (general TSD)

For an AB pair (x,y) (x ∈ A, y ∈ B, x < y), put g = y - x. Let a = α_g and b = β_g be the starts of the A-pair and the B-pair of difference g, when they exist.

**Lemma 3.1 (moves).** In any TSD instance:
- (β-move) If c(x,y) = β and b exists, then b > x and c(x, b+g) = α.
- (α-move) If c(x,y) = α and a exists, then a < x and c(a, y) = β.

Here (x, b+g) and (a, y) are again AB pairs, of strictly larger differences b+g-x > g and y-a > g.

*Proof.* (β-move) If b < x, the L (b,b+g), (x,y), (b,y) has colours β, β, β, because (b,y) is a B-pair. So b > x (b ≠ x, since x ∈ A and b ∈ B). Now the L (x,y), (b,b+g), (x,b+g) has first two colours β. So c(x,b+g) ≠ β. The pair (x, b+g) has x ∈ A and b+g ∈ B.
(α-move) If a > x, the L (x,y), (a,a+g), (x,a+g) is α, α, α, because (x,a+g) is an A-pair. So a < x. The L (a,a+g), (x,y), (a,y) has first two colours α. So c(a,y) = β, and (a,y) has a ∈ A and y ∈ B. ∎

**Starting rule.** By (U1) and (U2) of Section 2, an AB pair with start < a has colour β, and one with start > b has colour α.

**Chain.** Starting from any AB pair whose colour is forced, alternate the two moves. The left end never increases, the right end never decreases, and the difference strictly increases. So the chain is finite. It ends either at a pair whose required A-pair or B-pair does not exist, or in a **contradiction**: an α-coloured (x,y) with α_{y-x} > x, or a β-coloured (x,y) with β_{y-x} < x.

The mirror statements for BA pairs follow by swapping A with B and α with β.
- BA (x,y), x ∈ B, coloured α: if a exists, then a > x and c(x, a+g) = β.
- Coloured β: if b exists, then b < x and c(b, y) = α.
- The proof is the same two L's.

### 3.2 An explicit unsatisfiable 8-point gadget Γ

**Proposition 3.2.** No TSD instance contains points P, R ∈ A, and b_1, b_2 ∈ B, together with an integer g > 0, such that:
- P+g ∈ A, R+g ∈ B, and b_1+g ∈ B;
- b_1 < R and P < R;
- b_2 + g' ∈ B and b_2 < P, where g' = R+g-P.

*Proof.* Three L's suffice.
- L_a = (b_1, b_1+g), (R, R+g), (b_1, R+g). Here (b_1, b_1+g) and (b_1, R+g) are B-pairs, so c(R,R+g) = α.
- L_b = (P, P+g), (R, R+g), (P, R+g). The first two cells are α, so c(P, R+g) = β.
- L_c = (b_2, b_2+g'), (P, P+g'), (b_2, P+g'). Here P+g' = R+g. The first cell is a B-pair, the second is c(P,R+g) = β, and the third, (b_2, R+g), is a B-pair. So L_c is monochromatic β, a contradiction.

All three are L's of the form (x,x+δ), (z,z+δ), (x,z+δ) with x < z, and all their points lie in U. ∎

**Explicit instance (checked by hand, L by L).** Take A ⊇ {2,7,10} and B ⊇ {0,1,6,13,15}, with g = 5, P = 2, R = 10, b_1 = 1, b_2 = 0 and g' = 13.
- A: the differences 5, 8, 3 are distinct.
- B: the differences 1, 6, 13, 15, 5, 12, 14, 7, 9, 2 are distinct.
- So both are Sidon sets, 3-APs included, and they are disjoint.
- L_a = (1,6), (10,15), (1,15); L_b = (2,7), (10,15), (2,15); L_c = (0,13), (2,15), (0,15).

So the 8-point configuration A ⊇ {2,7,10}, B ⊇ {0,1,6,13,15} cannot occur in any TSD instance. In particular, it cannot occur in any U_f(l) of a proper ternary source.

**Γ is not a Lemma C collision.**
- At difference 5, the reps are the B-pair at 1, the A-pair at 2 and the AB rep at 10. The AB rep lies right of both pairs, so it is not in the window.
- At difference 13 there is no A-pair among these points.
- So, by Lemma 2.1, Γ is a genuinely two-difference obstruction. It is the shortest failing chain: forced α at (R,R+g), then an α-move to (P,R+g), coloured β, then a failing β-move.

### 3.3 The translate family U = A ∪ (A+t)

Let A be a Sidon set with no positive difference in [1,t], and put B = A+t. Then A ∩ B = ∅, and B is Sidon. Write α_u for the start of the A-pair of difference u, for u ∈ Δ(A).

**Lemma 3.3 (reps).**
- For g ≠ t, the reps of g are among: the A-pair at α_g, the B-pair at α_g + t, the AB rep at α_{g-t} (only if g-t ∈ Δ(A)), and the BA rep at α_{g+t}+t (only if g+t ∈ Δ(A)).
- If both an A-pair and a crossing exist, then |α_{g±t} - α_g| > t. Hence no window contains a crossing, so there is no Lemma C collision, and every crossing rep at a difference g ∈ Δ(A) has a forced colour.
- AB at α_{g-t} is β iff α_{g-t} < α_g. BA at α_{g+t}+t is α iff α_{g+t} < α_g.

*Proof.* Classify (x, x+g) by the classes of its ends.
- An AB rep is (a, a'+t) with a' - a = g - t. For g < t this would need a difference t-g in [1,t), which is excluded.
- A BA rep is (a'+t, a) with a - a' = g+t.
- If α_{g-t} lay within distance t of α_g (or equal to it), two elements of A would differ by less than t. Equality would give A ∋ α_g, α_g+g-t, α_g+g, with difference t. Both are excluded. The BA case is the same.
- The colours follow from (U1)–(U4). ∎

**Corollary 3.4 (translate rules).** For an A-pair π = (p,q), let N(π) = (p_1, q_1) be the A-pair of difference q-p+t, if it exists. The AB cell (p, q+t) is then forced: α if p_1 < p, and β if p_1 > p. Lemma 3.1 then requires:
- (R1) if p_1 < p, the A-pair N((p_1, q)) (when it exists) starts after p_1;
- (R2) if p_1 > p, the A-pair N((p, q_1)) (when it exists) starts before p.

Hence Γ occurs in a translate pair exactly when (R1) or (R2) fails.

**Consequence at the minimum.** Let a_1 = min A. For every q ∈ A with g = q - a_1 + t ∈ Δ(A), we have p_1 = α_g > a_1. So (R2) forces q_1 - a_1 + t ∉ Δ(A), where q_1 = α_g + g. Symmetrically, at max A by reflection. This is a nonvacuous necessary condition, but it involves only O(1) points per extreme element. So it yields no proportional deficit.

### 3.4 Near-maximal Sidon sets contain almost all small differences (PROVED; used to judge which chains run)

**Lemma 3.5.** Let A ⊆ [0,N] be Sidon with |A| = k, and let 1 <= T <= N. Write M_T = #{g ∈ [1,T-1] : g ∉ Δ(A)}, weighted as W = sum_{g<T, g ∉ Δ(A)} (T-g). Then

    2W <= T(T-1) + Tk - T^2 k^2/(N+T).

*Proof.* In the notation of Lemma E, sum_x a(x)(a(x)-1) = sum_{a ≠ a'} (T - |a-a'|)_+ = 2 sum_{g ∈ Δ(A), g < T} (T-g), since each g occurs at most once in each sign. This equals T(T-1) - 2W. By Cauchy–Schwarz, sum_x a(x)^2 >= (Tk)^2/(N+T), so sum_x a(x)(a(x)-1) >= T^2k^2/(N+T) - Tk. Combine the two. ∎

For k = (1-η)sqrt(N) and T = o(N), the right side is T^2(2η - η^2) + O(T sqrt N + T^3/N). Since every missing g <= T/2 has weight >= T/2, at most about 2(2η)T + O(sqrt N + T^2/N) of the differences in [1, T/2] are missing. So in the near-extremal regime that a counterexample must occupy (Lemma 3.1 of entry 47 transfers near-extremality to every piece), the A-pairs and B-pairs required by the chain moves exist for almost all small and moderate differences. Chains therefore run for many steps. They are not cut off early by missing pairs.

