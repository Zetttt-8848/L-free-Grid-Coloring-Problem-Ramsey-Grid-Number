"""Build literal incidence matrices; compare the predicted and observed images/kernels."""
import itertools
import json
import random


def rank(rows):
    # Sparse row elimination over F3.
    basis = {}
    for raw in rows:
        row = dict(raw)
        while row:
            p = min(row)
            x = row[p]
            if p not in basis:
                basis[p] = {k: (v*x) % 3 for k,v in row.items()}
                break
            for k,v in basis[p].items():
                row[k] = (row.get(k,0)-x*v) % 3
                if row[k] == 0:
                    del row[k]
    return len(basis)


def triangle(i,j,d):
    return ((i,j),(i+d,j),(i,j+d))


def literal(n):
    for d in range(1,n):
        for i,j in itertools.product(range(n-d), repeat=2):
            yield d,i,j,triangle(i,j,d)


def slopes(n, colors):
    # Test theorem at a given preimage; translation by a is immaterial.
    forbidden = set()
    base_fails = False
    special = triangle(n-2,n-2,1)
    for d,i,j,pts in literal(n):
        if pts == special:
            continue
        c = [colors[p] for p in pts]
        if sum(c) % 3:
            continue
        if d % 3:
            forbidden.add(((c[0]-c[1])*pow(d,-1,3)) % 3)
        elif c[0] == c[1]:
            base_fails = True
    return set() if base_fails else set(range(3)) - forbidden


def brute(n, colors):
    p, q = (n-1,n-2), (n-2,n-1)
    usable = set()
    edges = [pts for d,i,j,pts in literal(n)]
    for b,t in itertools.product(range(3), repeat=2):
        trial = {(i,j):(val+b*(i-j)+t*((i,j)==p)-t*((i,j)==q)) % 3
                 for (i,j),val in colors.items()}
        if all(len({trial[u] for u in pts})>1 for pts in edges):
            usable.add(b)
    return usable


def run():
    ranks = []
    for n in range(4,17):
        cell = ((i,j) for i,j in itertools.product(range(n),repeat=2))
        low = {(d,i,j):pts for d,i,j,pts in literal(n) if d <= 2}
        r = rank([{p:1 for p in pts} for pts in low.values()])
        assert r == n*n-4
        constraints = []
        for i,j in itertools.product(range(n-3),repeat=2):
            c = {(2,a,b):1 for a,b in triangle(i,j,1)}
            c.update({(1,a,b):2 for a,b in triangle(i,j,2)})
            composed = {}
            for key,coeff in c.items():
                for p in low[key]:
                    composed[p] = composed.get(p,0) + coeff
            assert all(t % 3 == 0 for t in composed.values())
            constraints.append(c)
        s = rank(constraints)
        assert s == (n-3)**2 == len(low)-r
        ranks.append([n,r,s])
    rng = random.Random(20261204)
    count = [0]*4
    for n in range(4,9):
        for k in range(80):
            colors = {p:rng.randrange(3) for p in itertools.product(range(n),repeat=2)}
            actual = brute(n,colors)
            predicted = slopes(n,colors)
            assert actual==predicted
            count[len(actual)] += 1
    assert count[0] and sum(count[1:])
    print(json.dumps(dict(ranks=ranks, seeded_samples_by_allowed_slope_count=count), indent=2))


if __name__ == '__main__':
    run()
