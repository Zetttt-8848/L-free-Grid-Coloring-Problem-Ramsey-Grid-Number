"""Proof of the eight-cell local one-color density threshold, standard library."""
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path

DATA = Path(__file__).resolve().parent
N = 8
MOMENTS = (1264, 424, 128, 36, 10, 3, 1, 0, 0)


def require(condition, why):
    if not condition:
        raise ValueError(why)


def mask(xs):
    return sum(1 << x for x in xs)


def patterns():
    triples = sorted(mask(t) for t in combinations(range(N), 3))
    pairs = {e: {p for p in combinations(range(N), 2) if (mask(p) & e) == mask(p)} for e in triples}
    moves = list(permutations(range(N)))
    images = {e: [mask(p[i] for i in range(N) if (e >> i) & 1) for p in moves] for e in triples}
    seen = set()
    reps = []
    labeled = 0

    def visit(start, used, chosen):
        nonlocal labeled
        labeled += 1
        if chosen not in seen:
            reps.append(chosen)
            if chosen:
                seen.update(tuple(sorted(s)) for s in zip(*(images[e] for e in chosen)))
            else:
                seen.add(())
        for j in range(start, len(triples)):
            e = triples[j]
            if used.isdisjoint(pairs[e]):
                visit(j+1, used | pairs[e], chosen + (e,))

    visit(0, set(), ())
    return reps, labeled


def atom_row(edges, active):
    answer = [0] * (N+1)
    for s in range(1 << N):
        if active & s == active and not any(e & s == e for e in edges):
            answer[s.bit_count()] += (-1) ** ((s ^ active).bit_count())
    return tuple(answer)


def reduce_row(v, basis):
    row = list(map(Fraction, v))
    for p, b in sorted(basis.items()):
        c = row[p]
        if c:
            row = [x-c*y for x, y in zip(row, b)]
    return row


def put(v, basis):
    row = reduce_row(v, basis)
    for p, value in enumerate(row):
        if value:
            basis[p] = [x/value for x in row]
            break


def vector(terms):
    result = [0] * (2*N)
    for p, c in terms:
        result[p] += c
    return result


def consistent(roles):
    basis = {}
    steps = []
    for l, b, t in roles:
        put(vector(((N+l, 1), (N+b, -1))), basis)
        put(vector(((b, 1), (t, -1))), basis)
        put(vector(((b, 1), (l, -1), (N+t, -1), (N+b, 1))), basis)
        steps.append(vector(((b, 1), (l, -1))))
    functions = [tuple(reduce_row(vector(((j, 1),)), basis)) for j in range(2*N)]
    if len(set(zip(functions[:N], functions[N:]))) != N:
        return False
    directions = set()
    for step in steps:
        v = reduce_row(step, basis)
        scale = next((abs(x) for x in v if x), None)
        if scale is None:
            return False
        ray = tuple(x/scale for x in v)
        if tuple(-x for x in ray) in directions:
            return False
        directions.add(ray)
    return True


def exclude(edges):
    def descend(k, roles):
        if k == len(edges):
            raise ValueError('unexcluded negative pattern')
        vertices = [v for v in range(N) if (edges[k] >> v) & 1]
        for role in permutations(vertices):
            trial = roles + (role,)
            if consistent(trial):
                descend(k+1, trial)
    descend(0, ())


def sharpness():
    combined = [Fraction(0)] * (N+1)
    rows = (DATA / 'sharp.txt').read_text().splitlines()
    for line in rows:
        a, b, active, *coords = map(int, line.split())
        pts = list(zip(coords[::2], coords[1::2]))
        require(len(pts) == len(set(pts)) == N and 0 <= active < 256 and a*b > 0, 'bad sharp entry')
        edges = []
        for i, (x,y) in enumerate(pts):
            for j, (z,w) in enumerate(pts):
                if y == w and x < z and (z,y+z-x) in pts:
                    edges.append((1 << i) + (1 << j) + (1 << pts.index((z,y+z-x))))
        row = atom_row(edges, active)
        combined = [v + Fraction(a, b)*w for v,w in zip(combined, row)]
    require(combined == [Fraction(53,158), -1] + [0]*7, 'inexact sharp sum')
    print(f'{len(rows)} geometric atom inequalities sum to 53/158 - m1')


def sets():
    for filename, cyclic in [('torus15.txt',True), ('square27.txt',False)]:
        rows = (DATA / filename).read_text().splitlines()
        n = len(rows)
        require(all(len(r) == n and set(r) <= set('01') for r in rows), 'bad square')
        count = sum(r.count('1') for r in rows)
        for h in range(1,n):
            for x in range(n if cyclic else n-h):
                for y in range(n if cyclic else n-h):
                    require('0' in (rows[y][x], rows[y][(x+h)%n], rows[(y+h)%n][(x+h)%n]), 'corner in set')
        print(f'{filename}: {count} of {n*n} sites are occupied')


if __name__ == '__main__':
    sets()
    graphs, labeled = patterns()
    excluded = 0
    for graph in graphs:
        if any(sum(a*b for a,b in zip(atom_row(graph,t), MOMENTS)) < 0 for t in range(256)):
            exclude(graph)
            excluded += 1
    print(f'{labeled} labeled linear systems, {len(graphs)} isomorphism classes, {excluded} negative classes excluded')
    sharpness()
