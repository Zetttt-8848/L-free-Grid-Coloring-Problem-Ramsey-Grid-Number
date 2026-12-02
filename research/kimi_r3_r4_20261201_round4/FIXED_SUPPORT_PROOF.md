# Four-L certificate for the selected fixed support

## Scope

This certificate proves that the one saved 16-position support in
`results/support_candidate.json` has no proper three-coloring with exactly the
prescribed rainbow positions. It does not decide any other support, the full
central-seven equality type, the unrestricted T14 parent question, or any
full-square Ramsey statement.

## Literal core

Use six cells

```text
p=(10,0), q=(11,0), r=(11,1),
s=(12,0), t=(12,1), u=(12,2).
```

The support contains host-L indices 300, 301, and 330, and does not contain
index 332. Their literal coordinates and required types are:

| Index | Directed L | Required type |
| ---: | --- | --- |
| 300 | `(p,q,r) = ((10,0),(11,0),(11,1))` | rainbow |
| 301 | `(p,s,u) = ((10,0),(12,0),(12,2))` | rainbow |
| 330 | `(q,s,t) = ((11,0),(12,0),(12,1))` | rainbow |
| 332 | `(r,t,u) = ((11,1),(12,1),(12,2))` | exactly two colors |

All four triples have the fixed directed equal-leg form with `d=1` for 300,
330, and 332 and `d=2` for 301.

## Branch-free proof

Let the respective colors of `p,q,r` be `A,B,C`. Because L300 is rainbow,
these are three distinct colors.

1. Since L301 is rainbow, `{color(s),color(u)} = {B,C}`.
2. Since L330 is rainbow and `color(q)=B`, `color(s)` cannot be B. Therefore
   `color(s)=C` and `color(u)=B`.
3. The remaining vertex of rainbow L330 must have the third color, so
   `color(t)=A`.
4. Thus `(color(r),color(t),color(u))=(C,A,B)`. Hence L332 is rainbow,
   contradicting its requirement to use exactly two colors.

Equivalently, the first three constraints force

```text
(p,q,r,s,t,u) = (A,B,C,C,A,B)
```

up to global color permutation. No palette normalization or other host
constraint is needed for the contradiction.

## Independent exhaustive check

`verify_fixed_support.py` reconstructs the 364 host Ls, checks the four literal
indices and their membership/nonmembership in the saved support, and enumerates
all `3^6=729` assignments to `(p,q,r,s,t,u)`. It records:

```text
6 assignments satisfy the first three rainbow constraints;
all 6 have the displayed forced pattern;
0 assignments also make L332 exactly bichromatic;
0 proper assignments satisfy all four prescriptions.
```

The script uses explicit runtime checks rather than Python `assert`, invokes no
solver, and imports no production or earlier-round code. `verify_round4.py`
recomputes the core in both normal and optimized modes and reconciles it with
the support evidence. This upgrades only the one fixed-support solver outcome
to a complete finite proof; it leaves the overall equality type UNDECIDED.
