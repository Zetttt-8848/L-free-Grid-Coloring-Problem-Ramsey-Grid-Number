import Std

/- Partial formal audit only. No claim that the catalog enumeration or weighted
   geometric inequalities have been formalized. Those obligations are explicit
   hypotheses of the final implication, never axioms or hidden placeholders. -/
namespace Audit158

abbrev Coloring := Nat → Nat → Fin 3

def ProperSquare (c : Coloring) (n : Nat) : Prop :=
  ∀ x y d : Nat, 0 < d → x + d < n → y + d < n →
    ¬ (c x y = c (x+d) y ∧ c (x+d) y = c (x+d) (y+d))

def RamseyAt (n : Nat) : Prop := ∀ c : Coloring, ¬ ProperSquare c n

theorem restriction (c : Coloring) (m n : Nat) (hmn : m ≤ n)
    (h : ProperSquare c n) : ProperSquare c m := by
  intro x y d hd hx hy
  exact h x y d hd (by omega) (by omega)

theorem ramsey_monotone (m n : Nat) (hmn : m ≤ n)
    (h : RamseyAt m) : RamseyAt n := by
  intro c hc
  exact h c (restriction c m n hmn hc)

def lowerScore : Nat := 12042897554784301
def upperScore : Nat := 12013455799646260

theorem exact_margin : lowerScore - upperScore = 29441755138041 := by decide
theorem strict_gap : upperScore < lowerScore := by decide
theorem rainbow_ceiling : 158 * 157 / 2 - 157 + 157 / 3 = 12298 := by decide

/-- This is an implication, NOT an unconditional formal proof of RamseyAt 158.
The two universally quantified geometric score bounds remain to be formalized. -/
theorem ramsey158_of_score_bounds (score : Coloring → Nat)
    (lower : ∀ c, ProperSquare c 158 → lowerScore ≤ score c)
    (upper : ∀ c, ProperSquare c 158 → score c ≤ upperScore) : RamseyAt 158 := by
  intro c hc
  have hl := lower c hc
  have hu := upper c hc
  have hg := strict_gap
  omega

#print axioms exact_margin
#print axioms strict_gap
#print axioms rainbow_ceiling
#print axioms ramsey_monotone
#print axioms ramsey158_of_score_bounds
end Audit158
