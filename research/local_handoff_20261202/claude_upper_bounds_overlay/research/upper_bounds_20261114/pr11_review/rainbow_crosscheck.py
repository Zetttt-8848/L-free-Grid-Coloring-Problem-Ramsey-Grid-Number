"""Independent spot checks of the local rainbow facts used by PR 11's 158/153 certificates.

Own encoding, no PR 11 code or catalogs.  Cells (x, y); an L is
(x,y), (x+d,y), (x+d,y+d), d > 0.  T_m = {(x,y): 0 <= y < x < m}.

  min_rainbows(m, q): is there a proper 3-coloring of T_m with <= q rainbow Ls?
  patch(s, m, i, j, q): is there a proper 3-coloring of the s x s square whose
      copy of T_m at offset (i,j) (cell (x,y) -> (i+x-1, j+y)) has <= q rainbows?

Rainbow indicator r_e is forced true whenever L e uses three distinct colors
(clauses: for each assignment of distinct colors to the three cells,
-a -b -c r_e); the cardinality sum r_e <= q is a sequential counter.  A model
gives a coloring with at most q rainbows; conversely any such coloring extends.
UNSAT therefore proves the lower bound q+1.
"""
import sys
import time
from itertools import permutations
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


def build(cells, rainbow_Ls, q):
    idx = {c: k for k, c in enumerate(cells)}
    v = lambda c, col: 3 * idx[c] + col + 1
    cls = []
    for c in cells:
        cls.append([v(c, k) for k in range(3)])
        cls += [[-v(c, a), -v(c, b)] for a in range(3) for b in range(a)]
    S = set(cells)
    for (x, y) in cells:
        for d in range(1, 64):
            p, r = (x + d, y), (x + d, y + d)
            if p in S and r in S:
                for k in range(3):
                    cls.append([-v((x, y), k), -v(p, k), -v(r, k)])
    top = 3 * len(cells)
    rv = []
    for (a, b, c) in rainbow_Ls:
        top += 1
        rv.append(top)
        for cols in permutations(range(3)):
            cls.append([-v(a, cols[0]), -v(b, cols[1]), -v(c, cols[2]), top])
    card = CardEnc.atmost(lits=rv, bound=q, top_id=top, encoding=EncType.seqcounter)
    return cls + card.clauses


def tri_Ls(m, ox=0, oy=0):
    out = []
    for x in range(1, m):
        for y in range(x):
            for d in range(1, m - x):
                out.append(((ox + x, oy + y), (ox + x + d, oy + y), (ox + x + d, oy + y + d)))
    return out


def min_rainbows(m, q):
    cells = [(x, y) for x in range(1, m) for y in range(x)]
    return build(cells, tri_Ls(m), q)


def patch(s, m, i, j, q):
    cells = [(x, y) for x in range(s) for y in range(s)]
    return build(cells, tri_Ls(m, i - 1, j), q)


def run(name, cnf, budget=None):
    t = time.time()
    s = Solver(name="cd19", bootstrap_with=cnf)
    if budget:
        s.conf_budget(budget)
        r = s.solve_limited()
    else:
        r = s.solve()
    print(f"{name}: {'SAT' if r else 'UNSAT' if r is False else 'UNKNOWN'} "
          f"({time.time()-t:.1f} s, {s.accum_stats()['conflicts']} conflicts)", flush=True)
    s.delete()
    return r


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "minima":
        for m, q in [(9, 0), (10, 0), (10, 1), (11, 2), (11, 3), (12, 5), (12, 6), (13, 10), (13, 11)]:
            run(f"T_{m} with <= {q} rainbows", min_rainbows(m, q))
    elif which == "patch":
        run("17-square, T_13 at (5,0), <= 11 rainbows", patch(17, 13, 5, 0, 11))
        run("18-square, T_13 at (0,0), <= 11 rainbows", patch(18, 13, 0, 0, 11))
