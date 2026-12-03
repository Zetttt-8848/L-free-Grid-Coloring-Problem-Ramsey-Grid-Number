"""Literal verification of a nine-row partial coloring and the size-ten reduction."""
import itertools
import json
from pathlib import Path


directory = Path(__file__).resolve().parent
palettes = tuple(itertools.permutations(range(3)))
for n, name in [(20,"nine20.json"),(21,"nine.json")]:
    witness = json.loads((directory / name).read_text())
    rows = dict(witness["rows"])
    word = witness["word"]
    assert len(rows) == 9 and len(word) == n
    for x, row in rows.items():
        assert 0 <= x < n and len(row) == n
        assert any(row == [p[c] for c in word] for p in palettes)
    checked = 0
    for lower, upper in itertools.combinations(sorted(rows), 2):
        d = upper - lower
        for y in range(n-d):
            assert not (rows[lower][y] == rows[upper][y] == rows[upper][y+d])
            checked += 1
    print("Width",n,"row positions", sorted(rows), "physical triples", checked)
    blocked = []
    for i in range(n):
        for j in range(n):
            if i in rows:
                continue
            forbidden=set()
            for step in range(1,n):
                # As free endpoint, with the other two cells in a fixed row.
                if i+step in rows and j+step<n and rows[i+step][j] == rows[i+step][j+step]:
                    forbidden.add(rows[i+step][j])
            if len(forbidden)==3:
                blocked.append((i,j))
    if blocked:
        print("No extension of this nine-row witness. Single-site exclusions:",len(blocked),"first",blocked[0])

# If five rows use the same output color on a word class with seven positions,
# no two pairs in the two position sets may have a common positive length.
# For each five-row difference set compute the largest independent column set.
def differences(xs):
    return sum(1 << d for d in {j-i for i,j in itertools.combinations(xs,2)})


def has_seven(remaining, need, d):
    if not need:
        return True
    while remaining.bit_count() >= need:
        lo = remaining & -remaining
        remaining ^= lo
        if has_seven(remaining & ~(d*lo), need-1, d):
            return True
    return False


# Normalize five row coordinates by subtracting their smallest entry.
graphs = {differences((0,) + v) for v in itertools.combinations(range(1,21),4)}
assert all(not has_seven((1<<21)-1,7,d) for d in graphs)
print("Five-row normalized difference graphs checked", len(graphs))

# Exact frequency check for the known full square. No monochrome under recoloring is assumed.
paper = json.loads((directory.parent / "dec04_interior_insertions/paper20.json").read_text())["rows"]
def sizes(words):
    keyed = [min(tuple(p[c] for c in w) for p in palettes) for w in words]
    return len(set(keyed)), max(keyed.count(k) for k in keyed)
print("Published full side-20 square (distinct row and column orbits, maximum multiplicity)",
      sizes(paper), sizes(zip(*paper)))
